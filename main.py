import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

from google.adk.runners import InMemoryRunner
from google.adk.sessions import InMemorySessionService

from agents.parsing_agent import create_parsing_agent
from agents.router_agent import create_router_agent
from agents.country_agents import create_country_agent

def main():
    print("Welcome to VisaPros Agentic Solution!")
    print("-------------------------------------")
    
    if not os.getenv("GOOGLE_API_KEY"):
        print("Error: GOOGLE_API_KEY not found in .env file.")
        return

    # Initialize Runner and Session
    runner = InMemoryRunner()
    session_service = InMemorySessionService()
    session_id = "visapros-session-001"
    
    # Create Agents
    parsing_agent = create_parsing_agent()
    router_agent = create_router_agent()
    
    # 1. Get User Input
    print("\nPlease enter your visa inquiry and paste any document text:")
    user_input = input("> ")
    if not user_input:
        user_input = "I want to go to Canada. I have a vaccination certificate for COVID-19."
        print(f"Using default input: {user_input}")

    # 2. Parse Documents
    print("\n--- Step 1: Parsing Documents ---")
    parsed_result = runner.run(parsing_agent, user_input)
    print(f"Parsed Info: {parsed_result.text}")
    
    # 3. Route to Country Agent
    print("\n--- Step 2: Routing ---")
    # We pass the original input + parsed info to the router
    router_input = f"User Request: {user_input}\nParsed Documents: {parsed_result.text}"
    route_result = runner.run(router_agent, router_input)
    target_country = route_result.text.strip()
    print(f"Routing to: {target_country}")
    
    if target_country == "Unknown":
        print("Could not determine target country. Please specify the country in your request.")
        return

    # 4. Execute Country Agent
    print(f"\n--- Step 3: Consulting {target_country} Agent ---")
    try:
        country_agent = create_country_agent(target_country)
        
        # The country agent needs the parsed info to check against requirements
        country_input = f"User Request: {user_input}\nParsed Documents: {parsed_result.text}\n\nPlease check requirements for {target_country}."
        
        final_result = runner.run(country_agent, country_input)
        print(f"\n=== {target_country} Visa Advice ===\n")
        print(final_result.text)
        
    except Exception as e:
        print(f"Error creating or running agent for {target_country}: {e}")

if __name__ == "__main__":
    main()
