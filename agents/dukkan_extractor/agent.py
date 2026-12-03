"""Lab 1b: turn messy customer messages into clean, validated JSON.

The agent reads one message in any of four language styles and fills the
MessageIntent schema. run_extraction.py scores it on 12 labelled test messages.

Your tasks (see the Lab 1b guide):
1. Write INSTRUCTION: what the agent does, one line per label, "return only JSON".
2. Add three few-shot examples: one Franco-Arabic, one Egyptian dialect, one with
   no order ID. Do NOT copy messages from data/lab1b_test.jsonl.
3. Run: python run_extraction.py   Improve, and record each change in docs/lab1b_notes.md.
"""
from typing import Literal

from google.adk import Agent
from google.genai import types
from pydantic import BaseModel, Field

from dukkan.config import get_model

Intent = Literal["order_status", "return_request", "delivery_delay", "complaint", "other"]
Lang = Literal["english", "arabic", "egyptian", "franco", "mixed"]


class MessageIntent(BaseModel):
    intent: Intent = Field(description="What the customer wants.")
    language: Lang = Field(description="The language style the customer wrote in.")
    order_id: str | None = Field(description="Order ID in the form DK-12345, or null if none is given.")
    urgency: Literal["low", "normal", "high"] = Field(description="How urgent the request is.")


# TODO: write the instruction. Define every label in one line.
INSTRUCTION = """You classify customer messages for Dukkan, an Egyptian online store.
Return only a JSON object that matches the schema. Do not add any other text.

intent - what the customer wants:
- order_status: asks where an order is or when it will arrive, without saying it is late.
- return_request: wants to return or exchange an item, or get a refund.
- delivery_delay: says the order is late or has not arrived after the expected time.
- complaint: is unhappy about a product or the service (damaged, wrong item, bad support), not about lateness.
- other: anything else, such as greetings, product questions or unclear messages.

language - the style the customer wrote in:
- english: English only.
- arabic: Modern Standard Arabic (formal Arabic) in Arabic letters.
- egyptian: Egyptian Arabic in Arabic letters.
- franco: Egyptian Arabic in Latin letters and numbers (for example 3ayez, 7aga).
- mixed: clearly mixes two styles in one message, such as English sentences with Arabic ones.

order_id: the order ID exactly as written, in the form DK-12345. Use null if there is no order ID. Never invent one.

urgency - how urgent the request is:
- low: a general question with no problem yet.
- normal: a normal request, such as a return or a status check.
- high: the customer is angry, the order is very late, or they say it is urgent.

Examples:

Message: Hi, my order DK-10482 still hasn't arrived. It's been six days.
{"intent": "delivery_delay", "language": "english", "order_id": "DK-10482", "urgency": "high"}

Message: أريد إرجاع الحذاء الذي اشتريته الأسبوع الماضي، المقاس غير مناسب.
{"intent": "return_request", "language": "arabic", "order_id": null, "urgency": "normal"}

Message: 3ayez a3raf el order rakam DK-10517 hywsal emta?
{"intent": "order_status", "language": "franco", "order_id": "DK-10517", "urgency": "normal"}
"""

root_agent = Agent(
    name="dukkan_extractor",
    model=get_model(),
    description="Extracts intent, language, order ID and urgency from a customer message.",
    instruction=INSTRUCTION,
    output_schema=MessageIntent,
    # TODO: try different temperatures. Extraction works best near 0.
    generate_content_config=types.GenerateContentConfig(temperature=0.7),
)
