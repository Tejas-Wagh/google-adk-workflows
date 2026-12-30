"""One after the other: write a blog post, review it, then improve it.

Try: "Why houseplants die"

    writer -> reviewer -> editor

One agent could do all of this with a long prompt. With three short ones, every
step always happens, and you can see what each of them did.
"""

from google.adk import Agent, Workflow

MODEL = "gemini-3.5-flash-lite"

writer = Agent(
    name="writer",
    model=MODEL,
    instruction=(
        "Write a blog post of about 200 words on the user's topic. Give it a "
        "title, a short introduction, two sections with headings and a conclusion."
    ),
    output_key="post",  # also saves the answer, so that later steps can use it
)

# Each agent gets the answer of the one before it as its message. The reviewer
# gets the post, so there is no need to repeat it here.
reviewer = Agent(
    name="reviewer",
    model=MODEL,
    instruction=(
        "You are given a blog post. List the three changes that would improve it "
        "most. Be specific. Do not rewrite the post."
    ),
)

# The editor gets the review. The post is from two steps back, so it comes from
# the saved answers: ADK puts it in place of {post}.
editor = Agent(
    name="editor",
    model=MODEL,
    instruction=(
        "You are given a review of the blog post below. Make the changes that it "
        "asks for, and keep everything else. Answer with only the new post.\n\n"
        "{post}"
    ),
)

root_agent = Workflow(
    name="blog_workflow",
    edges=[("START", writer, reviewer, editor)],
)
