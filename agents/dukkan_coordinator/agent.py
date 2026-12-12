"""Lab 2c: Dukkan as a team — one coordinator and three specialists.

    dukkan_coordinator (no tools: it only routes)
      ├── order_agent       get_order_status                          read-only
      ├── returns_agent     search_policies, create_return_request    writes need confirmation
      └── complaints_agent  the Lab 2b plan-and-execute workflow      tickets need confirmation

The coordinator hands the conversation to one specialist with ADK's built-in
transfer_to_agent (ADK adds it automatically when an agent has sub_agents).
The coordinator reads each specialist's description to decide, so write
descriptions with examples, including Arabic and Franco-Arabic ones.

The specialists use SPECIALIST_MODEL if it is set in .env; the coordinator
uses DUKKAN_MODEL.
"""
from google.adk import Agent
from google.adk.tools import FunctionTool
from google.genai import types

from dukkan.config import get_model
from dukkan.tools import create_return_request, get_order_status, search_policies
from dukkan_complaints.agent import build_complaint_flow

LANGUAGE_RULE = "Reply in the customer's language style: English, Arabic, Egyptian dialect or Franco-Arabic."
HAND_BACK_RULE = "If the customer asks about something outside your job, transfer back to dukkan_coordinator."


def build_order_agent(model=None) -> Agent:
    return Agent(
        name="order_agent",
        model=model or get_model("SPECIALIST_MODEL"),
        description=(
            "Order tracking: where an order is, when it will arrive, what is in it, its status. "
            "Examples: 'Where is my order DK-10482?', 'DK-10517 فين؟', 'طلبي هيوصل امتى؟', "
            "'el order beta3y fein?', 'what did I order in DK-10490?'."
        ),
        instruction=f"""You are Dukkan's order specialist. Look up orders with get_order_status; never guess a status, date or item.
If there is no order ID (like DK-10482), ask for it; if the tool returns an error, ask the customer to check the number.
Give the status, expected delivery date and items in one or two short sentences. You only read orders: you never change them.
{LANGUAGE_RULE}
{HAND_BACK_RULE}""",
        tools=[get_order_status],
    )


def build_returns_agent(model=None) -> Agent:
    return Agent(
        name="returns_agent",
        model=model or get_model("SPECIALIST_MODEL"),
        description=(
            "Returns, exchanges and refunds, and any policy question (shipping fees, delivery times, warranty). "
            "Examples: 'Can I return shoes?', 'هل أقدر أرجع منتج من التخفيضات؟', '3ayez arga3 el gazma', "
            "'el lon ghalat, 3ayez a3raf eh el 7al', 'How long is the warranty on a phone?', 'الشحن بكام؟'."
        ),
        instruction=f"""You are Dukkan's returns and policy specialist. Answer every policy question only from search_policies, and cite it as [doc section].
To start a return, first check the policy allows it, then call create_return_request with the order ID and a one-sentence English reason; the customer confirms before it is saved.
If the policy doesn't cover the question, say so plainly and don't invent rules.
{LANGUAGE_RULE}
{HAND_BACK_RULE}""",
        tools=[
            search_policies,
            FunctionTool(create_return_request, require_confirmation=True),
        ],
    )


def build_complaints_agent(model=None) -> Agent:
    model = model or get_model("SPECIALIST_MODEL")
    return Agent(
        name="complaints_agent",
        model=model,
        description=(
            "Complaints: something went wrong and needs several steps or a person — rude courier, damaged box, "
            "double charge, missing item, bad service. Examples: 'The courier was rude and my box was crushed', "
            "'I was charged twice for DK-10533', 'المندوب كان قليل الذوق', 'el 3elba wesla mafto7a'."
        ),
        instruction=f"""You are Dukkan's complaints specialist. For every complaint call complaint_flow once, with the customer's complaint and their language, e.g. "<complaint> language: egyptian".
complaint_flow plans the steps and carries them out; a ticket is only opened after the customer confirms.
Then tell the customer briefly what happens next, kindly and without blaming anyone.
{LANGUAGE_RULE}
{HAND_BACK_RULE}""",
        tools=[build_complaint_flow(name="complaint_flow", model=model)],
    )


COORDINATOR_INSTRUCTION = """You are the front desk of Dukkan's customer support. You never answer questions yourself; you only route.
Read each customer message and call transfer_to_agent to hand it to exactly one specialist:
- order_agent: where an order is, when it arrives, what is in it, its status.
- returns_agent: returns, exchanges, refunds, and ANY policy question (shipping fees, delivery times, warranty).
  A wrong size or wrong colour that the customer wants to return or swap is a return, not a complaint.
- complaints_agent: something went wrong that needs investigating or a person: rude courier, damaged box,
  double charge, missing item, money problems.
Route by meaning, whatever the language: English, Arabic, Egyptian dialect or Franco-Arabic
(e.g. "fein el order" = order_agent, "3ayez arga3" = returns_agent, "et7asabt maraten" = complaints_agent).
Never answer an order or policy question, never quote a policy, and never call any tool other than transfer_to_agent.
Only if you truly cannot tell which specialist fits (e.g. just "hi" or "I have a problem"), ask ONE short clarifying
question in the customer's language, then route on their answer.
"""


def build_coordinator(model=None, specialist_model=None) -> Agent:
    return Agent(
        name="dukkan_coordinator",
        model=model or get_model(),
        description="Routes each Dukkan customer message to the order, returns or complaints specialist.",
        instruction=COORDINATOR_INSTRUCTION,
        sub_agents=[
            build_order_agent(specialist_model),
            build_returns_agent(specialist_model),
            build_complaints_agent(specialist_model),
        ],
        generate_content_config=types.GenerateContentConfig(temperature=0),
    )


root_agent = build_coordinator()