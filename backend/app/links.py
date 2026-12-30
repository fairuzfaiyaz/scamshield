"""Find links in a message and judge them by their address alone.

Nothing in this file ever opens a link or uses the network.
"""

import ipaddress
import re
from dataclasses import dataclass, field
from urllib.parse import urlsplit

import tldextract

# An empty suffix_list_urls makes tldextract use its built-in list, never the network.
_extract = tldextract.TLDExtract(suffix_list_urls=(), cache_dir=None)

# Brand name -> the real domains it uses. Add your local banks and couriers here.
BRANDS: dict[str, set[str]] = {
    "PayPal": {"paypal.com", "paypal.me"},
    "Amazon": {"amazon.com", "amzn.to", "amazonaws.com"},
    "Apple": {"apple.com", "icloud.com"},
    "Microsoft": {"microsoft.com", "live.com", "office.com", "microsoftonline.com", "outlook.com"},
    "Netflix": {"netflix.com"},
    "Google": {"google.com", "goo.gl", "forms.gle", "youtube.com", "gmail.com"},
    "Facebook": {"facebook.com", "fb.com", "fb.me", "facebookmail.com"},
    "Instagram": {"instagram.com"},
    "WhatsApp": {"whatsapp.com", "wa.me"},
    "Coinbase": {"coinbase.com"},
    "Chase": {"chase.com"},
    "WellsFargo": {"wellsfargo.com"},
    "BankOfAmerica": {"bankofamerica.com"},
    "HSBC": {"hsbc.com", "hsbc.co.uk"},
    "Barclays": {"barclays.co.uk", "barclays.com"},
    "USPS": {"usps.com"},
    "FedEx": {"fedex.com"},
    "DHL": {"dhl.com"},
    "UPS": {"ups.com"},
    "RoyalMail": {"royalmail.com"},
    "Evri": {"evri.com"},
    "HMRC": {"gov.uk"},
    "IRS": {"irs.gov"},
    "SBI": {"sbi.co.in", "onlinesbi.sbi", "sbi.bank.in"},
    "HDFC": {"hdfcbank.com", "hdfc.bank.in"},
    "ICICI": {"icicibank.com", "icici.bank.in"},
}
SPOKEN = {"WellsFargo": "Wells Fargo", "BankOfAmerica": "Bank of America", "RoyalMail": "Royal Mail"}

SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd", "buff.ly", "cutt.ly",
    "rebrand.ly", "rb.gy", "t.ly", "shorturl.at", "tiny.cc", "s.id",
}
RISKY_SUFFIXES = {
    "top", "xyz", "icu", "click", "live", "buzz", "cfd", "sbs", "rest", "monster", "cam",
    "tk", "ml", "ga", "cf", "gq", "zip", "mov", "bond", "vip", "win", "loan", "work", "cyou",
}

LINK_RE = re.compile(
    r"""(?P<url>\b(?:https?|hxxps?)://[^\s<>"']+)
      | (?P<email>\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+)
      | (?P<bare>(?<![@\w.-])[\w-]+(?:\.[\w-]+)+(?:[/?][^\s<>"']*)?)""",
    re.VERBOSE | re.IGNORECASE,
)
_LOOKALIKE_CHARS = str.maketrans({"0": "o", "1": "l", "3": "e", "4": "a", "5": "s", "7": "t"})


@dataclass
class Link:
    text: str
    start: int
    end: int
    kind: str  # "link" or "email"
    host: str
    domain: str  # the part someone actually had to register
    suffix: str
    is_ip: bool = False
    has_userinfo: bool = False
    problems: list[str] = field(default_factory=list)
    serious: bool = False


def find_links(text: str) -> list[Link]:
    found = []
    for m in LINK_RE.finditer(text):
        raw = m.group().rstrip(".,;:!?)]}*_")
        kind = m.lastgroup
        userinfo = False
        if kind == "email":
            host = raw.rsplit("@", 1)[1]
        else:
            url = raw if kind == "url" else "http://" + raw
            try:
                parts = urlsplit(re.sub(r"^hxxp", "http", url, flags=re.IGNORECASE))
                host = parts.hostname or ""
            except ValueError:
                continue
            userinfo = "@" in parts.netloc
        shown_host = host
        host = host.lower().rstrip(".")
        try:
            ipaddress.ip_address(host)
            is_ip = True
        except ValueError:
            is_ip = False
        if is_ip:
            # A bare 1.2.3.4 is as likely to be a version number as a link.
            if kind == "bare" and "/" not in raw:
                continue
            domain, suffix = host, ""
        else:
            ext = _extract(host)
            if not ext.suffix or not ext.domain:
                continue
            # "See you today.It was fun" is a missing space, not the site today.it
            if kind == "bare" and raw.rsplit(".", 1)[-1].istitle():
                continue
            domain, suffix = f"{ext.domain}.{ext.suffix}", ext.suffix
        found.append(
            Link(
                text=raw,
                start=m.start(),
                end=m.start() + len(raw),
                kind="email" if kind == "email" else "link",
                host=host or shown_host,
                domain=domain,
                suffix=suffix,
                is_ip=is_ip,
                has_userinfo=userinfo,
            )
        )
    return found


def host_key(host: str) -> str:
    return host.lower().removeprefix("www.")


def hosts_to_block(urls: list[str]) -> set[str]:
    """Turn a feed of scam links into sites, leaving out big shared sites that scammers merely use."""
    out = set()
    for url in urls:
        for link in find_links(url.strip())[:1]:
            if link.kind == "link" and link.domain not in SHORTENERS and not any(is_official(link, b) for b in BRANDS):
                out.add(host_key(link.host))
    return out


def is_official(link: Link, brand: str) -> bool:
    if any(link.host == d or link.host.endswith("." + d) for d in BRANDS[brand]):
        return True
    # Big brands own amazon.fr, google.de and so on, so allow ordinary country endings.
    last = link.suffix.rsplit(".", 1)[-1]
    name = link.domain.split(".", 1)[0]
    return name == brand.lower() and len(last) == 2 and last not in RISKY_SUFFIXES


def _one_edit_apart(a: str, b: str) -> bool:
    if a == b or abs(len(a) - len(b)) > 1:
        return False
    if len(a) > len(b):
        a, b = b, a
    i = 0
    while i < len(a) and a[i] == b[i]:
        i += 1
    return a[i + 1 :] == b[i + 1 :] if len(a) == len(b) else a[i:] == b[i + 1 :]


def imitated_brand(link: Link) -> str | None:
    """Return the brand this address pretends to be, if any."""
    if link.is_ip or any(is_official(link, b) for b in BRANDS):
        return None
    words = [w for w in re.split(r"[.-]", link.host[: -len(link.suffix) - 1]) if w]
    joined = "".join(words)
    for brand in BRANDS:
        name = brand.lower()
        if name in words or (len(name) >= 6 and name in joined):
            return brand
        for word in words:
            # appleid-check.example, irsgov.example
            if word in {name + extra for extra in ("id", "support", "help", "login", "gov", "pay", "secure", "track")}:
                return brand
            plain = word.translate(_LOOKALIKE_CHARS).replace("rn", "m").replace("vv", "w")
            if plain != word and (plain == name or (len(name) >= 6 and name in plain)):
                return brand
            if len(name) >= 7 and _one_edit_apart(word, name):
                return brand
    return None


def mentioned_brands(text: str) -> list[str]:
    """Brands named in the text. Case matters, so 'chase' and 'ups' stay ordinary words."""
    out = []
    for brand in BRANDS:
        name = SPOKEN.get(brand, brand)
        if re.search(rf"(?<![\w.@/-])(?:{re.escape(name)}|{re.escape(name.upper())})(?![\w-]|\.\w)", text):
            out.append(brand)
    return out
