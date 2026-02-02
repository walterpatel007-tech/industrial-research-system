"""
Crew Orchestration - Main Research Pipeline
"""
from crewai import Crew, Process
from typing import Dict, List, Any
import contextlib
import io
import json
import logging
import os
import re

logger = logging.getLogger(__name__)


def _append_crewai_log(text: str) -> None:
    if not text or not text.strip():
        return
    os.makedirs("logs", exist_ok=True)
    with open(os.path.join("logs", "crewai.log"), "a", encoding="utf-8") as f:
        f.write(text.rstrip() + "\n")


class IndustrialResearchCrew:
    """
    Main crew orchestrator for industrial research workflow.
    """
    
    def __init__(self, api_key: str):
        """
        Initialize the research crew.
        
        Args:
            api_key: Google Gemini API key
        """
        self.api_key = api_key
        self.agents = None
        self.crew = None
        
    def setup_crew(self):
        """
        Set up agents and crew for research.
        """
        from backend.agents import create_agents
        
        self.agents = create_agents(self.api_key)
        
    def research_company(self, company_data: Dict[str, str], 
                        progress_callback=None) -> Dict[str, Any]:
        """
        Execute the full research workflow for a company.
        
        Args:
            company_data: Dictionary with 'name' and 'homepage' keys
            progress_callback: Optional callback function for progress updates
            
        Returns:
            Research results dictionary
        """
        from backend.tasks import create_tasks
        
        if progress_callback:
            progress_callback("knowledge", "active", 
                            f"Researching corporate structure for {company_data['name']}")
        
        # Create tasks for this company
        tasks = create_tasks(self.agents, company_data)
        
        # Create crew with sequential process
        crew = Crew(
            agents=list(self.agents.values()),
            tasks=tasks,
            process=Process.sequential,
            verbose=True
        )
        
        try:
            # Execute the crew workflow
            if progress_callback:
                progress_callback("knowledge", "active", "Identifying subsidiaries...")
            
            stdout_buf = io.StringIO()
            stderr_buf = io.StringIO()
            with contextlib.redirect_stdout(stdout_buf), contextlib.redirect_stderr(stderr_buf):
                result = crew.kickoff()

            stdout_text = stdout_buf.getvalue()
            stderr_text = stderr_buf.getvalue()
            if stdout_text:
                logger.info("CrewAI output:\n%s", stdout_text.strip())
            if stderr_text:
                logger.warning("CrewAI stderr:\n%s", stderr_text.strip())
            _append_crewai_log(stdout_text + ("\n" + stderr_text if stderr_text else ""))
            
            if progress_callback:
                progress_callback("validation", "completed", "Research completed!")
            
            # Parse and structure the results
            structured_results = self._parse_results(result, company_data)
            logger.info("Parsed structured results (count=%s)", len(structured_results))
            
            return {
                'status': 'success',
                'company': company_data['name'],
                'facilities': structured_results,
                'raw_output': str(result),
                'raw_final_output': getattr(result, 'final_output', None),
                'raw_result': result
            }
            
        except Exception as e:
            if progress_callback:
                progress_callback("system", "error", f"Error: {str(e)}")
            
            return {
                'status': 'error',
                'company': company_data['name'],
                'error': str(e),
                'facilities': []
            }
    
    def _parse_results(self, result: Any, company_data: Dict[str, str]) -> List[Dict[str, Any]]:
        """
        Parse crew results into structured facility data.
        
        Args:
            result: Raw crew output
            company_data: Company information
            
        Returns:
            List of facility dictionaries
        """
        def _extract_json_blob(text: str) -> Any:
            # Try direct JSON load first
            try:
                return json.loads(text)
            except Exception:
                pass
            # Prefer fenced JSON blocks
            fence = re.search(r'```json\s*(.*?)\s*```', text, re.DOTALL | re.IGNORECASE)
            if fence:
                return json.loads(fence.group(1))
            # Otherwise, try to locate the first JSON object/array
            match = re.search(r'(\[.*\]|\{.*\})', text, re.DOTALL)
            if match:
                return json.loads(match.group(1))
            return None

        def _normalize_facility(raw: Dict[str, Any]) -> Dict[str, Any]:
            key_map = {
                "Family Name": "familyName",
                "Site Name": "siteName",
                "Site City/Location": "siteLocation",
                "Site Type": "siteType",
                "Location & Address": "address",
                "Phone Number": "phoneNumber",
                "Products Manufactured": "productsManufactured",
                "Hazmat-Handled Products / Products Manufactured": "productsManufactured",
                "Estimated Site Size": "siteSize",
                "Estimated Employees": "employees",
                "Estimated # of Employees": "employees",
                "Hazmat Relevance": "hazmatRelevance",
                "Relevance for Hazmat and Why": "hazmatRelevance",
                "Primary Hazmat Categories": "hazmatCategories",
                "Primary Hazmat Categories Used": "hazmatCategories",
                "Hazmat Classes": "hazmatClasses",
                "Hazmat Classes Handled": "hazmatClasses",
                "Compliance Drivers": "complianceDrivers",
                "Confidence": "confidence",
                "Confidence Score": "confidence",
                "Sources": "sources",
                "Sources (URLs)": "sources",
                "Summary": "shortSummary",
                "LLM Summary": "shortSummary"
            }
            normalized: Dict[str, Any] = {}
            for k, v in raw.items():
                normalized[key_map.get(k, k)] = v
            # Fill familyName if missing
            normalized.setdefault("familyName", company_data.get("name"))
            # Normalize list fields
            for list_key in ("hazmatCategories", "hazmatClasses", "complianceDrivers", "sources"):
                val = normalized.get(list_key)
                if isinstance(val, str):
                    normalized[list_key] = [s.strip() for s in re.split(r"[;,]", val) if s.strip()]
            return normalized

        # 1) If result is already structured
        if isinstance(result, list):
            return [_normalize_facility(r) for r in result if isinstance(r, dict)]
        if isinstance(result, dict):
            for key in ("facilities", "results", "sites"):
                if key in result and isinstance(result[key], list):
                    return [_normalize_facility(r) for r in result[key] if isinstance(r, dict)]
            return [_normalize_facility(result)]

        # 2) Try to parse JSON from string output or known result attributes
        candidate_texts: List[str] = [str(result)]
        for attr in ("raw", "final_output", "output", "result", "json", "json_output", "output_json", "data"):
            if hasattr(result, attr):
                val = getattr(result, attr)
                if isinstance(val, list):
                    return [_normalize_facility(r) for r in val if isinstance(r, dict)]
                if isinstance(val, dict):
                    for key in ("facilities", "results", "sites"):
                        if key in val and isinstance(val[key], list):
                            return [_normalize_facility(r) for r in val[key] if isinstance(r, dict)]
                    return [_normalize_facility(val)]
                if isinstance(val, str):
                    candidate_texts.append(val)

        # Also check common dict-like methods
        for method_name in ("model_dump", "dict", "to_dict"):
            if hasattr(result, method_name) and callable(getattr(result, method_name)):
                try:
                    val = getattr(result, method_name)()
                except Exception:
                    continue
                if isinstance(val, dict):
                    for key in ("facilities", "results", "sites"):
                        if key in val and isinstance(val[key], list):
                            return [_normalize_facility(r) for r in val[key] if isinstance(r, dict)]
                    return [_normalize_facility(val)]

        for text in candidate_texts:
            try:
                parsed = _extract_json_blob(text)
            except Exception:
                parsed = None
            if isinstance(parsed, list):
                return [_normalize_facility(r) for r in parsed if isinstance(r, dict)]
            if isinstance(parsed, dict):
                for key in ("facilities", "results", "sites"):
                    if key in parsed and isinstance(parsed[key], list):
                        return [_normalize_facility(r) for r in parsed[key] if isinstance(r, dict)]
                return [_normalize_facility(parsed)]

        # No structured output parsed
        return []
