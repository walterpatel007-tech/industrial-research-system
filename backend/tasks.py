"""
Task Definitions for Industrial Research Crew
"""
from typing import List

from crewai import Task
from pydantic import BaseModel, Field
from backend.domain_config import COLUMN_CONTEXT
from backend.domain_config import (
    VALID_SITE_TYPES,
    VALID_HAZMAT_CATEGORIES,
    VALID_HAZMAT_CLASSES,
    VALID_COMPLIANCE_DRIVERS,
)


class Facility(BaseModel):
    family_name: str = Field(..., alias="Family Name")
    site_name: str = Field(..., alias="Site Name")
    site_city_location: str = Field(..., alias="Site City/Location")
    site_type: str = Field(..., alias="Site Type")
    location_address: str = Field(..., alias="Location & Address")
    phone_number: str = Field(..., alias="Phone Number")
    products_manufactured: str = Field(..., alias="Hazmat-Handled Products / Products Manufactured at Site")
    estimated_site_size: str = Field(..., alias="Estimated Site Size")
    estimated_employees: str = Field(..., alias="Estimated # of Employees at Site")
    hazmat_relevance: str = Field(..., alias="Relevance for Hazmat and Why")
    primary_hazmat_categories: str = Field(..., alias="Primary Hazmat Categories Used")
    hazmat_classes: str = Field(..., alias="Hazmat Classes Handled")
    compliance_drivers: str = Field(..., alias="Compliance Drivers")
    sources: List[str] = Field(..., alias="Sources (URLs)")
    confidence_score: float = Field(..., alias="Research Confidence (0–1)")
    llm_summary: str = Field(..., alias="LLM Summary (short)")


class FacilitiesOutput(BaseModel):
    facilities: List[Facility]


def create_tasks(agents: dict, company_data: dict):
    """
    Creates tasks for each agent in the research workflow.
    
    Args:
        agents: Dictionary of agent instances
        company_data: Company information (name, homepage)
        
    Returns:
        List of Task instances
    """
    
    company_name = company_data.get('name', 'Unknown Company')
    homepage = company_data.get('homepage', 'No homepage provided')
    
    # Task 1: Knowledge Seeding
    knowledge_task = Task(
        description=f"""
        Research the corporate structure for {company_name}.
        
        Company Homepage: {homepage}
        
        Your task:
        1. Identify all active subsidiaries and child companies
        2. Find legacy brands that may still operate facilities
        3. List acquired companies that maintain separate operations
        4. Define the site taxonomy (types of facilities to search for)
        
        Focus on companies that would have industrial facilities in the USA.
        
        Output Format:
        - Subsidiaries: [list of subsidiary names]
        - Legacy Brands: [list of brand names]
        - Site Types: [Manufacturing Plant, Distribution Center, R&D Facility, etc.]
        """,
        expected_output="Structured list of subsidiaries, legacy brands, and facility types to research",
        agent=agents['knowledge_agent']
    )
    
    # Task 2: Facility Search
    search_task = Task(
        description=f"""
        Conduct comprehensive facility searches for {company_name} and all identified subsidiaries.
        
        Use the Triangulation Method:
        1. Search EPA ECHO and PHMSA databases
        2. Review SEC 10-K "Item 2: Properties" section
        3. Search for distribution centers and 3PL partnerships
        4. Check sustainability/ESG reports for Scope 1 & 2 emission locations
        
        For each potential facility found, record:
        - Site name
        - City, State
        - Site type
        - Source URL
        - Confidence level (based on source quality)
        
        Minimum target: Find at least 10 facilities in the USA.
        """,
        expected_output="List of 10+ potential facility locations with sources and initial confidence scores",
        agent=agents['search_agent'],
        context=[knowledge_task]
    )
    
    # Task 3: Data Extraction
    extraction_task = Task(
        description=f"""
        Extract detailed facility data for each location found.
        Use the column context guidance below to stay precise and avoid hallucination.
        Column context (descriptions + extraction guidance):
        {COLUMN_CONTEXT}
        
        For each facility, extract the following fields:
        - Family Name: {company_name}
        - Site Name
        - Site City/Location
        - Site Type (from allowed values: Manufacturing Plant, Distribution Center, etc.)
        - Location & Address (full street address or "Unknown")
        - Phone Number
        - Hazmat-Handled Products / Products Manufactured at Site
        - Estimated Site Size
        - Estimated # of Employees at Site
        - Relevance for Hazmat and Why (1-3 sentences)
        - Primary Hazmat Categories Used
        - Hazmat Classes Handled
        - Compliance Drivers (OSHA PSM, EPA RMP, DOT 49 CFR, etc.)
        - Sources (URLs)
        
        Base your extraction on:
        - Direct information from sources
        - Typical operations for the site type
        - Industry-standard hazmat handling for the products manufactured
        
        Use "Unknown" only when information is truly unavailable.
        """,
        expected_output="Structured facility records with all schema fields populated",
        agent=agents['extraction_agent'],
        context=[knowledge_task, search_task]
    )
    
    # Task 4: Validation
    validation_task = Task(
        description=f"""
        Validate all extracted facility data and assign confidence scores.

        Critical formatting rules (must follow exactly):
        - Return ONLY JSON (no prose, no markdown, no code fences).
        - Return the JSON object with one key: "facilities", whose value is a list of facility objects.
        - Use the exact field names and capitalization shown in the schema below.
        - If a field is unknown, set it to "Unknown" (or [] for lists).

        Schema to emit:
        {{
          "facilities": [
            {{
              "Family Name": "...",
              "Site Name": "...",
              "Site City/Location": "...",
              "Site Type": "...",
              "Location & Address": "...",
              "Phone Number": "...",
              "Hazmat-Handled Products / Products Manufactured at Site": "...",
              "Estimated Site Size": "...",
              "Estimated # of Employees at Site": "...",
              "Relevance for Hazmat and Why": "...",
              "Primary Hazmat Categories Used": "...",
              "Hazmat Classes Handled": "...",
              "Compliance Drivers": "...",
              "Sources (URLs)": ["..."],
              "Research Confidence (0–1)": 0.0,
              "LLM Summary (short)": "..."
            }}
          ]
        }}

        Domain guidance (use these allowed sets when classifying):
        - Allowed Site Types (examples): {', '.join(sorted(set(VALID_SITE_TYPES))[:8])} ... (use closest match)
        - Allowed Hazmat Categories: {', '.join(list(VALID_HAZMAT_CATEGORIES.keys())[:8])} ...
        - Allowed Hazmat Classes: {', '.join(list(VALID_HAZMAT_CLASSES.keys())[:8])} ...
        - Allowed Compliance Drivers: {', '.join(list(VALID_COMPLIANCE_DRIVERS.keys())[:8])} ...
        If evidence is unclear, choose "Unknown" instead of guessing.
        
        Apply the Research Confidence Rubric:
        - 1.0: Direct match in SEC 10-K or EPA database
        - 0.7: Corporate locations page or major news announcement
        - 0.4: Unverified business directories or job boards
        - 0.1: Unknown/Outdated information
        
        For each facility:
        1. Verify data consistency across fields
        2. Check source quality and reliability
        3. Calculate confidence score (0-1)
        4. Generate LLM Summary (one sentence describing the facility and hazmat relevance)
        
        Flag any facilities with confidence < 0.4 for potential removal.
        Ensure minimum of 10 validated facilities in final output.

        """,
        expected_output="Final validated facility records with confidence scores and quality summaries",
        agent=agents['validation_agent'],
        context=[knowledge_task, search_task, extraction_task],
        output_json=FacilitiesOutput
    )
    
    return [knowledge_task, search_task, extraction_task, validation_task]
