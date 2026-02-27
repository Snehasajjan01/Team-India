# AI Bharat Content Transformer (MVP)

Upload a PDF and get a structured explanation (JSON) + a spoken script (≤ 1 minute) as text + MP3.

## Run locally

1. Install dependencies:

```bash
pip install -r requirements.txt
```

2. Set your API key (PowerShell):

```powershell
$env:OPENAI_API_KEY="YOUR_KEY_HERE"
```

Optional:
- `OPENAI_MODEL` (default: `gpt-4o-mini`) — only if you choose to enable LLM quality later

3. Start the app:

```bash
streamlit run main.py
```

## Run on Replit

- Add a Secret named `OPENAI_API_KEY`
- (Optional) Add `OPENAI_MODEL`
- Set the Run command to:

```bash
streamlit run main.py --server.port 8080 --server.address 0.0.0.0
```

## Notes

- Only text-based PDFs are supported. Scanned/image-only PDFs will show an error.
- Output includes:
  - Fixed JSON schema for government schemes
  - Spoken script (kept short for ≤ 1 minute)
- Output language options: English, Hindi, Kannada, Telugu, Tamil
- **No API key is required** (offline extraction + free translation). If translation or TTS services are blocked by network, those steps may fail.
