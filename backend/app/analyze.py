"""Combine the wording and link checks into one result with advice."""

import re

from .links import (BRANDS, RISKY_SUFFIXES, SHORTENERS, SPOKEN, find_links, host_key, imitated_brand,
                    is_official, mentioned_brands)
from .rules import RULES, find_evidence

HIGH, MEDIUM = 60, 25

# What a report is filed under. The first match wins, so specific tricks come before general ones.
KINDS = [
    ("new_number", "Family member on a new number"),
    ("safe_account", "Fake bank or police call to move money"),
    ("remote_access", "Fake tech support"),
    ("inheritance", "Inheritance or shared fortune"),
    ("job", "Fake job"),
    ("investment", "Fake investment"),
    ("stranger_invest", "Fake investment"),
    ("unseen_deposit", "Fake rental or sale"),
    ("stranded", "Fake emergency"),
    ("gift_card", "Gift card request"),
    ("prize", "Fake prize"),
    ("callback", "Fake bill or refund"),
    ("lookalike", "Pretending to be a company"),
    ("fee", "Fake fee or fine"),
    ("credentials", "Stealing passwords or codes"),
    ("crypto_payment", "Crypto or wire payment"),
    ("known_bad", "Known scam website"),
]
OTHER = "Something else"

COMMON_ENGLISH = set("the a an is are was be to of and in on for you your we i it this that my me have has "
                     "please hi hello with from at will can not or if".split())


def _signal(id, title, why, weight, spans):
    return {"id": id, "title": title, "why": why, "weight": weight,
            "evidence": [{"start": s, "end": e} for s, e in spans]}


def _link_signals(text: str, links: list, bad_sites: frozenset[str]) -> list[dict]:
    signals = {}

    def add(link, id, title, why, weight, note):
        link.problems.append(note)
        # Only these are strong enough to name a site in a public report.
        link.serious = link.serious or id in {"known_bad", "lookalike", "hidden_address"}
        if id in signals:
            signals[id]["evidence"].append({"start": link.start, "end": link.end})
        else:
            signals[id] = _signal(id, title, why, weight, [(link.start, link.end)])

    named = mentioned_brands(text)
    for link in links:
        if link.kind == "link" and host_key(link.host) in bad_sites:
            add(link, "known_bad", "The link is on a list of known scam sites",
                f"“{link.host}” was reported as a scam site to OpenPhish, a public list.", 70, "Known scam site")
        fake = imitated_brand(link)
        if fake:
            name = SPOKEN.get(fake, fake)
            add(link, "lookalike", f"The address pretends to be {name}",
                f"It uses {name}'s name, but “{link.domain}” isn't an address we know {name} uses. "
                "What counts is the last part, just before the first single slash.", 60, f"Not {name}'s known address")
        if link.has_userinfo:
            add(link, "hidden_address", "The link hides where it really goes",
                f"Everything before the @ sign is a decoy. It really goes to “{link.host}”.", 45,
                "Real address hidden after an @ sign")
        if link.is_ip:
            add(link, "ip_link", "The link is a bare number, not a name",
                "Real companies use a website name. A bare number hides who owns the site.", 35, "Number instead of a name")
        if "xn--" in link.host or not link.host.isascii():
            add(link, "odd_letters", "The address has unusual letters",
                "Letters from other alphabets can look identical to normal ones and copy a real site's name.", 35,
                "Contains look-alike letters")
        if link.kind == "email":
            continue
        if link.domain in SHORTENERS:
            add(link, "shortener", "The link is shortened",
                "A short link hides the real destination, so you can't see where it goes.", 15, "Destination is hidden")
        if link.suffix.rsplit(".", 1)[-1] in RISKY_SUFFIXES:
            add(link, "risky_ending", f"The link ends in .{link.suffix}",
                "This ending is cheap to register and often used for throwaway scam sites.", 20, "Ending often used by scams")
        if named and not fake and link.domain not in SHORTENERS and not any(is_official(link, b) for b in BRANDS):
            name = SPOKEN.get(named[0], named[0])
            add(link, "brand_mismatch", f"It mentions {name}, but the link goes elsewhere",
                f"“{link.domain}” isn't an address we know {name} uses. Open their app or type their address yourself.",
                20, f"Not {name}'s known address")
    return list(signals.values())


def _advice(ids: set[str]) -> dict[str, list[str]]:
    nothing = ["Don't reply, click links or call numbers in the message.",
               "Contact the person or company using a number, app or address you already trust.",
               "Block the sender and report the message in your messaging or email app."]
    if "new_number" in ids:
        nothing[1] = "Call your family member on their old number before you do anything else."
    return {
        "nothing": nothing,
        "clicked": ["Close the page and don't type anything into it.",
                    "Delete anything it downloaded, and don't open or install it.",
                    "Update your device and run a security scan.",
                    "Watch your accounts for anything you don't recognise."],
        "shared": ["Change that password now, and anywhere else you use it.",
                   "Turn on two-step sign-in for your email and bank.",
                   "If you gave card or bank details or a code, call your bank now using the number on your card."],
        "paid": ["Call your bank now using the number on your card. Ask them to stop or reverse the payment.",
                 "Save the messages, receipts, names and numbers as proof.",
                 "Report it to the police or your country's fraud service.",
                 "Ignore anyone who offers to get your money back for a fee. That's a second scam."],
    }


def _report(ids: set[str], links: list) -> dict:
    """What would be saved if someone reports this message: a category, and a site only if we flagged it."""
    kind = next((name for id, name in KINDS if id in ids), OTHER)
    site = next((l.domain for l in links if l.kind == "link" and l.serious), None)
    return {"kind": kind, "site": site}


def analyze(message: str, bad_sites: frozenset[str] = frozenset()) -> dict:
    # Same-length swap, so evidence positions still match the original message.
    text = message.replace("’", "'").replace("‘", "'")
    links = find_links(text)
    signals = [_signal(r.id, r.title, r.why, r.weight, spans)
               for r in RULES if (spans := find_evidence(r, text))]
    signals += _link_signals(text, links, bad_sites)
    ids = {s["id"] for s in signals}

    has_link = any(l.kind == "link" and not any(is_official(l, b) for b in BRANDS) for l in links)
    if has_link and ids & {"threat", "credentials", "prize", "fee"}:
        signals.append(_signal("pressure_link", "It pushes you towards a link",
                               "A worrying or exciting claim plus a link is the most common scam recipe.", 15,
                               [(l.start, l.end) for l in links if l.kind == "link"]))

    signals.sort(key=lambda s: -s["weight"])
    score = min(100, sum(s["weight"] for s in signals))
    if score >= HIGH:
        level, headline = "high", "This looks like a scam"
    elif score >= MEDIUM:
        level, headline = "medium", "Be careful with this one"
    elif signals:
        level, headline = "low", "Only small warning signs"
    else:
        level, headline = "none", "No warning signs found"

    words = re.findall(r"[^\W\d_]+", text.lower())
    not_english = len(words) >= 5 and not COMMON_ENGLISH & set(words)
    return {
        "level": level,
        "headline": headline,
        "score": score,
        "signals": signals,
        "links": [{"text": l.text, "kind": l.kind, "domain": l.domain, "problems": l.problems} for l in links],
        "advice": _advice(ids),
        "report": _report(ids, links),
        "language_warning": not_english,
    }
