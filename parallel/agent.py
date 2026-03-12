from google.adk.agents import Agent, ParallelAgent, SequentialAgent
from google.adk.tools import google_search


GEMINI = 'gemini-2.5-flash'

cpu_advisor_agent = Agent(
    model= GEMINI,
    name='cpu_advisor_agent',
    description='The CPU Advisor Agent recommends the best processor ' \
    'based on the user’s needs such as gaming, creative work, ' \
    'programming, or productivity. It evaluates CPU performance, ' \
    'core/thread count, efficiency, and latest pricing in India using web search.',
    instruction="" \
    """Analyze the user's primary workload (gaming, creativity, work, mixed).
    Use web search to find latest CPU models and prices in India.
    Consider:
    core/thread count
    single-core vs multi-core performance
    platform longevity
    price-to-performance.
    Recommend 2–3 CPU options (performance, balanced, budget).
    Briefly explain why each CPU fits the user's needs.""",
    output_key="cpu",
    tools=[google_search]
)


gpu_advisor_agent = Agent(
    model=GEMINI,
    name="gpu_advisor_agent",
    description="""
    The GPU Advisor Agent suggests the most suitable graphics card for gaming, 
    creative workloads, or GPU-accelerated tasks. It considers performance targets 
    and current GPU prices in India.
    """,
    instruction="""
    Identify the user's graphics requirements:
    gaming resolution (1080p / 1440p / 4K)
    video editing / 3D / AI
    streaming.
    Use web search to get latest GPU prices and performance tiers.
    Consider:
    VRAM
    ray tracing capability
    compute performance
    power requirements.
    Recommend 2–3 GPUs with short explanations.
    """,
    output_key="gpu",
    tools=[google_search]
)

parallel_agent = ParallelAgent(
    name="parallel_agent",
    description="Runs cpu and gpu agents in parallel",
    sub_agents=[cpu_advisor_agent, gpu_advisor_agent],
)


pheripheral_agent = Agent(
    model=GEMINI,
    name="pheripheral_agent",
    description="""
    The Peripheral Advisor Agent recommends supporting hardware and peripherals 
    that improve the user’s workflow and complement the recommended CPU and GPU.
    """,
    instruction="""
    Understand the user's usage scenario (gaming, creative work, office work).
    Suggest suitable peripherals such as:
    monitor
    RAM
    storage
    keyboard and mouse
    cooling solutions.
    based on the {cpu} and {gpu} recommendation.
    Use web search to estimate typical prices in India.
    Ensure peripherals match the system performance level.
    """,
    tools=[google_search]
)

root_agent = SequentialAgent(
    name="sequential_agent",
    sub_agents=[parallel_agent, pheripheral_agent],
    description="Run these agents in sequence"
)






