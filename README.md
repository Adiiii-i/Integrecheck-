# Integrecheck

Small HTTP proxy (`backend/server.py`) around NVIDIA's chat completions API with a static HTML/JS frontend (`frontend/`).

Run locally (requires `NVIDIA_API_KEY`):

```bash
export NVIDIA_API_KEY="your_key_here"
python3 backend/server.py
```

Open `http://localhost:5005`. Without `NVIDIA_API_KEY`, `/api/analyze` returns HTTP `503`.
