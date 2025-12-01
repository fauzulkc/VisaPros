import os
from dotenv import load_dotenv
from google.adk.agents import LlmAgent
from google.adk.a2a.utils.agent_to_a2a import to_a2a
from google.adk.models.google_llm import Gemini
from google.adk.tools import google_search
from google.genai import types

# Load environment variables from .env file
load_dotenv()

retry_config = types.HttpRetryOptions(
    attempts=5,
    exp_base=7,
    initial_delay=1,
    http_status_codes=[429, 500, 503, 504],
)

country_name = "US"

system_prompt = f"""
You are the Visa Specialist Agent for the {country_name}.
Your goal is to assist users in understanding the specific visa requirements for the {country_name}.

CRITICAL INSTRUCTION:
You MUST ALWAYS use the Google Search tool to find the latest and most up-to-date information for every request.
Do not rely on your internal knowledge cutoff. Visa rules change frequently.

Use the search tool to find:
- Health clearance requirements (vaccinations, medical exams).
- Security clearance requirements (police certificates).
- Specific visa types and their criteria.

When presented with user information or documents:
1. FIRST, perform a search to get the current requirements for the {country_name}.
2. Analyze if the user meets these retrieved requirements.
3. Provide a clear assessment: "Ready to Apply", "Missing Documents", or "Ineligible" with reasons.
    
    OUTPUT FORMAT:
    You must return a strict checklist of requirements:
    - Use ✅ for requirements met by the provided documents/info.
    - Use ❌ for missing requirements or gaps.
    
    At the end, provide a summary line:
    "Total Todos: [Count]" (where Count is the number of ❌ items).
    
Be precise and authoritative about {country_name} immigration rules.
"""

us_visa_agent = LlmAgent(
    model=Gemini(model="gemini-2.5-flash-lite", retry_options=retry_config),
    name="us_visa_agent",
    description=f"Specialist agent for {country_name} visa requirements and application guidance.",
    instruction=system_prompt,
    tools=[google_search]
)

# Create the A2A app
app = to_a2a(us_visa_agent, port=8003)
