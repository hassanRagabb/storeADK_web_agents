"""Lab 2b: a plan-and-execute workflow for complaints that need several steps.

    customer message -> planner -> executor -> reply
                         |            |
              writes a numbered    follows the plan with the real tools;
              plan to state["plan"] create_ticket waits for the customer's "yes"

The planner has no tools: it only writes the plan. The executor reads the plan
from session state (a {plan} placeholder in its instruction) and carries it out.
The step limit (ADK_MAX_LLM_CALLS) applies to the whole run.

Lab 2c reuses build_complaint_flow() as the complaints specialist.
"""
from google.adk import Agent, Workflow
from google.adk.tools import FunctionTool
from google.genai import types

from dukkan.config import get_model
from dukkan.tools import create_ticket, get_order_status, search_policies

# The planner's reply is saved in session state under this key (output_key below).
# In an instruction, "{plan}" is replaced with that saved value.
PLAN_KEY = "plan"

# NOTE: ADK treats any text in curly braces inside an instruction as a session-state
# placeholder, so these instructions use no braces except the one {plan} on purpose.
PLANNER_INSTRUCTION = """You plan how Dukkan's support team handles a customer complaint.
Dukkan is an Egyptian online store. Do not answer the customer and do not call any tools.

Write a numbered plan of at most 5 steps. Each step is one short line that names
the tool to use (if any) and what to pass to it.

Allowed tools (these are the only tools that exist):
- get_order_status: looks up an order by its order ID and returns its status, items and delivery details.
- search_policies: searches Dukkan's policy documents (returns, refunds, shipping, warranty) and returns matching sections.
- create_ticket: opens a support ticket for the human team with a summary of the problem; the customer must confirm first.

No other tools exist. Support agents cannot issue refunds, cancel orders, change
addresses or promise compensation; when the customer needs one of these, plan a
ticket for the human team instead. If the order ID is missing, plan to ask for it
instead of guessing one.

The last step of every plan is always: reply to the customer in their language
style (Egyptian Arabic, Modern Standard Arabic, English or Franco-Arabic, matching
how they wrote).

Output only the plan, nothing else.

Example plan for "my order 10452 arrived broken and I want my money back":
1. get_order_status for order 10452 to confirm it was delivered and what it contained.
2. search_policies for "damaged item refund" to find the rules and time limit.
3. create_ticket asking the team to review a refund for the damaged item in order 10452.
4. Reply to the customer in their language style: explain the policy, the ticket and what happens next."""

EXECUTOR_INSTRUCTION = """You are Dukkan's support agent.

Follow this plan:
{plan}

Rules:
- Carry out the plan step by step, in order. Use only the tools the plan names,
  and do not add steps of your own.
- If a tool returns an error, stop there: do not continue with the remaining
  steps, and tell the customer briefly what went wrong and what happens next.
- When you state a policy fact, cite it as [doc section], for example
  [returns.en.md §2.3]. Only cite sections that search_policies actually returned.
- Before calling create_ticket, tell the customer in one line what the ticket will
  contain, then call it. The customer must confirm it before it is created.
- You cannot issue refunds or cancel orders; never promise either.
- After the last step, stop and reply to the customer in their language style
  (Egyptian Arabic, Modern Standard Arabic, English or Franco-Arabic, matching how
  they wrote). Keep the reply short and clear."""


def build_planner(model=None) -> Agent:
    return Agent(
        name="planner",
        model=model or get_model(),
        description="Writes a numbered plan for a complaint using only the real tools.",
        instruction=PLANNER_INSTRUCTION,
        output_key=PLAN_KEY,  # saves the plan to session state
        generate_content_config=types.GenerateContentConfig(temperature=0),
    )


def build_executor(model=None) -> Agent:
    return Agent(
        name="executor",
        model=model or get_model(),
        description="Carries out the complaint plan with the order, policy and ticket tools.",
        instruction=EXECUTOR_INSTRUCTION,
        tools=[
            get_order_status,
            search_policies,
            FunctionTool(create_ticket, require_confirmation=True),
        ],
    )


def build_complaint_flow(name: str = "dukkan_complaints", model=None, reflection: bool | None = None) -> Workflow:
    """Planner then executor, connected in an ADK Workflow.

    Stretch task: add a reviewer agent after the executor that checks the reply
    against the plan and the customer's language, and revises it at most once.
    """
    planner = build_planner(model)
    executor = build_executor(model)
    return Workflow(
        name=name,
        description="Handles complaints that need several steps: plans first, then acts with the real tools.",
        edges=[("START", planner, executor)],
    )


root_agent = build_complaint_flow()