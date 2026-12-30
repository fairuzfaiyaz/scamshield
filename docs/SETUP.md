# Set up ScamShield

## Run it on your computer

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
2. In n8n, import the two files in [`n8n/`](../n8n), then create a **Header Auth** credential with the name `X-Automation-Secret` and that password as the value.
   Choose it in both workflows, and change the web addresses to your own.
3. In the Monday workflow, connect Gmail and enter who should get the email.
4. Publish both. One workflow sends the [OpenPhish](https://openphish.com/) list to `/automation/bad-links` every morning.
   The other reads `/automation/weekly` every Monday and emails you a summary.

## Change it

- Add a scam type: add a `Rule` in `backend/app/rules.py`.
- Add your bank or courier: add it to `BRANDS` in `backend/app/links.py`.
- Add an example to `backend/tests/samples.py`, then run `.venv/bin/python -m pytest` in `backend/`.
  Set `TEST_DATABASE_URL` to an empty, throwaway database to run the database tests too: they erase its reports.
