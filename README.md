# JobFit

Flask + SQLite job eligibility portal. Eligibility is calculated deterministically in `eligibility.py`; Sarvam AI only explains results and provides career assistance.

## Setup

1. Create `.env` from `.env.example` and add your real `SARVAM_API_KEY`.
2. Run `venv\\Scripts\\python.exe -m pip install -r requirements.txt`.
3. Run `venv\\Scripts\\python.exe seed.py`.
4. Run `venv\\Scripts\\python.exe app.py`, then open `http://127.0.0.1:5000`.

Demo administrator: `admin@jobfit.demo` / `ChangeMe123!` (change it outside development).

Sarvam SDK routes are server-side: chat/career advice, eligibility explanation, English→Hindi translation, and Saaras v3 voice transcription. Without a key, AI endpoints fail safely while the normal eligibility site continues working.
