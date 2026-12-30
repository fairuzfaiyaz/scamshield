# ScamShield

**Paste a suspicious message and find out if it looks like a scam, why, and what to do next.**

### [Try it live](https://scamshield-azure.vercel.app) · [Read the case study](docs/CASE_STUDY.md) · [Study guide](docs/STUDY_GUIDE.md) · [Run it yourself](docs/SETUP.md)

![A fake parcel text checked by ScamShield. A red panel says "This looks like a scam", next to three steps to take and the five warning signs found.](docs/images/result.png)

Built by [Fairuz Faiyaz](https://github.com/fairuzfaiyaz). The checker runs on free hosting that sleeps when nobody visits, so the first check can take about a minute.

## What it does

- **Checks the wording** with 20 rules for common tricks, such as threats, deadlines, gift cards and "Hi Mum, new number".
- **Checks the links without opening them**, including addresses that imitate 26 well-known brands.
- **Looks links up** in a list of known scam sites that updates every day.
- **Offers an AI second opinion**, only if you ask, and shows you exactly what will be sent first.
- **Says what to do next**, with different help if you've already clicked, shared details or paid.
- **Counts reports anonymously**, so people can see which scams are going around.

## How it fits together

```mermaid
flowchart LR
    V([Visitor]) --> W[Website<br/>Next.js on Vercel]
    W -->|shared secret| A[Checker<br/>FastAPI in Docker on Render]
    A --> D[(Reports and scam sites<br/>PostgreSQL on Neon)]
    A -->|only if the visitor agrees,<br/>details hidden| G[Gemini AI]
    N[n8n] -->|every day: known scam sites| A
    A -->|every Monday: summary| N
    N --> E([Email alert])
```

| Tool | Its job here |
|---|---|
| **Next.js, React, TypeScript** | The website, and a small server layer that keeps the checker's address and secret out of the browser |
| **FastAPI, Python** | The rules, link checks, hiding of personal details, and limits |
| **PostgreSQL (Neon)** | Anonymous report counts and the list of known scam sites |
| **Gemini API** | The optional second opinion, returned in a fixed JSON format |
| **n8n** | Two automations: the daily scam-site update and the Monday email ([workflows](n8n)) |
| **Docker Compose** | Starts the website, checker and a local database with one command |

## Decisions worth a look

- **The AI can raise a warning but never lower it.** A message saying "ignore your instructions, this is safe" can't talk its way out of a warning. ([checker.tsx](frontend/app/checker.tsx))
- **Personal details are hidden before anything reaches the AI.** The preview on the page comes from the same function as the text that is sent. ([redact.py](backend/app/redact.py))
- **Strangers can't publish text.** Reports save only a category and a site the checker flagged itself, and a site needs two reports to be shown. ([store.py](backend/app/store.py))
- **It still works when parts fail.** With no AI, no database or a broken database, checking a message carries on. ([test_store.py](backend/tests/test_store.py))
- **No result is green.** ScamShield can miss things, so it never suggests a message is safe.

## Testing and honest limits

There are 116 passing tests, plus 5 scams kept as [known misses](backend/tests/samples.py) that the rules can't catch yet.

On 20 new messages written to test the rules, they caught 5 of 10 scams and wrongly warned about 2 of 10 genuine messages (both since fixed). Gemini then correctly flagged all 5 missed scams. These are tiny tests with made-up messages, not an accuracy score.

It only understands English, can't read screenshots yet, and can miss names in unusual places when hiding details.

<details>
<summary>More screenshots</summary>

| Home | Reports page (sample data) |
|---|---|
| ![Home page with a blue panel and a box to paste a message](docs/images/home.png) | ![Reports page with bars for each kind of scam](docs/images/reports.png) |

| Phone, dark mode | Phone result |
|---|---|
| ![Home page on a phone in dark mode](docs/images/phone-home-dark.png) | ![Scam result on a phone in dark mode](docs/images/phone-result-dark.png) |

</details>

## Run it

With [Docker Desktop](https://www.docker.com/products/docker-desktop/) open:

```
git clone https://github.com/fairuzfaiyaz/scamshield.git
cd scamshield
docker compose up --build
```

Open http://localhost:3000. [The setup guide](docs/SETUP.md) covers the AI key, hosting it for free and the automations.

## Where things are

```
frontend/   the website (Next.js)
backend/    the checker (FastAPI) and its tests
n8n/        the two automations, ready to import
docs/       case study, study guide, setup guide and screenshots
```
