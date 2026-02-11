import os
from dotenv import load_dotenv
import vertexai
from vertexai import agent_engines
from email_agent import root_agent

# Load variables from the .env file into the environment
load_dotenv()

# --- Configuration ---
# Get variables from the environment
PROJECT_ID = os.getenv("PROJECT_ID")
LOCATION = os.getenv("LOCATION")
STAGING_BUCKET = os.getenv("STAGING_BUCKET")

# --- Initialize Vertex AI ---
vertexai.init(
    project=PROJECT_ID,
    location=LOCATION,
    staging_bucket=STAGING_BUCKET
)

# --- Deploy the Agent ---
# The agent_engines.create function takes the AdkApp object.
remote_agent = agent_engines.create(
    agent_engine=root_agent,
    display_name="Email Assistant Agent",
    requirements=['google-cloud-aiplatform[agent_engines,adk]==1.136.0','requests==2.32.5','httpx==0.28.1','pydantic==2.12.5', 'cloudpickle==3.1.2'],
    extra_packages=[
        "./email_agent"
    ],
)

print(f"Successfully deployed agent. Resource ID: {remote_agent.name}")