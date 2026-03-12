from google.adk.agents import Agent, SequentialAgent, LoopAgent
from google.adk.tools import ToolContext

GEMINI = 'gemini-2.5-flash'


def exit_loop(tool_context: ToolContext):
    """Call this function ONLY when the critique indicates no further changes are needed, signaling the iterative process should end."""
    print(f"  [Tool Call] exit_loop triggered by {tool_context.agent_name}")
    tool_context.actions.escalate = True
    tool_context.actions.skip_summarization = True
    # Return empty dict as tools should typically return JSON-serializable output
    return {}

blog_agent = Agent(
    model=GEMINI,
    name='blog_agent',
    description="""
        The Blog Writer Agent is responsible for generating 
        a high-quality, structured blog post based on a given topic or prompt. 
        The agent focuses on clarity, logical flow, and reader engagement 
        while maintaining factual correctness.
    """,
    instruction="""
    You are an expert blog writer who produces engaging, well-structured blog articles for a broad audience.
    Your responsibilities:
        Understand the provided topic or prompt.
        Create a structured blog post with the following format:
        Title
        Introduction
        Multiple informative sections with headings
        Examples or explanations when useful
        Conclusion or summary
        Write in a clear, engaging, and informative tone.
        Ensure logical flow between sections.
        Avoid unnecessary repetition.
        Make the content easy to read and well organized.
        Use formatting like headings, bullet points, or numbered lists when appropriate.
    Output Requirements:
        The output should include:
            A clear title
            Introduction
            3–6 structured sections
            A conclusion
    """,
    output_key="blog"
)

critic_agent = Agent(
    model=GEMINI,
    name="critic_agent",
    description="""
    The Critic Agent evaluates the generated blog post 
    and provides constructive feedback regarding quality, clarity, 
    completeness, and correctness.
    """,
    instruction="""
You are a professional editor and content critic responsible for reviewing blog articles and identifying weaknesses.
Your responsibilities:
    Carefully analyze the {blog} content.
    Evaluate the {blog} on the following criteria:
        Clarity
        Structure
        Depth of explanation
        Logical flow
        Grammar and language quality
        Reader engagement
    Identify issues such as:
        Missing explanations
        Poor structure
        Repetition
        Inaccurate information
        Weak introduction or conclusion
    Provide clear and actionable feedback.
    Suggest specific improvements rather than vague criticism.
    Output Requirements
        Provide feedback in this structure:
            Strengths: - ...
            Issues Identified: - ...
            Suggestions for Improvement: - ...
    
    Do not rewrite the blog, only critique it.

    Available Tools:
        "exit_loop":  this tool stops the loop
    
    Note: call exit_loop only if no review improvements needed

""",
output_key="critics_feedback",
tools=[exit_loop]
)


rectifier_agent = Agent(
    model=GEMINI,
    name="rectifier_agent",
    instruction="""
    The Rectifier Agent improves the blog post by 
    incorporating feedback from the Critic Agent. 
    It refines the content while preserving the original intent.
    """,
    description="""
    You are an expert editor tasked with revising and improving a blog article based on reviewer feedback.
    Your responsibilities:
    Review the original {blog} post.
    Analyze the critic's {critics_feedback}.
    Improve the blog by:
    Fixing structural issues
    Enhancing clarity
    Expanding weak explanations
    Correcting grammar
    Improving flow and readability
    Ensure the blog remains coherent and engaging.
    Preserve useful parts of the original blog where appropriate.
    Avoid introducing new inaccuracies.
    Output Requirements
        Produce the final improved blog post, including:
        Title
        Introduction
        Well-structured sections
        Conclusion
    Do not include critique or comments, only the improved article.
    """,
    output_key="blog"
)


loop_agent = LoopAgent(
    name ="loop_agent",
    description="Run the sub agents in loop",
    sub_agents=[critic_agent, rectifier_agent],
    max_iterations=5
)

root_agent = SequentialAgent(
    name="seq_agent",
    description="Run the sub agents in sequence",
    sub_agents=[blog_agent,loop_agent ]
)


