# ScamShield study guide

How each part of ScamShield works, in plain words, with common questions and answers.

## The 30-second answer
"ScamShield checks suspicious messages. You paste a text, and it tells you if it looks like a scam, why, and what to do. The website is Next.js, the checker is a Python API made with FastAPI, reports are in PostgreSQL, Gemini gives an optional second opinion, and n8n updates a list of scam sites every day. It's live on free hosting."

## What you did yourself
These are all true, so say them with confidence:
- Chose the idea after comparing ten, because it's useful with only one user.
- Set the limits: modern tools and free plans.
- Set up and connected Render, Vercel, Neon, Gemini and n8n, including their secrets.
- Tested it live, reported problems, and replaced keys that had been shared.
- Rejected two designs and chose the direction of the final one.

## Follow one message through the code
1. `frontend/app/checker.tsx`: you press **Check message**, and the browser sends it to `/api/check`.
2. `frontend/lib/proxy.ts`: Vercel's server adds a secret and passes it to Render. The browser never sees the secret.
3. `backend/app/main.py`: FastAPI checks the secret and the message length.
4. `backend/app/rules.py`: 20 patterns look for scam wording.
5. `backend/app/links.py`: finds the real website in each link, without opening it.
6. `backend/app/analyze.py`: adds the points. 60 or more is a scam, 25 to 59 is a warning.
7. The answer goes back as JSON, and the page shows it.

## The tools in one line each
- **Next.js:** builds the website, and can also run small bits of code on a server.
- **FastAPI:** turns Python functions into web addresses that other programs can call.
- **API:** a way for two programs to talk. Yours receives a message and returns a result.
- **PostgreSQL:** a database, which stores information in tables. You have two: `reports` and `bad_sites`.
- **Docker:** packs each part with everything it needs, so it runs the same on any computer.
- **n8n:** runs jobs on a schedule without you.
- **Environment variable:** a setting kept outside the code. Secrets go here so they never reach GitHub.

## Likely questions

**Why use rules if you have AI?**
Rules are instant, free and private, and can say exactly why. AI is better with new wording, so it's the optional second step.

**What if a scam tells the AI to say it's safe?**
That's called prompt injection. The AI can only raise the warning, never lower it, so the trick can't remove a warning.

**How do you protect privacy?**
Messages are never saved. The AI gets a copy with numbers and most names hidden, only after the person agrees. Reports save a category and a flagged site.

**How accurate is it?**
"I don't have a real accuracy figure. On 20 made-up messages, the rules caught 5 of 10 scams and wrongly flagged 2 of 10 genuine ones. The AI caught the 5 that were missed. Next I'd test it on a public set of real messages."

**What was the hardest problem?**
"The live site couldn't reach the checker although it worked locally. It failed in under half a second, so it wasn't a slow server. A setting was missing on Vercel. Now the site names which setting is wrong."

**How do you stop people using up your free AI checks?**
Each visitor gets 10 an hour and everyone shares 300 a day. The count is in memory, so it resets when the server restarts.

**What would break with many users?**
The free server sleeps and is small, and the limits only work with one server. I'd pay for hosting that stays on and keep the counts in a shared store such as Redis.

**What would you improve?**
Screenshots, more languages and a proper accuracy test.

## Practise this
1. Run it with `docker compose up --build`.
2. Add your own bank to `BRANDS` in `links.py`, then check a fake address for it.
3. Add a scam message to `backend/tests/samples.py` and run the tests.
4. Explain the diagram in the README out loud, without notes.

Doing 2 and 3 yourself gives you real code changes to talk about. Commit them under your own name.

## For your CV
**ScamShield**, scamshield-azure.vercel.app
- Built and launched a live scam-message checker using Next.js, FastAPI, PostgreSQL and Docker, developed with AI coding tools
- Added an opt-in Gemini check that hides personal details and can't be tricked into lowering a warning
- Automated daily scam-site updates and a weekly email summary with n8n
