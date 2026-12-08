"""Dedicated, warmed diffusion worker; run separately from the latency-bounded API."""
import asyncio
import base64
import io
import os
from contextlib import asynccontextmanager
from concurrent.futures import ThreadPoolExecutor
import torch
from diffusers import AutoPipelineForText2Image
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

executor=ThreadPoolExecutor(max_workers=1)
pipe=None
busy=False

def infer(prompt):
    image=pipe(prompt, num_inference_steps=1, guidance_scale=0.0, width=512, height=512).images[0]
    out=io.BytesIO()
    image.save(out,format="PNG")
    return {"mime_type":"image/png","base64":base64.b64encode(out.getvalue()).decode()}

@asynccontextmanager
async def lifespan(app):
    global pipe
    device="cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
    dtype=torch.float16 if device=="cuda" else torch.float32
    pipe=AutoPipelineForText2Image.from_pretrained(os.getenv("IMAGE_MODEL","stabilityai/sdxl-turbo"),torch_dtype=dtype).to(device)
    await asyncio.get_running_loop().run_in_executor(executor,infer,"A leaf")
    yield
    executor.shutdown(wait=False)

app=FastAPI(lifespan=lifespan)
class Input(BaseModel):
    prompt: str=Field(min_length=1,max_length=12000)

@app.post("/generate")
async def generate(data: Input):
    global busy
    if busy: raise HTTPException(503,"Image worker busy")
    busy=True
    future=asyncio.get_running_loop().run_in_executor(executor,infer,data.prompt)
    # Keep capacity occupied until GPU work completes, even if a caller disconnects.
    future.add_done_callback(release)
    return await asyncio.shield(future)

def release(future):
    global busy
    busy=False
