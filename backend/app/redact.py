"""Hide personal details before a message is sent to the AI.

Numbers and email names are hidden reliably. People's names are only caught in
common places (greetings, introductions, sign-offs), which is why the website
shows the exact text and asks before sending it.
"""

import re

from .links import find_links

_NAME = r"[A-Z][a-z'-]+(?: [A-Z][a-z'-]+)?"
_NOT_NAMES = r"(?!(?:Mum|Mom|Dad|Grandma|Grandpa|Nan|Sir|Madam|Customer|User|Client|Member|Friend|Valued|There|Team|All|Your|The|This|We|You|It|I)\b)"
_NAME_PLACES = [
    re.compile(rf"(\b(?i:(?:hi|hey|hello|dear)(?: (?:mr|mrs|ms|dr|miss)\.?)?|(?:mr|mrs|ms|dr|miss)\.?) )(?!(?i:mr|mrs|ms|dr|miss)\b){_NOT_NAMES}{_NAME}"),
    re.compile(rf"(\b(?i:my name is|this is|i am|i'm|it's) ){_NOT_NAMES}{_NAME}(?=[\s,.!?]|$)"),
    re.compile(rf"((?i:thanks|regards|love|cheers|sincerely)[,!]?\s+){_NOT_NAMES}{_NAME}(?=\s*(?:$|\n))"),
]
_MONEY = re.compile(r"(?:[$£€₹]\s?\d[\d,.]*|\b\d[\d,.]*\s?(?:dollars|pounds|euros|rupees|usd|gbp|eur|inr|btc|usdt|%))", re.IGNORECASE)
# Anything with four or more digits: phones, codes, cards, account and order numbers.
_NUMBER = re.compile(r"\+?\(?\d(?:[\s().-]{0,2}\d){3,}")


def _hide_numbers(text: str) -> str:
    out, last = [], 0
    for m in _MONEY.finditer(text):  # amounts matter for spotting scams and identify nobody
        out += [_NUMBER.sub("[number]", text[last : m.start()]), m.group()]
        last = m.end()
    return "".join(out) + _NUMBER.sub("[number]", text[last:])


def _hide_words(text: str) -> str:
    for pattern in _NAME_PLACES:
        text = pattern.sub(r"\1[name]", text)
    return _hide_numbers(text)


def redact(message: str) -> str:
    text = message.replace("’", "'").replace("‘", "'")
    out, last = [], 0
    for link in find_links(text):
        out.append(_hide_words(text[last : link.start]))
        # Paths often carry personal codes, so only the site's name is kept.
        out.append(f"[someone]@{link.host}" if link.kind == "email" else f"{link.host}/…")
        last = link.end
    out.append(_hide_words(text[last:]))
    return "".join(out)
