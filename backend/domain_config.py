from typing import Dict, List

VALID_SITE_TYPES = [
    "Manufacturing Plant",
    "Chemical R&D Lab",
    "Distribution Center",
    "Blending/Filling Facility",
    "Waste Treatment / Utility",
    "Tank Farm",
    "Polymerization / Extrusion",
    "Corporate / Office",
    "Manufacturing plant",
    "Chemical R&D lab",
    "Distribution center",
    "Blending operation",
    "Waste treatment/utility ops",
    "Drum Filling",
    "Bulk Blending",
    "Polymer Reactors",
    "Thermal Oxidizer",
    "Wastewater Treatment",
    "Cleanroom/Labs",
    "Cold Storage",
    "Gas Handling",
    "Flares",
    "Pilot Plant",
    "Packaging / Kitting Facility",
    "Recycling / Reclamation Center",
    "Logistics Hub / 3PL",
    "Laboratory / Testing Facility",
    "Maintenance / Repair Facility",
    "Warehouse / Storage Only",
    "Research Campus / Innovation Center",
    "Energy Generation Facility",
    "Port / Marine Terminal",
    "Airport Cargo / Ground Ops",
    "Retail Distribution / Fulfillment Center",
]

VALID_HAZMAT_CATEGORIES = {
    "Explosives": "Substances or devices capable of producing an explosion (e.g., fireworks, ammunition, blasting agents)",
    "Radioactives": "Materials that emit ionizing radiation (e.g., uranium, medical isotopes)",
    "Biohazards": "Biological substances that pose a threat to human or environmental health (e.g., infectious agents, medical waste)",
    "Reactive Materials": "Substances that react violently with water, air, or other chemicals (e.g., sodium, peroxides)",
    "Cryogenics": "Extremely low-temperature gases or liquids (e.g., liquid nitrogen, liquid helium)",
    "Peroxides": "Organic or inorganic peroxides that are unstable and may detonate or combust spontaneously",
    "Combustible Liquids": "Liquids with flash points above 60C but still capable of catching fire (e.g., diesel, fuel oils)",
    "Marine Pollutants": "Substances harmful to aquatic life, often regulated under IMDG Code",
    "Infectious Substances": "Materials known or reasonably expected to contain pathogens (e.g., clinical samples, medical waste)",
    "Environmentally Hazardous Substances": "Chemicals that pose a risk to the environment, including aquatic toxicity or ozone depletion potential",
    "Flammable Liquids": "Includes gasoline, solvents, alcohols",
    "Corrosives": "Acids, bases, or other materials that degrade or destroy other substances",
    "Toxics": "Toxic chemicals or substances harmful to health",
    "Gases": "Compressed, liquefied, or dissolved gases (flammable, toxic, inert)",
    "Oxidizers": "Materials that can cause or enhance combustion",
    "Fluorochemicals": "Fluorinated compounds used in refrigerants, coatings, etc.",
    "Polymers / PFAS": "Includes fluoropolymers and per- and polyfluoroalkyl substances",
    "Other": "Any other hazmat category not listed above",
}

VALID_HAZMAT_CLASSES = {
    "Class 1 Explosives": "Materials that pose a risk of explosion (e.g., fireworks, ammunition)",
    "Class 1.1": "Mass explosion hazard",
    "Class 1.2": "Projection hazard but not mass explosion",
    "Class 1.3": "Fire hazard and minor blast/projection hazard",
    "Class 1.4": "Minor explosion hazard",
    "Class 1.5": "Very insensitive explosives",
    "Class 1.6": "Extremely insensitive articles",
    "Class 2.1 Flammable Gas": "Gases that ignite easily (e.g., propane, hydrogen)",
    "Class 2.2 Nonflammable Gas": "Inert or compressed gases (e.g., nitrogen, CO2)",
    "Class 2.3 Toxic Gas": "Gases that are toxic or pose inhalation hazards",
    "Class 3 Flammable Liquid": "Liquids with flash points below 60C (e.g., gasoline, acetone)",
    "Class 4 Flammable Solid": "Solids that ignite easily (e.g., magnesium, sulfur)",
    "Class 4.1": "Flammable solids",
    "Class 4.2": "Spontaneously combustible materials",
    "Class 4.3": "Dangerous when wet materials",
    "Class 5 Oxidizer": "Substances that release oxygen and intensify combustion",
    "Class 5.1": "Oxidizing substances",
    "Class 5.2": "Organic peroxides",
    "Class 6.1 Toxic": "Toxic substances that can cause serious health effects",
    "Class 6.2 Infectious Substances": "Materials containing pathogens (e.g., medical waste, clinical samples)",
    "Class 7 Radioactive Material": "Materials that emit ionizing radiation",
    "Class 8 Corrosive": "Substances that destroy living tissue or metals",
    "Class 9 Miscellaneous": "Miscellaneous hazardous materials (e.g., lithium batteries, dry ice)",
}

VALID_COMPLIANCE_DRIVERS = {
    "EPA NPDES": "National Pollutant Discharge Elimination System - regulates water pollution by controlling wastewater discharges.",
    "RCRA Corrective Action": "U.S. EPA program requiring cleanup of hazardous waste contamination at RCRA-regulated facilities.",
    "NSR/BACT": "New Source Review / Best Available Control Technology - air permitting requirements for new or modified sources of air pollution.",
    "WA Ecology Permits": "Environmental permits issued by the Washington State Department of Ecology for air, water, and waste compliance.",
    "IDEM Permits": "Indiana Department of Environmental Management - state-level environmental permits and regulations.",
    "EPA Programs": "General reference to U.S. EPA environmental compliance programs (air, water, waste, etc.).",
    "OSHA PSM": "Process Safety Management - OSHA standard for managing hazards associated with processes using highly hazardous chemicals.",
    "RMP": "Risk Management Plan - EPA requirement for facilities with certain hazardous chemicals to prevent chemical accidents.",
    "EPA Air Permits": "Permits regulating emissions of air pollutants under the Clean Air Act.",
    "Title V": "Major source air permit under the Clean Air Act for facilities with significant air emissions.",
    "OSHA General Industry": "OSHA standards that apply to most workplaces, covering hazard communication, PPE, emergency plans, etc.",
    "Local Fire Code": "Local fire department regulations for fire safety, hazardous materials storage, and emergency response.",
    "Local Permits": "City or county-level permits for operations, often including fire, zoning, or environmental requirements.",
    "Food Plant OSHA/EPA": "OSHA and EPA regulations specific to food manufacturing facilities, including sanitation and safety.",
    "DOE Decarbonization Upgrades": "U.S. Department of Energy programs supporting energy efficiency and emissions reduction at industrial sites.",
    "Consent Order / DEQ": "Legal agreement with a state Department of Environmental Quality (DEQ) or EPA to address environmental violations.",
    "EPA/State Air & Water Permits": "Permits regulating emissions to air and discharges to water, issued by EPA or state agencies.",
    "PHMSA Tank Car Facility Requirements": "U.S. DOT regulations for facilities that manufacture, inspect, or repair rail tank cars carrying hazardous materials.",
    "RCRA Generator": "Facilities that generate hazardous waste must comply with Resource Conservation and Recovery Act (RCRA) rules.",
    "CCME / Provincial EHS": "Canadian Council of Ministers of the Environment and provincial Environmental Health & Safety regulations.",
    "RCRA-Equivalent (Canada)": "Canadian hazardous waste regulations that are equivalent to U.S. RCRA standards.",
    "Transport Canada Regs": "Canadian federal regulations for transportation of dangerous goods (TDG), similar to U.S. DOT rules.",
    "DOT (49 CFR)": "U.S. Department of Transportation regulations for hazardous materials transport (Title 49 of the Code of Federal Regulations).",
    "ISO 9001 / 13485": "International standards for quality management systems (9001) and medical devices (13485).",
    "FDA cGMP": "U.S. Food and Drug Administration's Current Good Manufacturing Practices for food, drugs, and medical devices.",
    "DEA Controls": "U.S. Drug Enforcement Administration regulations for handling controlled substances.",
    "NSF": "National Sanitation Foundation - standards for food safety and sanitation.",
    "State WARN Processes": "Worker Adjustment and Retraining Notification - state-level requirements for advance notice of plant closures or layoffs.",
}

VALID_PRODUCT_CATEGORIES = {
    "Adhesives & Sealants": "Industrial glues, bonding agents, and caulks",
    "Aerospace Fluids & Sealants": "Hydraulic fluids, de-icing agents, and specialty sealants for aircraft",
    "Agricultural Chemicals": "Fertilizers, pesticides, herbicides, and other crop protection products",
    "Agricultural Inputs": "Seeds, soil amendments, and micronutrients",
    "Ammunition & Energetics": "Explosives, propellants, and related materials for defense and aerospace",
    "Automotive Parts & Fluids": "OEM and aftermarket parts, brake fluids, coolants, and maintenance products",
    "Aviation Fluids & Components": "Jet fuel additives, de-icing fluids, and aircraft maintenance chemicals",
    "Batteries & Energy Storage": "Lithium-ion batteries, battery packs, and related energy storage components",
    "Battery Components & Electrolytes": "Battery-grade chemicals and materials for energy storage",
    "Beverage Ingredients": "Syrups, carbonation agents, and preservatives",
    "Biotech & Diagnostics": "Reagents, kits, and consumables for life sciences and diagnostics",
    "Biotech & Genomics": "DNA/RNA kits, enzymes, and life sciences reagents",
    "Cleaning & Sanitation": "Industrial and institutional cleaning agents, disinfectants, and sanitizers",
    "Cold Chain Logistics Products": "Temperature-sensitive packaging, dry ice, and insulated containers",
    "Cold Chain Packaging": "Insulated containers, phase change materials, and dry ice",
    "Cold Chain Products": "Temperature-sensitive goods requiring specialized packaging and labeling",
    "Composites & Resins": "Thermoset and thermoplastic resins, epoxies, and composite materials",
    "Construction Materials": "Cement additives, sealants, insulation, and other building materials",
    "Consumer Packaged Goods": "Packaged household, personal care, and over-the-counter products",
    "Consumer Packaged Goods (CPG)": "Household, personal care, and over-the-counter products",
    "Cosmetics & Fragrances": "Regulated personal care products, essential oils, and fragrance compounds",
    "Education & Research Materials": "Scientific supplies for universities and research institutions",
    "Education & Research Supplies": "Lab kits, chemicals, and safety materials for universities and schools",
    "Electronics & Semiconductors": "Materials and components used in electronics manufacturing (e.g., etchants, photoresists)",
    "Electronics Manufacturing Materials": "Photoresists, etchants, and high-purity solvents for semiconductors",
    "Environmental Remediation Products": "Spill kits, absorbents, and neutralizers for hazmat cleanup",
    "Explosives & Pyrotechnics": "Regulated energetic materials used in mining, defense, or entertainment",
    "Fire Safety & Emergency Supplies": "Fire suppression agents, PPE, and emergency response kits",
    "Fluoropolymers": "Engineered plastics and elastomers with fluorine content",
    "Food Ingredients": "Additives, preservatives, and raw materials used in food and beverage manufacturing",
    "Food Packaging & Sanitation": "Cold-chain labels, food-safe containers, and sanitation chemicals",
    "Fragrances & Flavors": "Essential oils, aroma chemicals, and flavoring agents",
    "Fuel Additives & Performance Chemicals": "Octane boosters, detergents, and stabilizers for fuels",
    "Government & Defense Materials": "Specialized materials for military, defense, and public safety applications",
    "Industrial Gases": "Bulk gases like oxygen, nitrogen, argon, and specialty blends",
    "Industrial Intermediates": "Base chemicals used in the production of other materials (e.g., solvents, acids, alcohols)",
    "Institutional & Janitorial Supplies": "Cleaning agents, degreasers, and facility maintenance chemicals",
    "Isotopes & Radiochemicals": "Radioactive materials used in research, diagnostics, or energy",
    "Janitorial & Maintenance Supplies": "Cleaning chemicals, absorbents, and facility maintenance products",
    "Laboratory Chemicals & Reagents": "Analytical-grade chemicals, buffers, and lab-use substances",
    "Laboratory Supplies & Reagents": "Analytical chemicals, lab kits, and consumables",
    "Lubricants": "Oils, greases, and specialty fluids for industrial and automotive use",
    "Marine & Port Operations": "Fuel, lubricants, and hazmat packaging for maritime shipping and terminals",
    "Medical Devices": "Regulated medical equipment and diagnostic devices",
    "Membranes (Nafion)": "Ion-exchange membranes used in chemical processing and energy applications",
    "Mining & Drilling Fluids": "Chemicals and materials used in oil and gas extraction and mining operations",
    "Mining & Metals": "Extracted ores, concentrates, and processing chemicals",
    "Nutraceuticals & Supplements": "Dietary supplements, vitamins, and functional food ingredients",
    "Oilfield Chemicals": "Drilling fluids, corrosion inhibitors, and production chemicals",
    "Oilfield Services & Equipment": "Frac tanks, drilling tools, and chemical injection systems",
    "Other": "Miscellaneous or uncategorized product types",
    "Packaging & Crating Materials": "Custom packaging, hazmat containers, and crating solutions",
    "Paints, Coatings & Adhesives": "Solvent- or water-based coatings, sealants, and adhesives",
    "Paints, Inks & Dyes": "Industrial coatings, printing inks, and textile dyes",
    "Personal Care & Hygiene Products": "Soaps, sanitizers, cosmetics, and hygiene-related chemicals",
    "Pharmaceuticals": "Active pharmaceutical ingredients (APIs), excipients, and finished drug products",
    "Plastics & Packaging": "Raw plastic materials, films, containers, and packaging components",
    "Rail & Tank Car Equipment": "Railcar components, tank car linings, and hazmat placards",
    "Refined Products": "Fuels and derivatives from petroleum refining (e.g., gasoline, diesel, jet fuel)",
    "Refrigerants": "Gases used in cooling systems, including HFCs, HFOs, and natural refrigerants",
    "Retail & Consumer Electronics": "Packaged electronics, batteries, and accessories",
    "Retail & E-Commerce Packaging": "Packaging, labeling, and shipping materials for retail and online fulfillment",
    "Semiconductor Chemicals": "Etchants, photoresists, and ultra-pure chemicals for chip manufacturing",
    "Specialty Gases": "High-purity gases used in electronics, medical, or industrial applications",
    "Specialty Metals & Alloys": "High-performance metals used in aerospace, defense, and electronics",
    "Telecom & Data Infrastructure": "Cables, batteries, and network hardware",
    "Telecom & Electronics Hardware": "Cables, batteries, and components for telecom and data infrastructure",
    "Textiles & Fibers": "Synthetic fibers, dyes, and textile treatment chemicals",
    "Titanium Dioxide (Ti-Pure)": "White pigment used in coatings, plastics, and other products",
    "Transportation Equipment": "Railcars, containers, and other hazmat transport assets",
    "Veterinary & Animal Health": "Pharmaceuticals and supplies for animal care and livestock",
    "Waste & Hazardous Materials": "Waste streams including hazardous waste, regulated medical waste, and industrial byproducts",
    "Water & Wastewater Treatment": "Coagulants, flocculants, and disinfection chemicals",
    "Water Treatment Chemicals": "Corrosion inhibitors, biocides, and pH adjusters used in industrial water systems",
}

COLUMN_CONTEXT: Dict[str, Dict[str, str]] = {
    "Family Name": {
        "description": "Corporate parent or customer group name.",
        "expected_values": "Company name (e.g., BP, Chemours, Unilever).",
        "relevance_for_sellers": "Groups sites by account, supports cross-sell and enterprise alignment.",
        "extraction_guidance": (
            "Use the corporate parent/customer group name. If not explicitly stated, "
            "use the company name provided."
        ),
    },
    "Site Name": {
        "description": "Specific facility or location name.",
        "expected_values": "Facility name (e.g., Cherry Point Refinery, Fayetteville Works).",
        "relevance_for_sellers": "Identifies the exact site for outreach and opportunity targeting.",
        "extraction_guidance": (
            "Look for the official facility/site name in sources (company locations pages, "
            "filings, press releases, regulatory pages)."
        ),
    },
    "Site City/Location": {
        "description": "City and state/province where the site is located.",
        "expected_values": "City, State (e.g., Blaine, WA).",
        "relevance_for_sellers": "Territory planning and regional sales assignments.",
        "extraction_guidance": (
            "Extract city + state/province for the target site. If only address is present, "
            "derive city/state from it."
        ),
    },
    "Site Type": {
        "description": "Type of facility.",
        "expected_values": "Manufacturing Plant, Distribution Center, Corporate Office, etc.",
        "relevance_for_sellers": "Prioritize high-opportunity sites (plants) over low-opportunity sites (offices).",
        "extraction_guidance": (
            "Classify into one of the Allowed Site Types based on described operations "
            "(plant/DC/office/lab/etc.)."
        ),
    },
    "Location & Address": {
        "description": "Full street address of the site.",
        "expected_values": "Street address, city, state, ZIP.",
        "relevance_for_sellers": "Logistics, mapping with ship-to-location data, and CRM updates.",
        "extraction_guidance": "Provide full street address if explicitly present. Do not guess; otherwise Unknown.",
    },
    "Phone Number": {
        "description": "Main phone number for the site.",
        "expected_values": "Area code and number.",
        "relevance_for_sellers": "Contact verification or CRM enrichment.",
        "extraction_guidance": (
            "Extract a site phone number if explicitly shown for that facility/location; "
            "otherwise Unknown."
        ),
    },
    "Hazmat-Handled Products / Products Manufactured at Site": {
        "description": "What the site makes or handles (hazmat-related).",
        "expected_values": (
            "Product types (e.g., Fluoropolymers, Refined Petroleum, "
            "Ice Cream with Ammonia Refrigeration)."
        ),
        "relevance_for_sellers": (
            "Indicates likely hazmat needs and relevant products (labels, packaging, signage, etc.)."
        ),
        "extraction_guidance": (
            "Summarize products manufactured/handled at the site (especially hazmat-related). "
            "Use Allowed Product Categories when possible; otherwise concise free-text."
        ),
    },
    "Estimated Site Size": {
        "description": "Physical size of the facility.",
        "expected_values": "Acres or square footage.",
        "relevance_for_sellers": "Proxy for scale of operations; larger sites may have more complex needs.",
        "extraction_guidance": (
            "Only provide if a source states acres/sqft or an explicit estimate; otherwise Unknown."
        ),
    },
    "Estimated # of Employees at Site": {
        "description": "Number of employees at the facility.",
        "expected_values": "Approximate headcount (e.g., ~800).",
        "relevance_for_sellers": "Indicates operational scale and potential product volume.",
        "extraction_guidance": (
            "Only provide site-level headcount if a source states it. Do not use company-wide "
            "headcount unless clearly site-specific; otherwise Unknown."
        ),
    },
    "Relevance for Hazmat and Why": {
        "description": "Narrative explanation of hazmat significance.",
        "expected_values": "Text summary of hazards, permits, or operations.",
        "relevance_for_sellers": (
            "Context for why the site is a good target for hazmat-related products."
        ),
        "extraction_guidance": (
            "Write 1-3 sentences tying the site's operations to hazmat relevance using evidence "
            "(chemicals, fuels, ammonia refrigeration, permits, PSM/RMP mentions, etc.)."
        ),
    },
    "Primary Hazmat Categories Used": {
        "description": "General types of hazardous materials handled.",
        "expected_values": "Flammable liquids, corrosives, toxic gases, etc.",
        "relevance_for_sellers": (
            "Helps identify product categories to pitch (e.g., Class 3 labels for flammables)."
        ),
        "extraction_guidance": (
            "Map evidence to the Allowed Hazmat Categories list using meaning. "
            "If no clear evidence, Unknown."
        ),
    },
    "Hazmat Classes Handled": {
        "description": "Specific DOT hazard classes present.",
        "expected_values": "Class 3, Class 8, Class 6.1, etc.",
        "relevance_for_sellers": (
            "Enables precise targeting of labels/placards/packaging by hazard class."
        ),
        "extraction_guidance": (
            "Map evidence to Allowed Hazmat Classes (DOT classes). If only general hazards are known, "
            "leave Unknown."
        ),
    },
    "Compliance Drivers": {
        "description": "Key safety and environmental regulations at the site.",
        "expected_values": "OSHA PSM, EPA RMP, DOT 49 CFR, local fire code, etc.",
        "relevance_for_sellers": "Regulatory pressure that drives demand for compliance products.",
        "extraction_guidance": (
            "Select from Allowed Compliance Drivers only when evidence suggests applicability "
            "(PSM/RMP/DOT Hazmat/Fire Code/etc.). Otherwise Unknown."
        ),
    },
    "Research Confidence (0–1)": {
        "description": "Analyst confidence in the data.",
        "expected_values": "Numeric score from 0 (low) to 1 (high).",
        "relevance_for_sellers": "Prioritize high-confidence data for outreach/analysis.",
        "extraction_guidance": (
            "Base confidence on evidence quality: 0.9+ if supported by gov/SEC/company official "
            "sources; ~0.7 if reputable third-party corroboration; ~0.4 if weak/unclear; "
            "~0.1 if mostly Unknown."
        ),
    },
    "Sources (URLs)": {
        "description": "Links to public sources used to validate the data.",
        "expected_values": "URLs to EPA, company websites, news articles, etc.",
        "relevance_for_sellers": "Allows reps/analysts to verify and explore further.",
        "extraction_guidance": (
            "List the specific URLs from the provided search results that support the populated "
            "fields (max ~6)."
        ),
    },
    "LLM Summary (short)": {
        "description": "One-line summary of the site’s hazmat profile.",
        "expected_values": "Example: “High-hazard fluoropolymer site with strict controls”.",
        "relevance_for_sellers": "Quick insight for reps to understand risk profile and opportunity.",
        "extraction_guidance": (
            "Write one concise sentence summarizing hazmat profile and compliance pressure based "
            "on evidence. No speculation."
        ),
    },
}
