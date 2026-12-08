# Submission links

- Project URL: https://multimodal-personalization-379.web.app
- Repository URL: https://github.com/Yatheendra379/dynamic-multimodal-personalization
- Video URL: record the walkthrough below in Loom, enable link sharing, and paste the resulting share URL. No video has been recorded by this project.

## Deployment scope

The Firebase URL hosts an interactive **browser fallback demo**, not the Python API or live model inference. It shows profile-based conservative copy and a branded SVG, with visible fallback labels. It can connect to the API. The Python API implements trusted brand-document retrieval, concurrent Ollama and diffusion requests, request deadlines, fallback handling, caching, logs and metrics. Live model inference has not been verified on this machine; Ollama and diffusion weights are not installed.

The Firebase project `multimodal-personalization-379` belongs to the signed-in Firebase account. Billing is not enabled. Deploying the Python backend with Firebase Hosting plus Cloud Run requires a linked billing account; a hosted GPU service is also needed for reliable live diffusion performance. The current public demo does not silently pretend that these services are deployed.

## Run on this Mac

Open Terminal and run:

```sh
cd /Users/yatheendra/GitHub/Assignments/dynamic-multimodal-personalization
source .venv/bin/activate
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

The environment and API dependencies have already been installed. If port 8000 is in use, the previous server may still be running; open its URL, or stop that server before starting another instance.

- Studio: http://127.0.0.1:8000/
- API documentation: http://127.0.0.1:8000/docs
- Health: http://127.0.0.1:8000/health
- Metrics: http://127.0.0.1:8000/metrics

The local studio automatically uses the local API on port 8000. Missing model services return labeled fallbacks. For a fresh checkout:

```sh
git clone https://github.com/Yatheendra379/dynamic-multimodal-personalization.git
cd dynamic-multimodal-personalization
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

Run tests with `python -m pytest -q` from the project folder.

## Enable AI models locally

Install Ollama from https://ollama.com. Open it, or run `ollama serve` if the service is not already running. In another terminal:

```sh
ollama pull llama3.2:1b
curl http://localhost:11434/api/generate -d '{"model":"llama3.2:1b","prompt":"Hello","stream":false,"keep_alive":"10m"}'
```

For image inference, use a separate terminal and a Python 3.11 environment with sufficient memory (a GPU is recommended):

```sh
cd /Users/yatheendra/GitHub/Assignments/dynamic-multimodal-personalization
python3.11 -m venv .venv-image
source .venv-image/bin/activate
pip install -r requirements-image.txt
python -m uvicorn app.image_worker:app --host 127.0.0.1 --port 8001
```

Install Python 3.11 if `python3.11` is unavailable. First startup downloads model weights and warms the worker. Keep both model services running, then generate from the local studio. Outputs that miss the 2.5-second API budget still fall back. Review model licenses before commercial use. These are open-weight model integrations; model licenses are distinct from software licenses.

## Redeploy the frontend

```sh
firebase login
firebase deploy --only hosting --project multimodal-personalization-379
```

Run from the project root. The Firebase CLI is already authenticated on this machine.

## Deploy the Python API later

After billing is enabled and Google Cloud CLI is configured with Python 3.10–3.14:

```sh
gcloud run deploy personalization-api --source . --project multimodal-personalization-379 --region us-central1 --allow-unauthenticated --max-instances 2
```

This deploys the API container, not model services. Configure private reachable `OLLAMA_URL`, `IMAGE_URL`, and an `API_KEY` on the Cloud Run service before exposing model workloads. Never place a persistent privileged key in frontend source code. Use a gateway/authenticated proxy for production access. The demo's optional key field is intended for controlled testing only.

Use the returned HTTPS API URL in the studio's “Connect the live API” controls. CORS permits the two Firebase project domains. For a permanent same-origin proxy, add a Firebase Hosting rewrite for `/v1/**` to the deployed `personalization-api` Cloud Run service in `us-central1`, before any catch-all routing. Deploy only after verifying backend authentication and model connectivity. Cloud costs and real generation latency require separate validation.

## Loom walkthrough (about 3 minutes)

[Show the Firebase project page.]

Hello, I’m Yatheendra. This is my Dynamic Multi-Modal Personalization project. It personalizes marketing copy and visuals using customer interests and recent behavior, while keeping the output grounded in a brand’s voice.

[Point to the mode banner.]

This Firebase deployment is an interactive browser fallback demo. It lets reviewers explore the experience without requiring model infrastructure. It clearly labels fallback output. The Python API and model workflows are included in the repository and can be run locally. I have not benchmarked live model inference on this machine yet.

[Change the product to Everyday travel bag, interests to travel, and recent behavior to viewed bags. Click Create personalized content.]

Here I enter a product, a marketing channel, a customer segment, interests, and recent actions. The demo returns conservative personalized copy and a branded campaign template. The response inspector shows the mode, status, and payload structure. Changing the interests changes the fallback copy.

[Open the local API documentation at localhost:8000/docs. Expand POST /v1/generate and execute an example.]

The backend is a FastAPI service. It validates requests and retrieves relevant documents from the trusted brand knowledge base using TF-IDF cosine similarity. It adds the brand voice and retrieved context to the prompts for both modalities. Text generation integrates with Llama through Ollama, and image generation uses a separate SDXL Turbo worker.

The model calls run concurrently. The API has a 2.5-second response budget that includes waiting for capacity. If a model is unavailable or too slow, the service keeps any successful result and returns a labeled fallback for the other modality. This is a response-time strategy; it does not guarantee fresh AI generation in under three seconds.

[Show the repository files, tests, /health and /metrics.]

The service includes a bounded cache, concurrency controls, request identifiers, structured logs, and Prometheus metrics. Logs avoid recording user prompts and behavior profiles. Automated tests cover retrieval, caching, validation, authentication, provider failure, and deadline behavior with 24 simultaneous requests.

The README explains setup, the API contract, deployment, and current limitations. The next deployment step is enabling billing for a Cloud Run backend and connecting warmed model services, then measuring real model quality and latency on suitable hardware.

Thank you for reviewing my project.

## Recording and submission checklist

1. Start the API locally and open the Firebase demo, API docs, repository and terminal.
2. Run `python -m pytest -q` before recording so you can show the result.
3. Record your screen and narration in Loom. Do not show API keys, credentials or unrelated tabs.
4. Enable a sharing setting your reviewers can access, copy the video URL, and check it in an incognito window.
5. Paste the project URL, repository URL and your actual Loom URL into the submission form. The screenshot says at least one link is required; supplying all three makes the work easier to review.
