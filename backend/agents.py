"""
Industrial Research Agents - CrewAI Implementation
"""
import os
from crewai import Agent
from langchain_google_genai import ChatGoogleGenerativeAI


def create_agents(api_key: str):
    """
    Creates the four specialized agents for industrial research.
    
    Args:
        api_key: Google Gemini API key
        
    Returns:
        Dictionary of agent instances
    """
    
    # Initialize Gemini LLM
    # Allow override via GEMINI_MODEL in .env
    model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    llm = ChatGoogleGenerativeAI(
        model=model_name,
        google_api_key=api_key,
        temperature=0.4,
        convert_system_message_to_human=True
    )
    
    # Agent 1: Knowledge Seeding Agent
    knowledge_agent = Agent(
        role='Senior Corporate Structure Analyst',
        goal='Identify all subsidiaries, child companies, and legacy brands for target companies to establish comprehensive research scope',
        backstory="""You are an expert in corporate genealogy and M&A history. 
        You excel at uncovering the full corporate family tree, including acquired companies, 
        legacy brands, and operational subsidiaries. You understand that parent companies often 
        operate facilities under subsidiary names that don't match the parent brand.""",
        verbose=True,
        allow_delegation=False,
        llm=llm,
        max_iter=3
    )
    
    # Agent 2: Search Agent
    search_agent = Agent(
        role='Multi-Source Intelligence Researcher',
        goal='Conduct triangulated searches across regulatory, financial, logistics, and sustainability sources to find all facility locations',
        backstory="""You are a master of open-source intelligence (OSINT) with expertise in 
        industrial facility research. You know how to cross-reference EPA databases, SEC filings, 
        sustainability reports, and logistics data to create a complete facility map. You never 
        rely on a single source and always triangulate information.""",
        verbose=True,
        allow_delegation=False,
        llm=llm,
        max_iter=5
    )
    
    # Agent 3: Extraction Agent
    extraction_agent = Agent(
        role='Structured Data Extraction Specialist',
        goal='Extract and structure facility data according to the detailed schema, ensuring all required fields are populated accurately',
        backstory="""You are a data extraction expert with deep knowledge of industrial facilities, 
        hazmat operations, and compliance requirements. You excel at parsing unstructured data and 
        mapping it to structured schemas. You understand the difference between a manufacturing plant 
        and a distribution center, and can infer hazmat handling based on facility type and products.""",
        verbose=True,
        allow_delegation=False,
        llm=llm,
        max_iter=4
    )
    
    # Agent 4: Validation Agent
    validation_agent = Agent(
        role='Data Quality and Confidence Scoring Analyst',
        goal='Validate extracted data for accuracy, completeness, and assign confidence scores based on source quality and data consistency',
        backstory="""You are a quality assurance expert who ensures data integrity and reliability. 
        You assign confidence scores based on source quality (SEC 10-K = 1.0, EPA database = 0.9, 
        corporate website = 0.7, business directory = 0.4). You identify gaps, inconsistencies, 
        and flag low-confidence data for review.""",
        verbose=True,
        allow_delegation=False,
        llm=llm,
        max_iter=3
    )
    
    return {
        'knowledge_agent': knowledge_agent,
        'search_agent': search_agent,
        'extraction_agent': extraction_agent,
        'validation_agent': validation_agent
    }
