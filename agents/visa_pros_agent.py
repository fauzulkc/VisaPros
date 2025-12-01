from google.adk.agents import LlmAgent
from google.adk.models.google_llm import Gemini
from google.genai import types

from agents.parsing_agent import create_parsing_agent
from agents.country_agents import create_country_agent

def create_visa_pros_agent(model_name: str = "gemini-1.5-pro-002") -> LlmAgent:
    """
    Creates the root VisaPros agent that orchestrates the entire flow.
    It acts as a receptionist and router.
    """
    
    # Create sub-agents
    parsing_agent = create_parsing_agent(model_name)
    
    # Create country agents
    countries = ["UK", "Canada", "US", "Australia", "Norway", "Germany"]
    country_agents = [create_country_agent(c, model_name) for c in countries]
    
    all_sub_agents = [parsing_agent] + country_agents
    
    system_prompt = """
    You are the VisaPros Receptionist Agent.
    Your goal is to help users with their visa inquiries by coordinating with specialized agents.
    
    Available Sub-Agents:
    - parsing_agent: Analyzes and extracts information from user documents/text.
    - [country]_agent: Specialists for specific countries (UK, US, Canada, etc.).
    
    Process Flow:
    1. When a user provides input, ALWAYS transfer to the 'parsing_agent' first to understand their documents and intent.
    2. Once the 'parsing_agent' has finished and provided the extracted info, analyze it.
    3. Based on the user's destination, transfer to the appropriate country agent (e.g., 'uk_agent', 'canada_agent').
    4. If the destination is unclear, ask the user for clarification.
    
    Do not try to answer visa questions yourself. Always delegate to the country agents.
    """
    
    model = Gemini(model_name=model_name)
    
    agent = LlmAgent(
        model=model,
        instruction=system_prompt,
        name="visa_pros_agent",
        sub_agents=all_sub_agents
    )
    
    return agent

# Expose the agent instance for adk run
# adk run agents.visa_pros_agent:visa_pros_agent
visa_pros_agent = create_visa_pros_agent()
