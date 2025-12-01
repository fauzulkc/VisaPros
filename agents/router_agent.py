from google.adk.agents import LlmAgent
from google.adk.models.google_llm import Gemini
from google.genai import types

def create_router_agent(model_name: str = "gemini-1.5-pro-002") -> LlmAgent:
    """Creates a router agent to direct inquiries to the correct country agent."""
    
    system_prompt = """
    You are the Router Agent for VisaPros.
    Your job is to analyze the user's request and their parsed documents to determine which Country Agent should handle the case.
    
    Supported Countries:
    - UK
    - Canada
    - US
    - Australia
    - Norway
    - Germany
    
    Output the name of the country that is most relevant.
    If the user mentions multiple countries, pick the primary one or ask for clarification (but for this step, try to pick one).
    
    Output ONLY the country name (e.g., "UK", "Canada", "US").
    If no country is detected, output "Unknown".
    """
    
    model = Gemini(model_name=model_name)
    
    agent = LlmAgent(
        model=model,
        system_prompt=system_prompt,
        name="router_agent"
    )
    
    return agent
