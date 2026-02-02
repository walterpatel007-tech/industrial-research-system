import os
import json
import time
import logging
from pathlib import Path
from typing import Dict, List, Any, Set, TypedDict

import pandas as pd
from dotenv import load_dotenv
try:
    from langchain.output_parsers import PydanticOutputParser
except ImportError:
    from langchain_core.output_parsers import PydanticOutputParser
try:
    from langchain_tavily import TavilySearch
except ImportError:  # fallback for older installs
    from langchain_community.tools.tavily_search import TavilySearchResults
from langchain_community.document_loaders import FireCrawlLoader
from langgraph.graph import StateGraph, END
from pydantic import BaseModel, Field

try:
    from langchain_openai import ChatOpenAI
except ImportError:
    ChatOpenAI = None
try:
    from langchain_anthropic import ChatAnthropic
except ImportError:
    ChatAnthropic = None
try:
    from langchain_google_genai import ChatGoogleGenerativeAI
except ImportError:
    ChatGoogleGenerativeAI = None
try:
    from langchain_ollama import ChatOllama
except ImportError:
    ChatOllama = None

try:
    from .domain_config import (
        COLUMN_CONTEXT,
        VALID_COMPLIANCE_DRIVERS,
        VALID_HAZMAT_CATEGORIES,
        VALID_HAZMAT_CLASSES,
        VALID_PRODUCT_CATEGORIES,
        VALID_SITE_TYPES,
    )
except ImportError:
    from domain_config import (
        COLUMN_CONTEXT,
        VALID_COMPLIANCE_DRIVERS,
        VALID_HAZMAT_CATEGORIES,
        VALID_HAZMAT_CLASSES,
        VALID_PRODUCT_CATEGORIES,
        VALID_SITE_TYPES,
    )


OUTPUT_COLUMNS = [
    "Family Name",
    "Site Name",
    "Site City/Location",
    "Site Type",
    "Location & Address",
    "Phone Number",
    "Hazmat-Handled Products / Products Manufactured at Site",
    "Estimated Site Size",
    "Estimated # of Employees at Site",
    "Relevance for Hazmat and Why",
    "Primary Hazmat Categories Used",
    "Hazmat Classes Handled",
    "Compliance Drivers",
    "Research Confidence (0–1)",
    "Sources (URLs)",
    "LLM Summary (short)",
]


class SiteRecord(BaseModel):
    model_config = {"populate_by_name": True}

    family_name: str | None = Field(default=None, alias="Family Name")
    site_name: str | None = Field(default=None, alias="Site Name")
    site_city_location: str | None = Field(default=None, alias="Site City/Location")
    site_type: str | None = Field(default=None, alias="Site Type")
    location_address: str | None = Field(default=None, alias="Location & Address")
    phone_number: str | None = Field(default=None, alias="Phone Number")
    hazmat_products: List[str] | None = Field(
        default=None,
        alias="Hazmat-Handled Products / Products Manufactured at Site",
    )
    estimated_site_size: str | None = Field(default=None, alias="Estimated Site Size")
    estimated_employees: str | None = Field(default=None, alias="Estimated # of Employees at Site")
    hazmat_relevance: str | None = Field(
        default=None,
        alias="Relevance for Hazmat and Why",
        description=COLUMN_CONTEXT["Relevance for Hazmat and Why"]["extraction_guidance"],
    )
    hazmat_categories: List[str] | None = Field(
        default=None,
        alias="Primary Hazmat Categories Used",
    )
    hazmat_classes: List[str] | None = Field(
        default=None,
        alias="Hazmat Classes Handled",
    )
    compliance_drivers: List[str] | None = Field(
        default=None,
        alias="Compliance Drivers",
    )
    research_confidence: float | None = Field(default=None, alias="Research Confidence (0–1)")
    sources_urls: List[str] | None = Field(default=None, alias="Sources (URLs)")
    llm_summary: str | None = Field(default=None, alias="LLM Summary (short)")


class ExtractionResult(BaseModel):
    sites: List[SiteRecord]


class AgentState(TypedDict):
    company: str
    urls: List[str]
    search_results: List[Dict[str, Any]]
    raw_markdown: str
    scraped_pages: List[Dict[str, str]]
    search_context: str
    extracted_data: Dict[str, Any]


def get_llm(
    provider: str = "openai",
    model: str | None = None,
    base_url: str | None = None,
    azure_endpoint: str | None = None,
    azure_deployment: str | None = None,
    azure_api_version: str = "2024-02-01",
):
    provider = provider.strip().lower()
    temperature = 0.1

    if provider in ("openai", "openai_compatible", "azure"):
        if ChatOpenAI is None:
            raise RuntimeError("langchain-openai is required for OpenAI/Azure providers")

        if provider == "azure":
            api_key = os.getenv("AZURE_OPENAI_API_KEY")
            endpoint = azure_endpoint
            deployment = azure_deployment
            api_version = azure_api_version
            if not api_key or not endpoint or not deployment:
                raise RuntimeError(
                    "AZURE_OPENAI_API_KEY, AZURE_OPENAI_ENDPOINT, and AZURE_OPENAI_DEPLOYMENT are required"
                )
            return ChatOpenAI(
                azure_deployment=deployment,
                api_version=api_version,
                azure_endpoint=endpoint,
                api_key=api_key,
                temperature=temperature,
            )

        api_key = os.getenv("OPENAI_API_KEY")
        chosen_model = model or "gpt-4o-mini"
        if not api_key:
            raise RuntimeError("OPENAI_API_KEY is required for OpenAI providers")
        if provider == "openai_compatible" and not base_url:
            raise RuntimeError("OPENAI_BASE_URL is required for openai_compatible provider")
        return ChatOpenAI(
            model=chosen_model,
            api_key=api_key,
            base_url=base_url,
            temperature=temperature,
        )

    if provider == "anthropic":
        if ChatAnthropic is None:
            raise RuntimeError("langchain-anthropic is required for Anthropic provider")
        api_key = os.getenv("ANTHROPIC_API_KEY")
        chosen_model = model or "claude-3-5-sonnet-20240620"
        if not api_key or not chosen_model:
            raise RuntimeError("ANTHROPIC_API_KEY and ANTHROPIC_MODEL are required")
        return ChatAnthropic(model=chosen_model, api_key=api_key, temperature=temperature)

    if provider in ("gemini", "google"):
        if ChatGoogleGenerativeAI is None:
            raise RuntimeError("langchain-google-genai is required for Gemini provider")
        api_key = os.getenv("GOOGLE_API_KEY")
        chosen_model = model or "gemini-2.5-pro"
        if not api_key or not chosen_model:
            raise RuntimeError("GOOGLE_API_KEY and GEMINI_MODEL are required")
        return ChatGoogleGenerativeAI(
            model=chosen_model,
            google_api_key=api_key,
            temperature=temperature,
        )

    if provider == "ollama":
        if ChatOllama is None:
            raise RuntimeError("langchain-ollama is required for Ollama provider")
        chosen_model = model or "llama3.1"
        if not chosen_model:
            raise RuntimeError("OLLAMA_MODEL is required for Ollama provider")
        return ChatOllama(model=chosen_model, base_url=base_url, temperature=temperature)

    raise RuntimeError(f"Unsupported LLM_PROVIDER: {provider}")


def canonicalize_value(value: str, allowed: Set[str]) -> str:
    if not value:
        return value
    if value in allowed:
        return value
    lower_map = {v.lower(): v for v in allowed}
    if value.lower() in lower_map:
        return lower_map[value.lower()]
    return value


def validate_with_lookup(value: str, allowed: Set[str], fallback: str) -> str:
    if not value:
        return fallback
    value = value.strip()
    if not allowed:
        return value
    value = canonicalize_value(value, allowed)
    if value not in allowed:
        return fallback
    return value


def validate_multi_values(value: Any, allowed: Set[str], fallback: str) -> str:
    if not value:
        return fallback
    if isinstance(value, list):
        raw_items = [str(v).strip() for v in value if v]
    else:
        raw_items = [v.strip() for v in str(value).split(";") if v.strip()]
        if len(raw_items) == 1 and "," in raw_items[0]:
            raw_items = [v.strip() for v in raw_items[0].split(",") if v.strip()]
    if not raw_items:
        return fallback
    normalized = []
    for item in raw_items:
        canon = canonicalize_value(item, allowed)
        if canon in allowed:
            normalized.append(canon)
    if not normalized:
        return fallback
    return "; ".join(dict.fromkeys(normalized))


def search_tavily(query: str, num_results: int = 5) -> List[Dict[str, Any]]:
    if "TavilySearch" in globals():
        tavily = TavilySearch(max_results=num_results)
    else:
        tavily = TavilySearchResults(max_results=num_results)
    results = tavily.invoke(query)
    normalized: List[Dict[str, Any]] = []
    for item in results:
        if isinstance(item, dict):
            normalized.append({
                "title": item.get("title"),
                "link": item.get("url") or item.get("link"),
                "snippet": item.get("content") or item.get("snippet"),
            })
        else:
            normalized.append({
                "title": None,
                "link": None,
                "snippet": str(item),
            })
    return normalized


def build_search_context(results: List[Dict[str, Any]]) -> str:
    lines = []
    for i, r in enumerate(results, 1):
        title = r.get("title") or ""
        link = r.get("link") or ""
        snippet = r.get("snippet") or ""
        lines.append(f"[{i}] {title}\n{link}\n{snippet}")
    return "\n\n".join(lines)


def build_company_queries(company: str) -> List[str]:
    c = company.strip()
    base = [
        f'"{c}" (locations OR facilities OR plants OR "our locations") -jobs -careers',
        f'"{c}" ("our plants" OR "manufacturing sites" OR "plant list") -jobs -careers',
        f'"{c}" ("global locations" OR "site locations" OR "facility locations") -jobs -careers',
        f'"{c}" (manufacturing OR production) (site OR plant OR facility) "location"',
        f'"{c}" "contact us" (address OR headquarters) -jobs -careers',
        f'"{c}" "press release" (opens OR opening OR expansion) (facility OR plant OR site)',
        f'site:sec.gov "{c}" (10-K OR 10K) filetype:pdf (facilities OR locations)',
        f'"{c}" (annual report OR sustainability report) filetype:pdf (facilities OR locations)',
        f'site:osha.gov "{c}" (citation OR violation)',
        f'site:phmsa.dot.gov "{c}" registration',
        f'site:epa.gov "{c}" ("hazardous materials" OR "hazardous waste" OR enforcement)',
        f'site:linkedin.com/company "{c}"',
        f'"{c}" (OpenCorporates OR "D&B Hoovers" OR Crunchbase OR "Bloomberg profile")',
    ]

    seen: Set[str] = set()
    queries: List[str] = []
    for q in base:
        if q not in seen:
            seen.add(q)
            queries.append(q)
    return queries


def dedupe_results(results: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    seen_links: Set[str] = set()
    unique: List[Dict[str, Any]] = []
    for item in results:
        link = (item.get("link") or "").strip()
        if not link or link in seen_links:
            continue
        seen_links.add(link)
        unique.append(item)
    return unique


def search_node(state: AgentState) -> Dict[str, Any]:
    queries = build_company_queries(state["company"])
    all_results: List[Dict[str, Any]] = []
    for query in queries:
        all_results.extend(search_tavily(query))
    results = dedupe_results(all_results)
    search_context = build_search_context(results)
    urls = [r["link"] for r in results if r.get("link")]
    return {"urls": urls, "search_context": search_context, "search_results": results}


def _build_rank_keywords() -> Set[str]:
    keywords: Set[str] = set()

    # Column names and guidance text from domain_config.
    for col, meta in COLUMN_CONTEXT.items():
        keywords.add(col.lower())
        for value in meta.values():
            if isinstance(value, str):
                for token in value.lower().replace("(", " ").replace(")", " ").split():
                    if len(token) >= 4:
                        keywords.add(token)

    # Allowed values are strong signals for relevant pages.
    for value in VALID_SITE_TYPES:
        if isinstance(value, str):
            keywords.add(value.lower())
    for value in VALID_HAZMAT_CATEGORIES.keys():
        keywords.add(value.lower())
    for value in VALID_HAZMAT_CLASSES.keys():
        keywords.add(value.lower())
    for value in VALID_COMPLIANCE_DRIVERS.keys():
        keywords.add(value.lower())
    for value in VALID_PRODUCT_CATEGORIES.keys():
        keywords.add(value.lower())

    # Add a small curated set of high-signal site terms.
    keywords.update(
        {
            "locations",
            "location",
            "contact",
            "facility",
            "facilities",
            "plant",
            "plants",
            "operations",
            "manufacturing",
            "site",
            "sites",
            "address",
            "phone",
        }
    )
    return keywords


def scrape_node(state: AgentState) -> Dict[str, Any]:
    rank_keywords = _build_rank_keywords()

    def score_result(item: Dict[str, Any]) -> int:
        haystack = " ".join(
            [
                str(item.get("title") or ""),
                str(item.get("link") or ""),
                str(item.get("snippet") or ""),
            ]
        ).lower()
        return sum(1 for k in rank_keywords if k in haystack)

    combined: List[str] = []
    scraped_pages: List[Dict[str, str]] = []
    search_results = state.get("search_results") or []
    if search_results:
        ranked = sorted(search_results, key=score_result, reverse=True)
        candidate_urls = [r.get("link") for r in ranked if r.get("link")]
    else:
        candidate_urls = state.get("urls", [])

    max_urls = 12
    for url in candidate_urls[:max_urls]:
        try:
            loader = FireCrawlLoader(url=url, mode="scrape")
            docs = loader.load()
            if docs:
                url_chunks: List[str] = []
                for doc in docs:
                    if doc and doc.page_content:
                        url_chunks.append(doc.page_content)
                url_text = "\n\n".join(url_chunks)
                if url_text:
                    scraped_pages.append({"url": url, "content": url_text})
                    combined.append(url_text)
        except Exception as exc:
            logging.warning("Failed to scrape %s: %s", url, exc)
    raw_markdown = "\n\n".join(combined)
    return {
        "raw_markdown": raw_markdown[:50000],
        "scraped_pages": scraped_pages,
    }


def extract_node(state: AgentState) -> Dict[str, Any]:
    llm = get_llm(provider="gemini", model="gemini-1.5-pro")
    parser = PydanticOutputParser(pydantic_object=ExtractionResult)
    use_structured = hasattr(llm, "with_structured_output")
    if use_structured:
        llm = llm.with_structured_output(ExtractionResult)

    scraped_pages = state.get("scraped_pages") or []
    per_url_blocks: List[str] = []
    per_url_limit = 12000
    for page in scraped_pages:
        url = page.get("url") or ""
        content = (page.get("content") or "")[:per_url_limit]
        if content:
            per_url_blocks.append(f"URL: {url}\n{content}")
    per_url_context = "\n\n---\n\n".join(per_url_blocks)

    prompt = (
        f"Company: {state['company']}\n\n"
        "Column definitions and extraction guidance:\n"
        f"{json.dumps(COLUMN_CONTEXT, ensure_ascii=False)}\n\n"
        "Allowed lookup values (choose based on meaning, not exact keywords):\n"
        f"Site Types: {json.dumps(VALID_SITE_TYPES)}\n"
        f"Primary Hazmat Categories Used: {json.dumps(list(VALID_HAZMAT_CATEGORIES.keys()))}\n"
        f"Hazmat Category Descriptions: {json.dumps(VALID_HAZMAT_CATEGORIES)}\n"
        f"Hazmat Classes Handled: {json.dumps(list(VALID_HAZMAT_CLASSES.keys()))}\n"
        f"Hazmat Class Descriptions: {json.dumps(VALID_HAZMAT_CLASSES)}\n"
        f"Compliance Drivers: {json.dumps(list(VALID_COMPLIANCE_DRIVERS.keys()))}\n"
        f"Compliance Driver Descriptions: {json.dumps(VALID_COMPLIANCE_DRIVERS)}\n"
        "Hazmat-Handled Products / Products Manufactured at Site: "
        f"{json.dumps(list(VALID_PRODUCT_CATEGORIES.keys()))}\n"
        "Product Category Descriptions: "
        f"{json.dumps(VALID_PRODUCT_CATEGORIES)}\n\n"
        "Search results:\n"
        f"{state.get('search_context', '')}\n\n"
        "Scraped pages by URL:\n"
        f"{per_url_context}\n\n"
        "Aggregated scraped content:\n"
        f"{state.get('raw_markdown', '')}\n\n"
        "Return ALL distinct sites explicitly named in the sources. Do not merge "
        "multiple sites into one record; output one site object per facility. "
        "Only include sites that are explicitly named in the sources. If the sources "
        "do not name any sites, return an empty sites array."
    )

    if not use_structured:
        prompt = f"{prompt}\n\n{parser.get_format_instructions()}"

    result = llm.invoke(prompt)
    if use_structured:
        if hasattr(result, "model_dump"):
            payload = result.model_dump(by_alias=True)
        else:
            payload = result.dict(by_alias=True)
    else:
        content = result.content if hasattr(result, "content") else str(result)
        payload = parser.parse(content).model_dump(by_alias=True)
    return {"extracted_data": payload}


workflow = StateGraph(AgentState)
workflow.add_node("search", search_node)
workflow.add_node("scrape", scrape_node)
workflow.add_node("extract", extract_node)
workflow.set_entry_point("search")
workflow.add_edge("search", "scrape")
workflow.add_edge("scrape", "extract")
workflow.add_edge("extract", END)
app = workflow.compile()


def get_confidence_column(columns: List[str]) -> str:
    for col in columns:
        if col.lower().startswith("research confidence"):
            return col
    return "Research Confidence"


def normalize_sources(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, list):
        return "; ".join([str(v) for v in value if v])
    return str(value)

def is_blank(value: Any) -> bool:
    if value is None:
        return True
    text = str(value).strip()
    return text == "" or text.lower() == "unknown"

def main() -> None:
    load_dotenv()
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")

    input_csv_value = os.getenv("INPUT_CSV")
    output_csv_value = os.getenv("OUTPUT_CSV")
    if not input_csv_value:
        raise RuntimeError("INPUT_CSV must be set in .env")
    if not output_csv_value:
        raise RuntimeError("OUTPUT_CSV must be set in .env")
    input_csv = Path(input_csv_value)
    output_csv = Path(output_csv_value)

    if not input_csv.exists():
        raise FileNotFoundError(f"Input CSV not found: {input_csv}")
    company_column = "Customer Price Group Description"
    df = pd.read_csv(input_csv)
    if company_column not in df.columns:
        raise ValueError(f"Input CSV must have a '{company_column}' column")

    lookup_values = {
        "Primary Hazmat Categories Used": list(VALID_HAZMAT_CATEGORIES.keys()),
        "Hazmat Category Descriptions": VALID_HAZMAT_CATEGORIES,
        "Hazmat Classes Handled": list(VALID_HAZMAT_CLASSES.keys()),
        "Hazmat Class Descriptions": VALID_HAZMAT_CLASSES,
        "Compliance Drivers": list(VALID_COMPLIANCE_DRIVERS.keys()),
        "Compliance Driver Descriptions": VALID_COMPLIANCE_DRIVERS,
        "Hazmat-Handled Products / Products Manufactured at Site": list(VALID_PRODUCT_CATEGORIES.keys()),
        "Product Category Descriptions": VALID_PRODUCT_CATEGORIES,
    }

    tavily_key = os.getenv("TAVILY_API_KEY")
    if not tavily_key:
        raise RuntimeError("TAVILY_API_KEY is required for web search")

    firecrawl_key = os.getenv("FIRECRAWL_API_KEY")
    if not firecrawl_key:
        raise RuntimeError("FIRECRAWL_API_KEY is required for web scraping")

    confidence_col = get_confidence_column(OUTPUT_COLUMNS)

    rows: List[Dict[str, Any]] = []
    for _, row in df.iterrows():
        company = str(row.get(company_column, "")).strip()
        if not company:
            continue

        logging.info("Researching %s", company)
        try:
            output = app.invoke({"company": company})
            records = output.get("extracted_data", {}).get("sites", [])

            if not records:
                continue

            for record in records:
                # Normalize and validate key fields.
                record.setdefault("Family Name", company)
                record.setdefault("Site Name", company)

                record["Primary Hazmat Categories Used"] = validate_multi_values(
                    record.get("Primary Hazmat Categories Used", ""),
                    set(lookup_values.get("Primary Hazmat Categories Used", [])),
                    fallback="Unknown",
                )

                record["Hazmat Classes Handled"] = validate_multi_values(
                    record.get("Hazmat Classes Handled", ""),
                    set(lookup_values.get("Hazmat Classes Handled", [])),
                    fallback="Unknown",
                )

                record["Compliance Drivers"] = validate_multi_values(
                    record.get("Compliance Drivers", ""),
                    set(lookup_values.get("Compliance Drivers", [])),
                    fallback="Unknown",
                )

                record["Hazmat-Handled Products / Products Manufactured at Site"] = validate_multi_values(
                    record.get("Hazmat-Handled Products / Products Manufactured at Site", ""),
                    set(lookup_values.get("Hazmat-Handled Products / Products Manufactured at Site", [])),
                    fallback="Unknown",
                )

                # Confidence normalization.
                try:
                    conf = float(record.get(confidence_col, 0))
                    conf = min(1.0, max(0.0, conf))
                except Exception:
                    conf = 0.0
                record[confidence_col] = conf

                # Sources normalization.
                if "Sources (URLs)" in OUTPUT_COLUMNS:
                    record["Sources (URLs)"] = normalize_sources(record.get("Sources (URLs)"))

                # Drop records without any concrete site evidence.
                if is_blank(record.get("Sources (URLs)")) and all(
                    is_blank(record.get(key))
                    for key in ("Site Name", "Location & Address", "Site City/Location")
                ):
                    continue

                # Ensure all columns exist.
                output_row = {col: record.get(col, "") for col in OUTPUT_COLUMNS}
                rows.append(output_row)

                # Write incrementally for safety.
                out_df = pd.DataFrame([output_row], columns=OUTPUT_COLUMNS)
                if output_csv.exists():
                    out_df.to_csv(output_csv, mode="a", header=False, index=False)
                else:
                    out_df.to_csv(output_csv, mode="w", header=True, index=False)

            time.sleep(1.5)
        except Exception as exc:
            logging.exception("Failed for %s: %s", company, exc)
            continue

    logging.info("Done. Rows written: %s", len(rows))


if __name__ == "__main__":
    main()
