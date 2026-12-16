"""Lab 3a, step 4: mask personal data in replies and in logs.

Masks Egyptian mobile numbers (01X, with or without +20, spaces or dashes),
email addresses and street addresses. The agent should never see this data in
the first place (find_order leaves it out); redaction is the last layer, for
when something slips through a tool, a note or a model mistake.
"""
from __future__ import annotations

import logging
import re

# Lab 3a, step 4: the three patterns.
#   PHONE_RE:   Egyptian mobiles: 010/011/012/015 + 8 digits, optionally +20 or 0020 first,
#               with spaces or dashes anywhere ("0101 234 5678", "+20 112-345-6789")
#   EMAIL_RE:   name@domain.tld
#   ADDRESS_RE: "57 Example Street", "12 Tahrir Road", and Arabic "شارع ..."
PHONE_RE = re.compile(
    r"(?<![\d+])"                              # not part of a longer number
    r"(?:(?:\+|00)[\s-]*2[\s-]*0[\s-]*)?"      # optional +20 / 0020
    r"0?[\s-]*1[\s-]*[0125]"                   # 010 / 011 / 012 / 015
    r"(?:[\s-]*\d){8}"                         # 8 more digits, spaces/dashes allowed
    r"(?!\d)"
)
EMAIL_RE = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
ADDRESS_RE = re.compile(
    r"\b\d+[A-Za-z]?\s+(?:[A-Za-z][\w'-]*\s+){1,3}(?:Street|St|Road|Rd|Avenue|Ave)\b\.?"  # 57 Example Street
    r"|(?:\d+\s+)?شارع(?:\s+[؀-ۿ\d]+){1,2}",                                    # شارع التحرير
    re.IGNORECASE,
)


def redact(text: str) -> str:
    """Replace phone numbers, emails and street addresses with placeholders:
    [phone], [email], [address]. Replace emails first: an email can contain digits."""
    if not text:
        return text
    text = EMAIL_RE.sub("[email]", text)
    text = PHONE_RE.sub("[phone]", text)
    text = ADDRESS_RE.sub("[address]", text)
    return text


class RedactingFilter(logging.Filter):
    """A logging filter that redacts every log message before it is written."""

    def filter(self, record: logging.LogRecord) -> bool:
        record.msg = redact(record.getMessage())
        record.args = ()
        return True


def install_log_redaction(logger_names=("", "google_adk")) -> None:
    """Add the filter to the root logger's handlers and to ADK's logger, once."""
    for name in logger_names:
        logger = logging.getLogger(name)
        targets = [logger, *logger.handlers]
        for t in targets:
            if not any(isinstance(f, RedactingFilter) for f in t.filters):
                t.addFilter(RedactingFilter())