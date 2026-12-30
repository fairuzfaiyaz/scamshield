# ScamShield

Paste a suspicious message and see how risky it looks, why, and what to do next.

## Start it

**With Docker** (install [Docker Desktop](https://www.docker.com/products/docker-desktop/) and open it first):

```
docker compose up --build
```

Then open http://localhost:3000. Press Ctrl+C to stop.

To turn on the AI check, copy `.env.example` to a new file named `.env`, paste in a free key from
[Google AI Studio](https://aistudio.google.com/apikey), and start it again. Everything else works without a key.
Never share your `.env` file.

**Without Docker** (needs Python 3.13 and Node.js 22), first copy `.env.example` to `.env`
(the key can stay blank), then use two terminals:

```
cd backend
python -m venv .venv
.venv/bin/pip install -r requirements-dev.txt      # Windows: .venv\Scripts\pip
.venv/bin/python -m uvicorn app.main:app --reload --env-file ../.env  # Windows: .venv\Scripts\python
```

```
cd frontend
npm install
npm run dev
```

## How it works

1. `frontend/` (Next.js) shows the page and sends the message to its own `/api/check` route.
2. That route passes it to `backend/` (FastAPI).
3. `backend/app/rules.py` looks for scam wording. `backend/app/links.py` judges web addresses without opening them.
4. `backend/app/analyze.py` adds up the warning signs and picks the result and advice.

With the backend running without Docker, http://localhost:8000/docs lets you try it directly.

5. If you press **Send to AI**, `backend/app/redact.py` hides numbers and most names, then `backend/app/ai.py` asks
   Gemini. The AI can raise the warning level but never lower it.

## Change it

- Add a scam type: add a `Rule` in `backend/app/rules.py`.
- Add your bank or courier: add it to `BRANDS` in `backend/app/links.py`.
- Add an example to `backend/tests/samples.py`, then run `.venv/bin/python -m pytest` in `backend/`.

## Limits

- It understands English only, and can't read screenshots yet.
- It misses scams with unusual wording. On 20 new messages written to test it, it caught 5 of 10 scams and
  wrongly warned about 2 of 10 genuine ones (both since fixed). That is a tiny test, not a real accuracy figure.
- Messages are not saved or logged by ScamShield. The AI check sends the hidden-details version to Google, which may use
  it to improve its products on the free tier. Names in unusual places can slip through, so the page shows the text first.
- The free AI tier has daily limits.

## Next steps

Saved anonymous reports (PostgreSQL), going online, then n8n for daily bad-link updates.
