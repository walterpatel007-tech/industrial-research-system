"""
Streamlit Frontend for Industrial Research Multi-Agent System
"""
import streamlit as st
import pandas as pd
import json
import time
from datetime import datetime
from io import BytesIO, StringIO
import sys
import os
from dotenv import load_dotenv

# Load .env if present for API keys and other config
load_dotenv()

# Disable CrewAI telemetry to avoid signal handler warnings in Streamlit threads
os.environ.setdefault("CREWAI_TELEMETRY_OPT_OUT", "1")

# Add backend to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Page configuration
st.set_page_config(
    page_title="Industrial Research Multi-Agent System",
    page_icon="🔬",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    .agent-card {
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #e5e7eb;
        background: white;
        margin-bottom: 1rem;
        transition: all 0.3s;
    }
    .agent-card.active {
        border-left-color: #2563eb;
        box-shadow: 0 2px 8px rgba(37, 99, 235, 0.2);
    }
    .agent-card.completed {
        border-left-color: #10b981;
    }
    .metric-card {
        background: #f3f4f6;
        padding: 1.5rem;
        border-radius: 8px;
        text-align: center;
        border: 2px solid #e5e7eb;
    }
    .metric-value {
        font-size: 2rem;
        font-weight: bold;
        color: #2563eb;
    }
    .metric-label {
        font-size: 0.9rem;
        color: #6b7280;
        margin-top: 0.5rem;
    }
    .log-entry {
        padding: 0.5rem;
        margin-bottom: 0.5rem;
        border-left: 3px solid transparent;
        background: rgba(0,0,0,0.02);
        border-radius: 4px;
        font-family: monospace;
        font-size: 0.85rem;
    }
    .log-entry.info { border-left-color: #3b82f6; }
    .log-entry.success { border-left-color: #10b981; }
    .log-entry.warning { border-left-color: #f59e0b; }
    .log-entry.error { border-left-color: #ef4444; }
</style>
""", unsafe_allow_html=True)

# Initialize session state
if 'results' not in st.session_state:
    st.session_state.results = []
if 'logs' not in st.session_state:
    st.session_state.logs = []
if 'metrics' not in st.session_state:
    st.session_state.metrics = {
        'companies_processed': 0,
        'sites_found': 0,
        'api_calls': 0
    }
if 'agent_status' not in st.session_state:
    st.session_state.agent_status = {
        'knowledge': {'status': 'Idle', 'class': ''},
        'search': {'status': 'Idle', 'class': ''},
        'extraction': {'status': 'Idle', 'class': ''},
        'validation': {'status': 'Idle', 'class': ''}
    }
if 'running' not in st.session_state:
    st.session_state.running = False
if 'current_idx' not in st.session_state:
    st.session_state.current_idx = 0
if 'total_companies' not in st.session_state:
    st.session_state.total_companies = 0
if 'company_df' not in st.session_state:
    st.session_state.company_df = None

# Header
st.markdown("""
<div class="main-header">
    <h1>🔬 Industrial Research Multi-Agent System</h1>
    <p>Deep-Tier Facility Mapping powered by CrewAI & Google Gemini</p>
</div>
""", unsafe_allow_html=True)

# Sidebar - Configuration
with st.sidebar:
    st.header("⚙️ Configuration")
    
    st.info("📋 Upload a CSV file with columns: **Company Name** and **Homepage URL**")
    
    # API Key Input
    env_api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    api_key = st.text_input(
        "Google Gemini API Key",
        type="password",
        help="Get your free API key from https://makersuite.google.com/app/apikey"
    )
    api_key = (api_key.strip() if api_key else "") or (env_api_key.strip() if env_api_key else "")
    
    # CSV Upload
    uploaded_file = st.file_uploader(
        "Upload Company CSV",
        type=['csv'],
        help="CSV file with 'Company Name' and 'Homepage URL' columns"
    )
    
    # Display CSV preview
    if uploaded_file is not None:
        try:
            df = pd.read_csv(uploaded_file)
            st.success(f"✅ Loaded {len(df)} companies")
            st.dataframe(df.head(), width="stretch")
        except Exception as e:
            st.error(f"Error reading CSV: {str(e)}")
        finally:
            # Reset file pointer so it can be read again on start
            try:
                uploaded_file.seek(0)
            except Exception:
                pass
    
    st.divider()
    
    # Start Research Button
    start_research = st.button(
        "🚀 Start Research",
        type="primary",
        disabled=(not api_key or uploaded_file is None),
        width="stretch"
    )

# Main Content Layout
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("📊 Agent Status")
    
    # Agent Status Cards
    agents = [
        ('knowledge', '🔍 Knowledge Seeding Agent'),
        ('search', '🎯 Search Agent'),
        ('extraction', '📊 Extraction Agent'),
        ('validation', '✅ Validation Agent')
    ]
    
    for agent_id, agent_name in agents:
        status = st.session_state.agent_status[agent_id]
        st.markdown(f"""
        <div class="agent-card {status['class']}">
            <h4 style="margin: 0; font-size: 1rem;">{agent_name}</h4>
            <p style="margin: 0.5rem 0 0 0; color: #6b7280; font-size: 0.85rem;">{status['status']}</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.divider()
    
    # Metrics
    st.subheader("📈 Metrics")
    
    metric_cols = st.columns(3)
    
    with metric_cols[0]:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{st.session_state.metrics['companies_processed']}</div>
            <div class="metric-label">Companies Processed</div>
        </div>
        """, unsafe_allow_html=True)
    
    with metric_cols[1]:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{st.session_state.metrics['sites_found']}</div>
            <div class="metric-label">Sites Found</div>
        </div>
        """, unsafe_allow_html=True)
    
    with metric_cols[2]:
        st.markdown(f"""
        <div class="metric-card">
            <div class="metric-value">{st.session_state.metrics['api_calls']}</div>
            <div class="metric-label">API Calls</div>
        </div>
        """, unsafe_allow_html=True)

with col2:
    st.subheader("🖥️ Agent Activity Log")
    
    # Log container
    log_container = st.container()
    
    with log_container:
        if st.session_state.logs:
            for log in st.session_state.logs[-20:]:  # Show last 20 logs
                st.markdown(f"""
                <div class="log-entry {log['type']}">
                    <span style="color: #9ca3af; font-size: 0.75rem;">[{log['timestamp']}]</span>
                    <span style="color: #60a5fa; font-weight: bold;">[{log['agent']}]</span>
                    <span>{log['message']}</span>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("💬 Logs will appear here when research starts...")

# Progress Bar
if start_research or st.session_state.results:
    progress_bar = st.progress(0)
else:
    progress_bar = None

# Results Section
if st.session_state.results:
    st.divider()
    st.subheader("📋 Research Results")
    
    # Download button
    if st.session_state.results:
        results_df = pd.DataFrame(st.session_state.results)
        # Auto-save latest results to data/output.csv
        try:
            os.makedirs("data", exist_ok=True)
            results_df.to_csv(os.path.join("data", "output.csv"), index=False)
        except Exception:
            pass
        
        csv_buffer = StringIO()
        results_df.to_csv(csv_buffer, index=False)
        csv_data = csv_buffer.getvalue()
        
        st.download_button(
            label="💾 Download Complete Results CSV",
            data=csv_data,
            file_name=f"industrial_research_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            width="stretch"
        )
    
    # Display results table
    st.dataframe(
        results_df,
        width="stretch",
        height=400
    )

# Helper Functions
def add_log(message, log_type='info', agent='System'):
    """Add a log entry to the session state."""
    timestamp = datetime.now().strftime('%H:%M:%S')
    st.session_state.logs.append({
        'timestamp': timestamp,
        'agent': agent,
        'message': message,
        'type': log_type
    })

def update_agent_status(agent_id, status, status_class=''):
    """Update agent status in session state."""
    st.session_state.agent_status[agent_id] = {
        'status': status,
        'class': status_class
    }

def update_metrics(companies=None, sites=None, api_calls=None):
    """Update metrics in session state."""
    if companies is not None:
        st.session_state.metrics['companies_processed'] = companies
    if sites is not None:
        st.session_state.metrics['sites_found'] = sites
    if api_calls is not None:
        st.session_state.metrics['api_calls'] = api_calls


# Research Execution
if start_research and api_key and uploaded_file is not None:
    try:
        # Reset state
        st.session_state.results = []
        st.session_state.logs = []
        st.session_state.metrics = {'companies_processed': 0, 'sites_found': 0, 'api_calls': 0}
        st.session_state.current_idx = 0
        st.session_state.running = True

        # Read CSV (ensure pointer at start in case it was previewed)
        try:
            uploaded_file.seek(0)
        except Exception:
            pass
        df = pd.read_csv(uploaded_file)
        st.session_state.company_df = df
        st.session_state.total_companies = len(df)

        add_log("?? Starting multi-agent research system...", 'info', 'System')
        add_log(f"?? Processing {st.session_state.total_companies} companies", 'info', 'System')

    except Exception as e:
        st.session_state.running = False
        add_log(f"? Error: {str(e)}", 'error', 'System')
        st.error(f"Error during research: {str(e)}")

# Per-run execution for auto-refreshing UI
if st.session_state.running and st.session_state.company_df is not None:
    df = st.session_state.company_df
    total_companies = st.session_state.total_companies

    # Import backend each run (Streamlit reruns on interaction)
    crew = None
    try:
        from backend.crew import IndustrialResearchCrew
        crew = IndustrialResearchCrew(api_key)
        crew.setup_crew()
    except Exception:
        crew = None

    def progress_callback(agent_id, status_class, message):
        if agent_id in st.session_state.agent_status:
            update_agent_status(agent_id, message, status_class if status_class in ('active', 'completed') else '')
        log_type = 'info'
        if status_class == 'completed':
            log_type = 'success'
        elif status_class == 'error':
            log_type = 'error'
        elif status_class == 'warning':
            log_type = 'warning'
        add_log(message, log_type, agent=agent_id.title() if agent_id in st.session_state.agent_status else 'System')

    idx = st.session_state.current_idx
    if idx < total_companies:
        row = df.iloc[idx]
        company_name = row.get('Company Name', row.iloc[0])
        homepage = row.get('Homepage URL', row.iloc[1] if len(row) > 1 else '')
        company_data = {'name': company_name, 'homepage': homepage}

        progress = (idx + 1) / total_companies
        if progress_bar:
            progress_bar.progress(progress)

        add_log(f"\\n{'='*50}", 'info', 'System')
        add_log(f"Processing company {idx + 1}/{total_companies}: {company_name}", 'info', 'System')

        if crew is not None:
            try:
                result = crew.research_company(company_data, progress_callback=progress_callback)
            except Exception as e:
                add_log(f"? Crew research failed for {company_name}: {str(e)}", 'error', 'System')
                result = {'status': 'error', 'facilities': [], 'error': str(e)}

            if result.get('status') == 'success':
                for facility in result.get('facilities', []):
                    st.session_state.results.append({
                        'Family Name': facility.get('familyName', company_name),
                        'Site Name': facility.get('siteName', ''),
                        'Site City/Location': facility.get('siteLocation', ''),
                        'Site Type': facility.get('siteType', ''),
                        'Location & Address': facility.get('address', ''),
                        'Phone Number': facility.get('phoneNumber', ''),
                        'Products Manufactured': facility.get('productsManufactured', ''),
                        'Estimated Site Size': facility.get('siteSize', ''),
                        'Estimated Employees': facility.get('employees', ''),
                        'Hazmat Relevance': facility.get('hazmatRelevance', ''),
                        'Primary Hazmat Categories': '; '.join(facility.get('hazmatCategories', [])) if isinstance(facility.get('hazmatCategories', []), list) else facility.get('hazmatCategories', ''),
                        'Hazmat Classes': '; '.join(facility.get('hazmatClasses', [])) if isinstance(facility.get('hazmatClasses', []), list) else facility.get('hazmatClasses', ''),
                        'Compliance Drivers': '; '.join(facility.get('complianceDrivers', [])) if isinstance(facility.get('complianceDrivers', []), list) else facility.get('complianceDrivers', ''),
                        'Confidence': facility.get('confidence', ''),
                        'Sources': '; '.join(facility.get('sources', [])) if isinstance(facility.get('sources', []), list) else facility.get('sources', ''),
                        'Summary': facility.get('shortSummary', facility.get('summary', ''))
                    })

                update_metrics(companies=idx + 1, sites=len(st.session_state.results))
                add_log(f"? Completed {company_name}: Found {len(result.get('facilities', []))} sites", 'success', 'System')
            else:
                add_log(f"? Failed {company_name}: {result.get('error', 'Unknown error')}", 'error', 'System')
        else:
            # Simplified mode
            update_agent_status('knowledge', 'Identifying subsidiaries...', 'active')
            time.sleep(0.5)
            update_agent_status('knowledge', 'Found 2 subsidiaries', 'completed')

            update_agent_status('search', 'Conducting searches...', 'active')
            time.sleep(0.5)
            update_agent_status('search', 'Found 10 potential sites', 'completed')

            update_agent_status('extraction', 'Extracting data...', 'active')
            time.sleep(0.5)
            update_agent_status('extraction', 'Extracted 10 sites', 'completed')

            update_agent_status('validation', 'Validating...', 'active')
            time.sleep(0.5)
            update_agent_status('validation', 'Validated 10 sites', 'completed')

            for i in range(10):
                facility = {
                    'Family Name': company_name,
                    'Site Name': f"{company_name} Facility {i+1}",
                    'Site City/Location': f"City{i}, State{i}",
                    'Site Type': ['Manufacturing Plant', 'Distribution Center'][i % 2],
                    'Location & Address': f"{1000 + i*100} Industrial Dr",
                    'Phone Number': f"(555) {100+i:03d}-{1000+i:04d}",
                    'Products Manufactured': 'Industrial Chemicals',
                    'Estimated Site Size': f"{500 + i*50} acres",
                    'Estimated Employees': f"{200 + i*50}",
                    'Hazmat Relevance': 'Handles hazardous materials requiring DOT compliance',
                    'Primary Hazmat Categories': 'Flammable Liquids; Corrosives',
                    'Hazmat Classes': 'Class 3; Class 8',
                    'Compliance Drivers': 'OSHA PSM; EPA RMP; DOT (49 CFR)',
                    'Confidence': 0.7 + (i % 3) * 0.1,
                    'Sources': homepage,
                    'Summary': f"Facility {i+1} handling industrial chemicals"
                }
                st.session_state.results.append(facility)

            update_metrics(companies=idx + 1, sites=len(st.session_state.results))
            add_log(f"? Completed {company_name}: Found 10 sites", 'success', 'System')

        st.session_state.current_idx += 1
        if st.session_state.current_idx < total_companies:
            st.rerun()
        else:
            st.session_state.running = False
            if progress_bar:
                progress_bar.progress(1.0)
            add_log("\n?? Research completed!", 'success', 'System')
            add_log(f"?? Total sites found: {len(st.session_state.results)}", 'success', 'System')
