from vertexai.preview.reasoning_engines import AdkApp
from google.adk.agents import LlmAgent
from .tools import email_tools

llm_agent = LlmAgent(
    model="gemini-2.0-flash",
    name="email_assistant",
    description="An agent that can read and interact with a user's Gmail account.",
    instruction="You are a helpful email assistant. Your goal is to help users manage their inbox. Use the provided tools to answer user questions about their emails.",
    tools=[email_tools.get_latest_emails]
)

root_agent = AdkApp(
    agent=llm_agent,
    enable_tracing=True
)