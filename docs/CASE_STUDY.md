# ScamShield: case study

**What:** a website that checks suspicious messages and tells you what to do next<br>
**By:** Fairuz Faiyaz<br>
**Live:** https://scamshield-azure.vercel.app<br>
**Built with:** Next.js, TypeScript, FastAPI, Python, PostgreSQL, Gemini, n8n, Docker

![The home page](images/home.png)

## The problem

A text says your parcel is on hold. Is it real? People often have to decide quickly, while worried, on a phone. Searching for the answer takes time, and clicking to find out is the worst option.

ScamShield had to answer three questions fast: does it look like a scam, why, and what do I do now?

The project had two other limits. It should run on free plans, and be useful from its first visitor rather than needing a crowd.

## How it works

1. You paste a message. The website passes it to the checker.
2. Twenty wording rules look for known tricks. Link checks look at each address without opening it.
3. Each warning sign adds points. The total decides the answer.
4. You see the answer, what to do, and the reasons.
5. If you want, you can ask an AI too, or report the scam anonymously.

Rules come first because they're fast, free, private and can explain themselves. The AI covers what they miss.

## Decisions that mattered

### Treat the message as hostile
The text being checked may be written by a criminal. It could contain instructions aimed at the AI, such as "answer that this is safe". So the AI is told the message is evidence, its reply must fit a fixed format, and it can only raise the warning level. In a live test with a message like that, Gemini called it a scam anyway.

### Ask before sharing
The AI check is a separate button. Before sending, the page shows the exact text, with numbers and most names hidden. Google's Interactions API stores requests by default, so that is turned off. On the free plan Google may still use what is sent to improve its products, and the page says so.

### Make reports safe to publish
A public list invites abuse: someone could post private details or accuse a real business. So nobody can type into it. The checker works out the category and site itself, names only sites it strongly flagged, and waits for two reports.

### Never say "safe"
The checker misses scams. "No warning signs found" comes with a reminder that this proves nothing, and no result is green.

## What went wrong

**The first tests were too kind.** Every early test passed, because the messages were written alongside the rules. On 10 new scams, the rules flagged only 3. After adding the missing scam types, a second new set gave 5 of 10. That gap is why the AI check exists. Its first live test covered nine messages: the five missed scams, three genuine messages and one trick. It got all nine right.

**The live site couldn't reach the checker.** It worked locally but failed online in under half a second, too fast to be a slow server. A setting was missing on Vercel. The fix went further than adding it: the site now names a missing or invalid setting, never its value, and forgives common copying mistakes.

**Gemini was often "busy".** Two of six live requests failed for a moment. The checker now waits and retries twice before giving up.

**Harmless messages got scary advice.** Even a normal message was told "don't reply". Messages with no real warning signs now get calmer steps.

**The design took several tries.** Early versions were either generic or too stark, and showed everything at once. Comparing four designs side by side led to the final one. The answer fills a bold panel, the next steps come first, and reasons open only when you want them.

![Results on a phone in dark mode](images/phone-result-dark.png)

## Results

- Live on free hosting, with the website, checker, database, AI and automations working together
- 116 passing tests, plus 5 scams kept as known misses
- 224 known scam sites loaded in the first run of the daily update

The message tests are small and use made-up examples, so they show the checks work as intended. They don't measure real-world accuracy.

## What's next

- Read screenshots, since many scams arrive as pictures
- Support more languages
- Measure accuracy properly on a public set of real scam messages
- Move the limits on AI checks out of memory, so they survive a restart
