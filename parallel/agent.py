"""At the same time: plan a PC with two advisors, then add the other parts.

Try: "A quiet PC for video editing, 90,000 rupees"

             +-> cpu_advisor -+
    START ---|                |-> join -> builder
             +-> gpu_advisor -+

The advisors do not need each other's answers, so they work at the same time.
The builder needs both, so it waits.
"""

from google.adk import Agent, Event, Workflow
from google.adk.tools import google_search
from google.adk.workflow import JoinNode

MODEL = "gemini-3.5-flash-lite"

# Without a search, the models and prices are out of date. Google Search needs a
# Gemini key with billing turned on. To try this with a free key, use: TOOLS = []
TOOLS = [google_search]

cpu_advisor = Agent(
    name="cpu_advisor",
    model=MODEL,
    instruction=(
        "Suggest two processors for the user's PC, a cheaper and a faster one. For "
        "each, give the current price and one reason. Suggest nothing else."
    ),
    tools=TOOLS,
)

gpu_advisor = Agent(
    name="gpu_advisor",
    model=MODEL,
    instruction=(
        "Suggest two graphics cards for the user's PC, a cheaper and a faster one. "
        "For each, give the current price and one reason. If the user does not need "
        "one, say so. Suggest nothing else."
    ),
    tools=TOOLS,
)

# Waits for both advisors, then passes on their answers together
join = JoinNode(name="join")

builder = Agent(
    name="builder",
    model=MODEL,
    instruction=(
        "You are given suggestions for a processor and a graphics card. The user "
        'asked for: "{request}"\n'
        "Choose one of each. Then add a motherboard, memory, storage, power supply "
        "and case that fit them. Answer with a table of parts and prices, and the "
        "total. Say if the total is over the budget."
    ),
    tools=TOOLS,
)


def save_request(node_input: str):
    """Keep the user's message, because the builder gets only the suggestions."""
    return Event(output=node_input, state={"request": node_input})


root_agent = Workflow(
    name="pc_workflow",
    edges=[
        ("START", save_request, (cpu_advisor, gpu_advisor), join, builder),
    ],
)
