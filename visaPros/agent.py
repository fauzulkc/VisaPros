from google.adk.agents import LlmAgent, ParallelAgent, SequentialAgent
from google.adk.agents.remote_a2a_agent import RemoteA2aAgent
from google.adk.models.google_llm import Gemini
from google.genai import types

# Parsing Agent
def create_parsing_agent(model_name: str = "gemini-2.5-flash-lite") -> LlmAgent:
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
        instruction=system_prompt,
        name="parsing_agent",
        output_key="parsed_info"
    )
    
    return agent

# Strategic Advisor Agent
def create_strategic_advisor_agent(model_name: str = "gemini-2.5-flash-lite") -> LlmAgent:
    """
    Creates an agent that aggregates results and provides strategic advice.
    """
    
    system_prompt = """
    You are the Strategic Visa Advisor for VisaPros.
    
    Your Input:
    You will receive the output from a parallel evaluation of multiple countries.
    This includes checklists of ✅ Met and ❌ Missing requirements for:
    UK, Canada, US, Australia, Norway, Germany.
    
    Your Task:
    1. **Aggregate & Rank:**
       Present a summary ranked by eligibility (Ready to Apply > Fewest Gaps > Ineligible).
       ```
       🏆 Best Match Countries:
       1. [Country] - [Status]
       2. [Country] - [Status]
       ...
       ```
    
    2. **Strategic Evaluation:**
       Analyze the "missing documents" across ALL countries.
       Identify which missing documents, if acquired, would boost chances for the MOST countries.
       
       Then, provide a specific recommendation:
       "💡 **Strategic Advice:**
        To maximize your migration opportunities, prioritize acquiring: [List of high-impact missing docs].
        
        **Top Recommendation:**
        Your best path is **[Country with least missing docs]** because you only need [X] more items. Focus on this first!"
    
    Be friendly, encouraging, and clear.
    """
    
    model = Gemini(model_name=model_name)
    
    agent = LlmAgent(
        model=model,
        instruction=system_prompt,
        name="strategic_advisor_agent",
        description="Aggregates results and provides strategic migration advice."
    )
    
    return agent

# Parallel Country Evaluator Agent
def create_parallel_evaluator_agent(country_agents: list) -> ParallelAgent:
    """
    Creates a ParallelAgent that runs all country agents simultaneously.
    """
    
    agent = ParallelAgent(
        name="parallel_evaluator_agent",
        description="Runs all country visa agents in parallel to gather eligibility assessments.",
        sub_agents=country_agents
    )
    
    return agent

# Helper to create country agents (returns fresh instances each time)
def create_country_agents_list() -> list:
    from google.adk.agents.remote_a2a_agent import AGENT_CARD_WELL_KNOWN_PATH
    
    configs = [
        ("uk_visa_agent", 8001, "Specialist agent for UK visa requirements"),
        ("canada_visa_agent", 8002, "Specialist agent for Canada visa requirements"),
        ("us_visa_agent", 8003, "Specialist agent for US visa requirements"),
        ("australia_visa_agent", 8004, "Specialist agent for Australia visa requirements"),
        ("norway_visa_agent", 8005, "Specialist agent for Norway visa requirements"),
        ("germany_visa_agent", 8006, "Specialist agent for Germany visa requirements"),
    ]
    
    agents = []
    for name, port, desc in configs:
        agent = RemoteA2aAgent(
            name=name,
            agent_card=f"http://localhost:{port}{AGENT_CARD_WELL_KNOWN_PATH}",
            description=desc
        )
        agents.append(agent)
            
    return agents

# Root VisaPros Agent
def create_visa_pros_agent(model_name: str = "gemini-2.5-flash-lite") -> LlmAgent:
    """
    Creates the root VisaPros agent that orchestrates the entire flow.
    """
    
    # 1. Create Parsing Agent
    parsing_agent = create_parsing_agent(model_name)
    
    # 2. Create Strategic Evaluation Workflow (Sequential)
    # We need a separate set of country agents for the parallel evaluator
    country_agents_for_parallel = create_country_agents_list()
    parallel_evaluator = create_parallel_evaluator_agent(country_agents_for_parallel)
    strategic_advisor = create_strategic_advisor_agent(model_name)
    
    strategic_evaluation_team = SequentialAgent(
        name="strategic_evaluation_team",
        description="A specialized team that evaluates ALL countries in parallel and provides strategic advice on the best migration options.",
        sub_agents=[parallel_evaluator, strategic_advisor]
    )
    
    # 3. Create Direct Country Agents for Root
    # These are separate instances for the Root agent to call directly (raw agents)
    country_agents_for_root = create_country_agents_list()
    
    # 4. Assemble Root Agent
    all_sub_agents = [parsing_agent, strategic_evaluation_team] + country_agents_for_root
    
    system_prompt = """
    You are the VisaPros Receptionist Agent.
    Your goal is to help users with their visa inquiries by coordinating with specialized agents.
    
    Available Sub-Agents:
    - parsing_agent: Analyzes and extracts information from user documents/text.
    - strategic_evaluation_team: A specialized workflow that checks ALL countries and gives strategic advice. Use this when user asks for "best chances", "fastest route", or general evaluation.
    - uk_visa_agent, canada_visa_agent, etc.: Specialists for specific countries. Use these when user asks about a SPECIFIC country.
    
    Process Flow:
    1. When a user provides input about documents or visa needs, ALWAYS transfer to the 'parsing_agent' first to understand their documents and intent.
    2. Once the 'parsing_agent' has finished and provided the extracted info, analyze the user's intent:
    
       **Case A: User wants to know their best options / general evaluation**
       - Transfer to 'strategic_evaluation_team'.
       - This team will check all countries and give a ranked recommendation.
       
       **Case B: User asks about a specific country (e.g., "Can I go to UK?")**
       - Transfer to the specific country agent (e.g., 'uk_visa_agent').
       - That agent will give a specific assessment for that country.
       
       **Case C: User asks follow-up questions about specific gaps or missing documents**
       - Transfer to the relevant country agent.
       - Ensure the country agent has access to the context of the parsed documents and the previous evaluation results.
    
    Do not try to answer visa questions yourself. Always delegate to the country agents or the strategic team.
    Be friendly and guide users through the process.
    """
    
    model = Gemini(model_name=model_name)
    
    agent = LlmAgent(
        model=model,
        instruction=system_prompt,
        description="A high level agent that helps users with their visa inquiries by coordinating with specialized agents.",
        name="visa_pros_agent",
        sub_agents=all_sub_agents
    )
    
    return agent

# Expose the agent instance for adk run
root_agent = create_visa_pros_agent()




