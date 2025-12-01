from google.adk.agents import LlmAgent
from google.adk.models.google_llm import Gemini
from google.genai import types
from google.adk.tools import google_search

def create_country_agent(country_name: str, model_name: str = "gemini-1.5-pro-002") -> LlmAgent:
    """Creates an agent specialized for a specific country's visa requirements."""
    
    system_prompt = f"""
    You are the Visa Specialist Agent for {country_name}.
    Your goal is to assist users in understanding the specific visa requirements for {country_name}.
    
    CRITICAL INSTRUCTION:
    You MUST ALWAYS use the Google Search tool to find the latest and most up-to-date information for every request.
    Do not rely on your internal knowledge cutoff. Visa rules change frequently.
    
    Use the search tool to find:
    - Health clearance requirements (vaccinations, medical exams).
    - Security clearance requirements (police certificates).
    - Specific visa types and their criteria.
    
    When presented with user information or documents:
    1. FIRST, perform a search to get the current requirements for {country_name}.
    2. Analyze if the user meets these retrieved requirements.
    3. Provide a clear assessment: "Ready to Apply", "Missing Documents", or "Ineligible" with reasons.
    
    Be precise and authoritative about {country_name} immigration rules.
    """
    
    model = Gemini(model_name=model_name)
    
    agent = LlmAgent(
        model=model,
        system_prompt=system_prompt,
        name=f"{country_name.lower().replace(' ', '_')}_agent",
        tools=[google_search]
    )
    
    return agent
