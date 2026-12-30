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

## Put it online for free

**1. Render (the checker)**
1. Open https://render.com/deploy?repo=https://github.com/fairuzfaiyaz/scamshield and sign in with GitHub.
2. Paste your Gemini key when it asks for `GEMINI_API_KEY`, then deploy.
3. Open the new `scamshield-api` service. Copy its address (it ends in `.onrender.com`).
4. Open its **Environment** page and copy the value of `PROXY_SECRET`.

**2. Vercel (the website)**
1. Open https://vercel.com/new, sign in with GitHub and import `scamshield`.
2. Set **Root Directory** to `frontend`.
3. Add two environment variables: `API_URL` (the Render address) and `PROXY_SECRET` (the value you copied).
4. Deploy.

After this, every push to `main` updates both.

**3. Neon (saved reports, optional)**
1. In Vercel, open the project's **Storage** tab, create a **Neon** database on the free plan and connect it to the
   project. If you use Neon without Vercel, create the project at https://neon.com instead.
2. Copy the value of `DATABASE_URL` (it starts with `postgresql://`).
3. In Render, open `scamshield-api`, then **Environment**, and add it as `DATABASE_URL`. The tables create themselves.

**4. n8n (automations, optional)**
1. In Render, add `AUTOMATION_SECRET` (a long random password) if it isn't there already.
2. In n8n, create a **Header Auth** credential with the name `X-Automation-Secret` and that password as the value.
3. One workflow sends the [OpenPhish](https://openphish.com/) list to `/automation/bad-links` every morning.
   The other reads `/automation/weekly` every Monday and emails you a summary.

## How it works

1. `frontend/` (Next.js) shows the page and sends the message to its own `/api/check` route.
2. That route passes it to `backend/` (FastAPI).
3. `backend/app/rules.py` looks for scam wording. `backend/app/links.py` judges web addresses without opening them.
4. `backend/app/analyze.py` adds up the warning signs and picks the result and advice.

With the backend running without Docker, http://localhost:8000/docs lets you try it directly.

5. If you press **Send to AI**, `backend/app/redact.py` hides numbers and most names, then `backend/app/ai.py` asks
   Gemini. The AI can raise the warning level but never lower it.

6. If you press **Report this scam**, `backend/app/store.py` saves only the kind of scam and the site we flagged. A site is
   shown publicly after two reports. Reports are deleted after 180 days.

## Change it

- Add a scam type: add a `Rule` in `backend/app/rules.py`.
- Add your bank or courier: add it to `BRANDS` in `backend/app/links.py`.
- Add an example to `backend/tests/samples.py`, then run `.venv/bin/python -m pytest` in `backend/`.
  Set `TEST_DATABASE_URL` to an empty, throwaway database to run the database tests too: they erase its reports.

## Limits

- It understands English only, and can't read screenshots yet.
- It misses scams with unusual wording. On 20 new messages written to test it, it caught 5 of 10 scams and
  wrongly warned about 2 of 10 genuine ones (both since fixed). That is a tiny test, not a real accuracy figure.
- The list of known scam sites comes from OpenPhish's free community feed. It only covers recent, reported sites.
- Messages are not saved or logged by ScamShield. The AI check sends the hidden-details version to Google, which may use
  it to improve its products on the free tier. Names in unusual places can slip through, so the page shows the text first.
- Each visitor gets 10 AI checks an hour, and everyone together gets 300 a day (`backend/app/limits.py`). Visitors'
  internet addresses are held in memory for the count and never saved.
- The free AI tier has its own limits too.
- Free hosting sleeps when nobody visits, so the first check can take about a minute.

## Next steps

Reading screenshots, and more languages.
