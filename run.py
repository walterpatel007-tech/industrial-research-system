"""
Batch runner for Industrial Research pipeline (CrewAI + Gemini).
Reads INPUT_CSV and OUTPUT_CSV from .env, runs research, writes CSV output.
Adds logging to logs/run.log and logs the validation agent output per company.
"""
import logging
import os
import sys
from typing import Dict, Any, List

import pandas as pd
from dotenv import load_dotenv
from backend.domain_config import (
    VALID_COMPLIANCE_DRIVERS,
    VALID_HAZMAT_CATEGORIES,
    VALID_HAZMAT_CLASSES,
    VALID_PRODUCT_CATEGORIES,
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


def require_env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise ValueError(f"Missing required env var: {name}")
    return value


def canonicalize_value(value: str, allowed: set[str]) -> str:
    if not value:
        return value
    if value in allowed:
        return value
    lower_map = {v.lower(): v for v in allowed}
    if value.lower() in lower_map:
        return lower_map[value.lower()]
    return value


def validate_multi_values(value: Any, allowed: set[str], fallback: str) -> str:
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
    normalized: list[str] = []
    for item in raw_items:
        canon = canonicalize_value(item, allowed)
        if canon in allowed:
            normalized.append(canon)
    if not normalized:
        return fallback
    return "; ".join(dict.fromkeys(normalized))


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


def facility_to_row(facility: Dict[str, Any], company_name: str) -> Dict[str, Any]:
    def _first_value(keys: List[str], default: Any = "") -> Any:
        for key in keys:
            if key in facility and facility.get(key) not in ("", None):
                return facility.get(key)
        return default

    hazmat_categories = _first_value(
        ["hazmatCategories", "primary_hazmat_categories", "Primary Hazmat Categories Used", "Primary Hazmat Categories"],
        [],
    )
    hazmat_classes = _first_value(
        ["hazmatClasses", "hazmat_classes", "Hazmat Classes Handled", "Hazmat Classes"],
        [],
    )
    compliance_drivers = _first_value(
        ["complianceDrivers", "compliance_drivers", "Compliance Drivers"],
        [],
    )
    sources = _first_value(
        ["sources", "Sources (URLs)", "Sources"],
        [],
    )

    return {
        'Family Name': _first_value(["familyName", "family_name", "Family Name"], company_name),
        'Site Name': _first_value(["siteName", "site_name", "Site Name"], ""),
        'Site City/Location': _first_value(["siteLocation", "site_city_location", "Site City/Location"], ""),
        'Site Type': _first_value(["siteType", "site_type", "Site Type"], ""),
        'Location & Address': _first_value(["address", "location_address", "Location & Address"], ""),
        'Phone Number': _first_value(["phoneNumber", "phone_number", "Phone Number"], ""),
        'Hazmat-Handled Products / Products Manufactured at Site': _first_value(
            [
                "productsManufactured",
                "products_manufactured",
                "Hazmat-Handled Products / Products Manufactured at Site",
                "Hazmat-Handled Products / Products Manufactured",
                "Products Manufactured",
            ],
            "",
        ),
        'Estimated Site Size': _first_value(["siteSize", "estimated_site_size", "Estimated Site Size"], ""),
        'Estimated # of Employees at Site': _first_value(
            ["employees", "estimated_employees", "Estimated # of Employees at Site", "Estimated # of Employees"],
            "",
        ),
        'Relevance for Hazmat and Why': _first_value(
            ["hazmatRelevance", "hazmat_relevance", "Relevance for Hazmat and Why", "Hazmat Relevance"],
            "",
        ),
        'Primary Hazmat Categories Used': '; '.join(hazmat_categories) if isinstance(hazmat_categories, list) else hazmat_categories,
        'Hazmat Classes Handled': '; '.join(hazmat_classes) if isinstance(hazmat_classes, list) else hazmat_classes,
        'Compliance Drivers': '; '.join(compliance_drivers) if isinstance(compliance_drivers, list) else compliance_drivers,
        'Research Confidence (0–1)': _first_value(
            ["confidence", "confidence_score", "Confidence Score", "Research Confidence (0–1)"],
            "",
        ),
        'Sources (URLs)': '; '.join(sources) if isinstance(sources, list) else sources,
        'LLM Summary (short)': _first_value(
            ["shortSummary", "llm_summary", "summary", "LLM Summary (short)", "LLM Summary", "Summary"],
            "",
        ),
    }


def setup_logging():
    os.makedirs("logs", exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(message)s",
        handlers=[
            logging.FileHandler(os.path.join("logs", "run.log"), encoding="utf-8"),
            logging.StreamHandler(sys.stdout),
        ],
    )


def main() -> int:
    setup_logging()
    load_dotenv()

    api_key = (os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or "").strip()
    if not api_key:
        logging.error("GEMINI_API_KEY or GOOGLE_API_KEY is required.")
        return 1

    input_csv = require_env("INPUT_CSV")
    output_csv = require_env("OUTPUT_CSV")

    if not os.path.exists(input_csv):
        logging.error(f"INPUT_CSV not found: {input_csv}")
        return 1

    from backend.crew import IndustrialResearchCrew

    crew = IndustrialResearchCrew(api_key)
    crew.setup_crew()

    df = pd.read_csv(input_csv)
    if df.empty:
        logging.error("INPUT_CSV has no rows.")
        return 1

    results: List[Dict[str, Any]] = []

    # Prepare output file for append-per-company
    output_dir = os.path.dirname(output_csv) or "."
    os.makedirs(output_dir, exist_ok=True)
    output_exists = os.path.exists(output_csv) and os.path.getsize(output_csv) > 0

    for idx, row in df.iterrows():
        company_name = row.get('Company Name', row.iloc[0])
        homepage = row.get('Homepage URL', row.iloc[1] if len(row) > 1 else '')
        company_data = {'name': company_name, 'homepage': homepage}
        logging.info(f"[{idx + 1}/{len(df)}] Processing {company_name} ...")

        result = crew.research_company(company_data)
        if result.get('status') != 'success':
            logging.error(f"FAILED {company_name}: {result.get('error', 'Unknown error')}")
            continue

        facilities = result.get('facilities') or []

        # Log final output snippet for debugging
        if result.get('raw_final_output'):
            logging.info(f"  final_output (trunc): {str(result.get('raw_final_output'))[:500]}")
        elif result.get('raw_output'):
            logging.info(f"  raw_output (trunc): {str(result.get('raw_output'))[:500]}")

        logging.info(f"  facilities_parsed={len(facilities)}")

        company_rows: List[Dict[str, Any]] = []
        for facility in facilities:
            row = facility_to_row(facility, company_name)
            row["Primary Hazmat Categories Used"] = validate_multi_values(
                row.get("Primary Hazmat Categories Used"),
                set(VALID_HAZMAT_CATEGORIES.keys()),
                fallback="Unknown",
            )
            row["Hazmat Classes Handled"] = validate_multi_values(
                row.get("Hazmat Classes Handled"),
                set(VALID_HAZMAT_CLASSES.keys()),
                fallback="Unknown",
            )
            row["Compliance Drivers"] = validate_multi_values(
                row.get("Compliance Drivers"),
                set(VALID_COMPLIANCE_DRIVERS.keys()),
                fallback="Unknown",
            )
            row["Hazmat-Handled Products / Products Manufactured at Site"] = validate_multi_values(
                row.get("Hazmat-Handled Products / Products Manufactured at Site"),
                set(VALID_PRODUCT_CATEGORIES.keys()),
                fallback="Unknown",
            )
            try:
                conf = float(row.get("Research Confidence (0–1)", 0))
                conf = min(1.0, max(0.0, conf))
            except Exception:
                conf = 0.0
            row["Research Confidence (0–1)"] = conf
            row["Sources (URLs)"] = normalize_sources(row.get("Sources (URLs)"))

            if is_blank(row.get("Sources (URLs)")) and all(
                is_blank(row.get(key))
                for key in ("Site Name", "Location & Address", "Site City/Location")
            ):
                continue

            results.append(row)
            company_rows.append(row)

        logging.info(f"  OK: {len(facilities)} sites")

        # Incremental write to CSV after each company
        if company_rows:
            df_append = pd.DataFrame(company_rows, columns=OUTPUT_COLUMNS)
            df_append.to_csv(
                output_csv,
                mode="a",
                header=not output_exists,
                index=False,
                encoding="utf-8",
                lineterminator="\n"
            )
            output_exists = True
            logging.info(f"  Wrote {len(company_rows)} rows to {output_csv}")

    if not results:
        logging.warning("No results generated.")

    # Final save to ensure consolidated file (append path already used)
    if results and not output_exists:
        pd.DataFrame(results, columns=OUTPUT_COLUMNS).to_csv(output_csv, index=False, encoding="utf-8", lineterminator="\n")
        logging.info(f"Saved results to: {output_csv}")
    elif results:
        logging.info(f"Saved results to: {output_csv}")
    else:
        open(output_csv, "a", encoding="utf-8").close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
