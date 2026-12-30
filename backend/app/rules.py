"""Wording checks. Each rule is a plain pattern plus the reason shown to the user."""

import re
from dataclasses import dataclass


@dataclass(frozen=True)
class Rule:
    id: str
    title: str
    why: str
    weight: int
    pattern: re.Pattern
    # True: ignore sentences that warn against the thing ("never share this code").
    skip_warnings: bool = False


def _rx(*parts: str) -> re.Pattern:
    return re.compile("|".join(f"(?:{p})" for p in parts), re.IGNORECASE)


WARNING_SENTENCE = re.compile(
    r"\b(?:never|do not|don't|will not|won't|not to)\b[^.!?\n]{0,40}\b(?:share|ask|give|tell|send|disclose|reveal|enter|buy|pay)",
    re.IGNORECASE,
)

RULES = [
    Rule("safe_account", "It asks you to move money to a “safe” account",
         "Banks and police never ask you to move money to keep it safe. This is always a scam.", 60,
         _rx(r"\b(?:safe|secure|holding) account\b(?=.{0,80}\b(?:money|funds|transfer|savings)\b)",
             r"\b(?:move|transfer)\b.{0,40}\b(?:money|funds|savings|balance)\b.{0,40}\b(?:safe|secure|new|holding) account"), True),
    Rule("gift_card", "It wants payment in gift cards",
         "No real company, boss or government office takes payment in gift cards. They can't be traced or refunded.", 45,
         _rx(r"\b(?:buy|purchase|get|pick up|send|pay)\b.{0,50}\b(?:gift ?cards?|steam cards?|itunes cards?|vouchers? codes?)\b",
             r"\bscratch\b.{0,40}\bcodes?\b"), True),
    Rule("inheritance", "It promises a large sum from a stranger",
         "Surprise inheritances and shared fortunes are a very old trick. You're asked for “fees” and the money never comes.", 45,
         _rx(r"\b(?:inheritance|next of kin|late client|unclaimed funds?)\b",
             r"\b(?:million|billion)\s+(?:us\s+)?(?:dollars|pounds|euros|usd)\b.{0,120}\b(?:transfer|share|beneficiary|deposit)\b")),
    Rule("new_number", "It claims to be family on a new number",
         "Scammers pretend to be a child or friend who lost their phone. Call the old number to check.", 45,
         _rx(r"\b(?:hi|hey|hello)\b.{0,10}\b(?:mum|mom|dad|grandma|grandpa|nan)\b.{0,100}\b(?:new|temporary|different|friend's) (?:number|phone)",
             r"\b(?:lost|broke|broken|dropped|smashed)\b.{0,30}\bphone\b.{0,80}\bnew number\b")),
    Rule("remote_access", "It wants control of your device",
         "These apps let a stranger see and control your screen, including your banking.", 40,
         _rx(r"\b(?:anydesk|teamviewer|ultraviewer|quicksupport|rustdesk)\b",
             r"\b(?:computer|device|pc|phone)\b.{0,40}\b(?:is infected|has (?:a )?virus|has been (?:hacked|infected|compromised))"), True),
    Rule("credentials", "It asks for private details",
         "Real companies don't ask for passwords, PINs, one-time codes or full card details in a message.", 35,
         _rx(r"\b(?:send|share|give|tell|text|reply with|provide|forward|confirm|verify|update|enter|submit)\b[^.!?\n]{0,50}\b(?:password|passcode|pin|otp|cvv|one[- ]time (?:code|password)|verification code|security code|\d[- ]digit code|card (?:number|details)|bank(?:ing)? (?:details|information)|billing (?:details|information)|payment (?:details|information|method)|social security|ssn|login details|seed phrase|recovery phrase|kyc)\b",
             r"\bsent you a\b.{0,20}\bcode\b.{0,30}\bby (?:mistake|accident)"), True),
    Rule("crypto_payment", "It asks for crypto or a wire transfer",
         "These payments are almost impossible to reverse, which is why scammers prefer them.", 35,
         _rx(r"\b(?:send|pay|deposit|transfer|buy)\b.{0,50}\b(?:bitcoin|btc|usdt|ethereum|eth|crypto(?:currency)?)\b",
             r"\b(?:western union|moneygram)\b", r"\bwire (?:the )?(?:money|funds|\$|£|€)"), True),
    Rule("investment", "It promises easy profit",
         "Nobody can guarantee returns. Fake trading sites show profits you can never withdraw.", 35,
         _rx(r"\bguaranteed\b.{0,30}\b(?:returns?|profits?|income)\b",
             r"\b(?:double|triple)\b.{0,20}\b(?:money|investment|deposit|bitcoin|crypto)\b",
             r"\b(?:earn|make|profit)\b.{0,30}\b\d+\s?%.{0,20}\b(?:daily|a day|per day|weekly|a week|monthly)\b")),
    Rule("prize", "It says you won something",
         "You can't win a contest you never entered. The “prize” is bait for your details or a fee.", 30,
         _rx(r"\b(?:you(?:'ve| have)?|been) (?:won|been selected|selected as|been chosen)\b(?!.{0,20}\b(?:interview|role|position|jury)\b)",
             r"\bcongrat\w*\b.{0,60}\b(?:won|winner|selected|prize|reward)\b",
             r"\bclaim (?:your|the) (?:prize|reward|gift|refund|winnings|bonus|cash)\b", r"\blottery\b")),
    Rule("job", "It offers easy money for little work",
         "Unexpected job offers with high pay and no interview often lead to upfront fees or money laundering.", 30,
         _rx(r"\b(?:earn|make|paid|salary|pay)\b.{0,30}(?:[$£€₹]\s?\d[\d,]*|\d[\d,]* ?(?:usd|dollars|rupees)).{0,30}\b(?:per|a|every|each) (?:day|hour|week)|\b(?:earn|make)\b.{0,20}[$£€₹]\s?\d[\d,]*.{0,10}\bdaily\b",
             r"\b(?:part[- ]time|online|remote)\b.{0,30}\b(?:job|work)\b.{0,100}\b(?:no experience|whatsapp|telegram)\b",
             r"\blik(?:e|ing) (?:youtube )?videos\b.{0,60}\b(?:earn|paid|money)\b")),
    Rule("threat", "It threatens you",
         "Fear stops people from checking. Contact the company yourself using a number you already trust.", 25,
         _rx(r"\b(?:account|apple id|user id|card|access|profile|service|number|membership|sim|wallet|package|parcel|subscription)\b.{0,40}\b(?:suspend\w*|block\w*|lock\w*|restrict\w*|terminat\w*|deactivat\w*|disabled|limited|on hold|returned|be closed)\b",
             r"\b(?:electricity|power|gas|water|internet|phone line|connection|supply)\b.{0,40}\b(?:disconnected|cut off|shut off|switched off)\b",
             r"\b(?:arrest\w*|arrest warrant|legal action|lawsuit|warrant (?:has been|is|was|for)|prosecut\w*|digital arrest)\b",
             r"\b(?:recorded|video of) you\b.{0,120}\b(?:contacts|friends|family|send|publish|release)\b",
             r"\b(?:unusual|suspicious|unauthori[sz]ed) (?:activity|sign[- ]?in|login|transaction|payment|access)\b")),
    Rule("callback", "It wants you to call about a charge or problem",
         "Fake receipts and warnings push you to call a number the scammer controls. Look up the real number yourself.", 30,
         _rx(r"\b(?:renew\w*|charged?|debited|subscription|invoice|warranty|disconnected|refund)\b.{0,160}\b(?:call|phone|dial|contact)\b.{0,40}(?:\+?\(?\d[\d\s().-]{7,}\d)",
             r"\b(?:order|purchase|payment)\b.{0,80}\b(?:if (?:this was |it was )?not you|if you did(?:n't| not)|to (?:cancel|dispute))\b.{0,80}(?:\+?\(?\d[\d\s().-]{7,}\d)",
             r"\bpress \d\b.{0,40}\b(?:speak|talk|connect\w*|agent|officer|representative)\b",
             r"\bextended warranty\b")),
    Rule("stranded", "It's a sudden emergency that needs money",
         "Scammers pretend to be someone you know who is stuck or hurt. Call the person before you send anything.", 30,
         _rx(r"\b(?:stuck|stranded|robbed|mugged|hospital|lost my (?:wallet|purse|bag)|accident|jail|bail)\b.{0,160}\b(?:send|lend|transfer|wire|money|cash|zelle|venmo|gift ?cards?)\b")),
    Rule("unseen_deposit", "It wants a deposit before you can see it",
         "Fake sellers and landlords make excuses for why you can't visit, then vanish with the deposit.", 35,
         _rx(r"\b(?:deposit|pay|payment|transfer)\b.{0,100}\b(?:post|send|mail|courier|ship)\b.{0,20}\b(?:the )?keys?\b",
             r"\b(?:abroad|overseas|out of (?:the )?(?:country|town)|can't (?:show|meet))\b.{0,120}\b(?:deposit|pay|transfer|payment)\b")),
    Rule("stranger_invest", "A stranger is talking about making money",
         "A friendly “wrong number” chat that turns to trading is a common long scam. Don't invest on their advice.", 30,
         _rx(r"\b(?:trading|forex|crypto|investment)\b.{0,80}\b(?:uncle|aunt|mentor|teach you|show you|group|signals|platform)\b",
             r"\b(?:make|made|earn\w*)\b.{0,30}\b(?:income|money|profits?)\b.{0,30}\b(?:trading|investing|forex|crypto)\b")),
    Rule("fee", "It asks for a small fee first",
         "A tiny delivery or release fee is usually a way to steal your card details.", 25,
         _rx(r"\b(?:pay|settle|outstanding|unpaid)\b.{0,40}\b(?:fee|charge|toll|customs|duty|postage|shipping|fine|penalty)\b",
             r"\b(?:processing|release|redelivery|re-delivery|clearance|registration|customs|shipping) (?:fee|charge)\b")),
    Rule("secrecy", "It tells you to keep it secret",
         "Scammers want you alone. Talking to someone you trust is the best way to stop a scam.", 25,
         _rx(r"\b(?:do not|don't|dont) (?:tell|inform|mention)\b.{0,30}\b(?:anyone|anybody|family|bank|police|husband|wife|parents)\b",
             r"\bkeep (?:this|it) (?:a secret|secret|confidential|between us|private)\b")),
    Rule("money_request", "It asks you to send money",
         "Check with the person another way, such as calling a number you already have, before you pay.", 20,
         _rx(r"\b(?:can|could|need|please|urgently)\b.{0,40}\b(?:send|lend|transfer|pay)\b.{0,25}(?:[$£€₹]\s?\d[\d,.]*|\bmoney\b|\d+ ?(?:dollars|pounds|euros|rupees))",
             r"\bhelp me pay\b", r"\bpay (?:a|this) bill\b"), True),
    Rule("urgency", "It rushes you",
         "Deadlines are used to make you act before you think. Real problems can wait while you check.", 15,
         _rx(r"\b(?:urgent(?:ly)?|immediately|right away|act (?:now|fast)|asap|final (?:notice|warning|reminder)|last chance|expires? (?:today|soon|tonight)|hurry)\b",
             r"\b(?:within|in the next) (?:the next )?\d+ ?(?:hours?|hrs?|minutes?|mins?|h)\b",
             r"\b(?:today only|before midnight|or (?:it|your \w+) will be)\b")),
    Rule("generic_greeting", "It doesn't use your name",
         "A company you have an account with normally knows your name.", 5,
         _rx(r"\bdear (?:valued )?(?:customer|user|client|member|sir|madam|account holder|beneficiary|friend)\b")),
]


def sentence_around(text: str, start: int, end: int) -> str:
    left = max(text.rfind(c, 0, start) for c in ".!?\n") + 1
    rights = [i for i in (text.find(c, end) for c in ".!?\n") if i != -1]
    return text[left : min(rights) if rights else len(text)]


def find_evidence(rule: Rule, text: str) -> list[tuple[int, int]]:
    spans = []
    for m in rule.pattern.finditer(text):
        if rule.skip_warnings and WARNING_SENTENCE.search(sentence_around(text, *m.span())):
            continue
        spans.append(m.span())
    return spans
