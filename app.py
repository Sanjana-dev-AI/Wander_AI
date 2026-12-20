from dotenv import load_dotenv

# Load API keys from .env
load_dotenv()

from agno.agent import Agent
from agno.models.groq import Groq
from agno.tools.duckduckgo import DuckDuckGoTools


def build_agent():
    return Agent(
        model=Groq(id="qwen/qwen3.8-27b"),
        markdown=True,
        instructions="You are a helpful and expert travel agent.",
        add_datetime_to_context=True,
        tools=[DuckDuckGoTools()],
    )


# Create agent
groq_agent = build_agent()

# Ask the agent a question
groq_agent.print_response(
    "Hello! I'm your travel agent. How can you assist me with my travel plans today?"
)