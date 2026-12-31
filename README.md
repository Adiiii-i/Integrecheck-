# Integrecheck (Experimental Prototype)

Lightweight AI text-analysis web prototype backed by a threaded Python `http.server` proxy forwarding `/api/analyze` requests to NVIDIA's chat completions endpoint.

## Setup

```bash
export NVIDIA_API_KEY="your_key_here"
python3 backend/server.py
```

Then open `http://localhost:5005`.

## Status & Limitations

- Experimental single-threaded-development prototype; uses Python's stdlib `http.server` without authentication or persistent storage.
- `NVIDIA_API_KEY` must be supplied via environment variable (returns HTTP `503` when unset).

## License

MIT License — see [LICENSE](LICENSE).
