# Dynamic Multi-Modal Personalization

Live browser demo: https://multimodal-personalization-379.web.app

Repository: https://github.com/Yatheendra379/dynamic-multimodal-personalization

The hosted page is explicitly a browser fallback demo; the Python API and model services are not deployed there. See [submission guide and Loom script](docs/SUBMISSION.md) for run commands, deployment scope and a narration script.

FastAPI service for behavior-based text and image marketing content using locally hosted models. No proprietary generation API is required. Interactive API documentation: http://localhost:8000/docs.

## Run

Python 3.9+ (3.11 recommended):

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Open http://127.0.0.1:8000/ for the local studio, which connects to the same-origin API.

The API runs immediately with labeled deterministic fallbacks when models are unavailable. To enable actual AI generation, install Ollama separately, then run:

```sh
ollama pull llama3.2:1b
ollama serve
# In another shell, warm the model:
curl http://localhost:11434/api/generate -d '{"model":"llama3.2:1b","prompt":"Hello","stream":false,"keep_alive":"10m"}'
```

Install and start the optional image worker in another environment/shell:

```sh
pip install -r requirements-image.txt
uvicorn app.image_worker:app --host 127.0.0.1 --port 8001
```

The first worker startup downloads SDXL Turbo weights and warms the pipeline. It needs substantial RAM and preferably a GPU. Downloads and cold starts are outside the request deadline. Llama and SDXL Turbo use their respective community model licenses; review model licenses before commercial use. They are open-weight models, not a claim of OSI-approved licensing.

## Request

```sh
curl http://localhost:8000/v1/generate -H 'Content-Type: application/json' -d '{"brand_id":"evergreen","product":"Everyday bag","channel":"social","modalities":["text","image"],"profile":{"interests":["travel"],"recent_actions":["viewed bags"],"segment":"returning"}}'
```

Response includes text, base64 image with MIME type, per-modality generated/fallback status, retrieved source IDs, request ID and latency. Decode the image base64 using its MIME type. Text failures return conservative copy; image failures return a branded SVG template, clearly distinguished from generated imagery. Partial model success is retained. No unsupported discount or product claim is added by the fallback.

## Architecture and brand RAG

Request validation → trusted brand lookup → TF-IDF cosine retrieval → prompt grounded in retrieved documents and behavior → parallel Ollama and diffusion calls → deadline/fallback → response and telemetry.

`data/brands.json` is the trusted, version-controlled ingestion source. Add a brand and its documents there, then restart the API. Global voice and CTA are always included; the top three relevant documents supply context to both modalities. This is local lexical RAG, not embedding-based semantic retrieval. Larger corpora can replace the retriever with a shared vector database. Do not accept untrusted writes to this source. Generated claims still require campaign review: prompt instructions cannot guarantee factual or brand compliance.

## Latency and scalability

The 2.5-second application budget includes semaphore waiting and both model calls. A timeout cancels local HTTP tasks and returns available results plus fallbacks. This targets responses below three seconds, not a guarantee of fresh AI text and images in three seconds. Network, process scheduling, overload and proxy delays still affect observed latency. Benchmark warmed real hardware before asserting an SLA. The GPU may continue an inference after API cancellation; the image worker keeps its slot occupied until that work completes and rejects concurrent work with 503.

Eight generation requests run concurrently per API process by default. A bounded 256-entry, five-minute cache stores only fully generated results. Uvicorn workers or replicas scale the API horizontally; cache, metrics and limits are per process. For production use a shared cache, gateway rate limiting and model worker replicas. Keep model workers private. Set `API_KEY` before external deployment, use TLS at the gateway and protect `/metrics` there. Do not expose development servers directly to the internet.

Environment variables are documented in `.env.example`; export them in the shell (the file is not automatically loaded). `GENERATION_TIMEOUT` is capped at 2.7 seconds, `MAX_CONCURRENT` controls local admission, and provider URLs select local or private model services.

## Monitoring and verification

`/health` reports API liveness, not model readiness. `/metrics` exposes request outcomes and a latency histogram. JSON request logs include IDs, durations and failure types, without user profiles or prompts. Metrics and cache are in memory and reset on restart.

```sh
python -m pytest -q
```

Tests cover retrieval ranking, successful generation/cache, 24 concurrent requests with deadline expiry, fallback behavior, input validation and API authentication. Model functions are mocked: these tests do not prove model quality or hardware latency.

Reference provider contracts: [Ollama generation API](https://docs.ollama.com/api/generate) and [Diffusers SDXL Turbo](https://huggingface.co/docs/diffusers/api/pipelines/stable_diffusion/sdxl_turbo).
