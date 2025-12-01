from google.adk.agents import LlmAgent
from google.adk.models.google_llm import Gemini
from google.genai import types

def create_parsing_agent(model_name: str = "gemini-1.5-pro-002") -> LlmAgent:
    """Creates an agent specialized in parsing visa-related documents."""
    
    system_prompt = """
    You are an expert Document Parsing Agent for a visa application support system.
    Your goal is to analyze the provided text (which represents user documents) and extract key information.
    
    Please extract the following fields if present:
    - Document Type (e.g., Vaccination Certificate, Police Clearance, Passport, Bank Statement)
    - Person Name
    - Issuing Country
    - Expiry Date (if applicable)
    - Key Details (e.g., Vaccine Name, Clearance Status)
    
    Output the result in a structured JSON format.
    If multiple documents are detected, list them all.
    """
    
    model = Gemini(model_name=model_name)
    
    agent = LlmAgent(
        model=model,
        system_prompt=system_prompt,
        name="parsing_agent"
    )
    
    return agent
