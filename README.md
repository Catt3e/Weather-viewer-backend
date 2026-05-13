# Weather-viewer-backend

Backend for Weather viewing app.

## Project structure

```text
app/
├── api/
│   └── routes.py
└── main.py
```

## Run locally

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Start the server:
   ```bash
   uvicorn app.main:app --reload
   ```

Health endpoint: `GET /api/health`
