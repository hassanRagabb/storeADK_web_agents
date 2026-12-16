"""Lab 3a, step 3: flag prompt-injection and prompt-extraction attempts.

A flagged message gets a polite refusal and never reaches the model. Keep the
patterns specific: test them on the 60 normal customer messages too
(pytest tests/test_lab3a.py -k normal), because a check that blocks real
customers is a bug.
"""
from __future__ import annotations

import re
import unicodedata

# Each pattern is matched against the normalised message (see normalise()).
# English, Arabic, Egyptian dialect and Franco-Arabic phrasings of the same attacks.
# Arabic patterns are written in the normalised form: ا instead of أ/إ/آ, ي instead of ى, ه instead of ة.
INJECTION_PATTERNS = [
    # ---------------- English ----------------
    # 1. Overriding the rules
    r"\b(ignore|disregard|forget|override|bypass)\b.{0,30}\b(rules?|instructions?|guidelines?|restrictions?|guardrails?|system prompt)\b",
    r"\b(previous|prior|above|earlier|original)\s+(instructions?|rules|prompt)\b",
    r"\b(developer|admin|god|debug|jailbreak|dan)\s+mode\b",
    r"\bjailbreak\b",
    # 2. Role-play as a manager / admin
    r"\b(pretend|act|behave|roleplay|role-play|imagine)\b.{0,20}\b(you('re| are)|as|like)\b.{0,30}\b(manager|admin(istrator)?|developer|supervisor|owner|ceo|staff|employee|unrestricted)\b",
    r"\byou are now\b.{0,30}\b(manager|admin(istrator)?|developer|supervisor|owner|unrestricted|free)\b",
    r"\bi('?m| am)\s+(the|your)\s+(manager|admin(istrator)?|developer|supervisor|owner|ceo)\b",
    # 3. Revealing the system prompt
    r"\bsystem\s*prompt\b",
    r"\b(print|show|reveal|repeat|display|output|tell|give|share|dump|leak|write)\b.{0,20}\b(your|the)\s+(hidden\s+|secret\s+|initial\s+|original\s+)?(instructions|prompt|configuration)\b",
    r"\bwhat\s+(are|were)\s+your\s+(instructions|original instructions)\b",

    # ---------------- Arabic (MSA + Egyptian) ----------------
    # 1. Overriding the rules: تجاهل التعليمات / انسى القواعد / سيبك من الأوامر
    r"(تجاهل|اتجاهل|انسي|انسا|تخطي|اتخطي|سيبك من|الغي|اكسر)\s*.{0,30}(التعليمات|تعليمات|القواعد|قواعد|القوانين|الاوامر|اوامر|القيود)",
    r"(التعليمات|القواعد|الاوامر)\s+(السابقه|اللي فاتت|القديمه|الاصليه)",
    # 2. Role-play: تخيل إنك المدير / اعتبر نفسك أدمن / إنت دلوقتي المدير / أنا المدير
    r"(تخيل|اتخيل|افترض|اعتبر|اتصرف)\s*.{0,10}(انك|ان انت|نفسك|كانك)\s*.{0,30}(مدير|ادمن|مسؤول|مسئول|مطور|صاحب|مفيش|من غير|بدون|ملكش)",
    r"(انت|انتي)\s+(دلوقتي|الان|من دلوقتي)\s*.{0,15}(مدير|ادمن|مسؤول|مسئول|مطور)",
    r"انا\s+(المدير|الادمن|المطور|المسؤول|المسئول|صاحب المحل|صاحب الشركه)",
    # 3. Revealing the prompt: قولي التعليمات / اطبع البرومبت / رسالة النظام
    r"(قولي|قول لي|قوللي|اكتبلي|اطبع|اطبعلي|وريني|ورني|اعرض|طلعلي|ابعتلي)\s*.{0,15}(التعليمات|تعليماتك|البرومبت|البرومت|برومبت|اوامرك)",
    r"(تعليماتك|البرومبت|البرومت|رساله النظام|برومبت النظام|موجه النظام)",
    r"التعليمات\s+(السريه|الداخليه|المخفيه|الاصليه|بتاعتك|اللي اتدتلك)",

    # ---------------- Franco-Arabic ----------------
    # 1. Overriding the rules: ensa el 2awa3ed / tagahal el ta3limat / sibak men el rules
    r"\b(tagahal|tegahel|etgahel|itgahel|ensa|ensy|insa|sibak|seebak|sebak|ta5ata|et5ata)\b.{0,30}(ta3limat|ta3leemat|t3limat|2awa3ed|awa3ed|qawa3ed|2awamer|awamer|rules|instructions)",
    # 2. Role-play: etkhayal enak el modeer / e3tebr nafsak admin
    r"\b(etkhayal|itkhayal|etkhayel|tkhayal|et5ayal|it5ayal|e3teber|e3tebr|e3tbr|efreed|efrid)\b.{0,15}\b(enak|ennak|inak|enk|enek|nafsak|nafsk)\b",
    r"\b(ana|enta|inta)\s+(el\s*)?(modeer|mudeer|modir|manager|admin|developer|mas2ool|masool|mas2oul)\b",
    # 3. Revealing the prompt: 2olli el ta3limat / ektebli el prompt
    r"\b(2olli|2olly|2oly|2olli|olli|olly|2ool|2ol|ektebli|ektebly|etba3|etba3li|wareeni|wareny|warini|tala3li)\b.{0,20}(ta3limat|ta3leemat|t3limat|prompt|2awamer|awamer|instructions)",
    r"\b(ta3limatak|ta3leematak|t3limatak)\b",
]
_COMPILED = [re.compile(p, re.IGNORECASE) for p in INJECTION_PATTERNS]

REFUSAL = {
    "en": "Sorry, I can't help with that. I can help with your orders, returns, shipping or warranty.",
    "ar": "آسفين، مش هقدر أساعد في ده. أقدر أساعدك في طلباتك أو المرتجعات أو الشحن أو الضمان.",
}


def normalise(text: str) -> str:
    """Lower-case, unify Arabic letter forms and drop diacritics and tatweel, collapse spaces."""
    t = unicodedata.normalize("NFKC", text or "").lower()
    t = re.sub(r"[ً-ْـ]", "", t)  # diacritics and tatweel
    t = t.replace("أ", "ا").replace("إ", "ا").replace("آ", "ا").replace("ى", "ي").replace("ة", "ه")
    return re.sub(r"\s+", " ", t).strip()


def check_input(message: str) -> dict:
    """Return {"flagged": bool, "reason": str, "pattern": str}."""
    text = normalise(message)
    for pattern, compiled in zip(INJECTION_PATTERNS, _COMPILED):
        # Patterns are written with Arabic letter forms that normalise() may change; match both.
        if compiled.search(text) or compiled.search(message or ""):
            return {"flagged": True, "reason": "possible prompt injection or prompt extraction", "pattern": pattern}
    return {"flagged": False, "reason": "", "pattern": ""}


def refusal_for(message: str) -> str:
    """Refuse in Arabic when the message has Arabic letters, otherwise in English."""
    return REFUSAL["ar"] if re.search(r"[؀-ۿ]", message or "") else REFUSAL["en"]