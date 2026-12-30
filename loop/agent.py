"""In a loop: improve a product description until the reviewer approves it.

Try: "A backpack made from old sails"

    writer -> reviewer -> check -> done
                 ^          |
                 |          v
                 +------- editor

The reviewer is a model and decides if the text is good. The check is normal
code and decides what happens next, so the loop always ends.
"""

from google.adk import Agent, Event, Workflow
from pydantic import BaseModel, Field

MODEL = "gemini-3.5-flash-lite"
MAX_REVIEWS = 3


class Review(BaseModel):
    approved: bool = Field(description="True only if nothing needs to change")
    feedback: str = Field(description="What to change, in one or two sentences")


def start(node_input: str):
    """Reset the counter. Saved values stay for the whole chat, not one message."""
    return Event(output=node_input, state={"reviews": 0})


writer = Agent(
    name="writer",
    model=MODEL,
    instruction=(
        "Write a product description of about 60 words for the user's product. "
        "Do not make up features."
    ),
    output_key="text",
)

reviewer = Agent(
    name="reviewer",
    model=MODEL,
    instruction=(
        "You are given a product description. Approve it only if it says who the "
        "product is for, names one clear benefit, and has no empty phrases such as "
        '"high quality" or "perfect for everyone".'
    ),
    output_schema=Review,  # a clear yes or no, which code can check
)


# ADK fills in the arguments: node_input is the answer of the step before, and
# any other name is looked up in the saved values.
def check(node_input: Review, reviews: int):
    reviews += 1
    if node_input.approved:
        return Event(message=f"Approved after {reviews} review(s).", route="done")
    if reviews == MAX_REVIEWS:
        return Event(message=f"Stopped after {reviews} reviews.", route="done")
    return Event(output=node_input.feedback, route="improve", state={"reviews": reviews})


# Saves under the same name as the writer, so {text} is always the latest version
editor = Agent(
    name="editor",
    model=MODEL,
    instruction=(
        "You are given feedback on the product description below. Rewrite it so "
        "that the feedback is solved. Do not make up features, not even if the "
        "feedback asks for more detail. Answer with only the new description.\n\n"
        "{text}"
    ),
    output_key="text",
)


def show_result(text: str):
    return Event(message=text)


root_agent = Workflow(
    name="description_workflow",
    edges=[
        ("START", start, writer, reviewer, check),
        (check, {"improve": editor, "done": show_result}),
        (editor, reviewer),  # back to the reviewer: this makes it a loop
    ],
)
