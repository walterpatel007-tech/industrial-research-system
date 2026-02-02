# Industrial Research Multi-Agent System
## Complete Python Backend + Streamlit Frontend Implementation

## 🚀 Quick Start

### 1. Setup Environment

```bash
# Create project directory
mkdir industrial-research-system
cd industrial-research-system

# Create backend directory
mkdir backend
mkdir data

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. File Structure

Create the following files in your project:

```
industrial-research-system/
├── app.py                          # Main Streamlit frontend (provided)
├── requirements.txt                 # Dependencies (provided)
├── backend/
│   ├── __init__.py                 # Package init (provided)
│   ├── agents.py                   # Agent definitions (provided)
│   ├── tasks.py                    # Task definitions (provided)
│   ├── crew.py                     # Crew orchestration (provided)
│   └── tools.py                    # Custom tools (provided)
├── data/
│   └── sample_companies.csv        # Sample data (provided)
└── README.md                       # This file
```

**Save each provided file with its correct name:**
- Save `backend-agents.py` as `backend/agents.py`
- Save `backend-tasks.py` as `backend/tasks.py`
- Save `backend-crew.py` as `backend/crew.py`
- Save `backend-tools.py` as `backend/tools.py`
- Save `backend-__init__.py` as `backend/__init__.py`
- Save `sample_companies.csv` to `data/sample_companies.csv`

### 4. Get Google Gemini API Key

1. Visit https://makersuite.google.com/app/apikey
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy your API key

### 5. Run the Application

```bash
streamlit run app.py
```

The app will open in your browser at `http://localhost:8501`

## 📋 Usage Instructions

### Step 1: Configure API Key
- Enter your Google Gemini API key in the sidebar
- The API key is required to use the AI agents

### Step 2: Upload Company CSV
- Prepare a CSV file with two columns:
  - **Company Name**: The name of the company
  - **Homepage URL**: The company's website
- Use the provided `data/sample_companies.csv` as a template
- Upload the CSV using the file uploader

### Step 3: Start Research
- Click the "🚀 Start Research" button
- Watch the agents work in real-time:
  - **Knowledge Seeding Agent**: Identifies subsidiaries and brands
  - **Search Agent**: Searches multiple databases for facilities
  - **Extraction Agent**: Extracts structured facility data
  - **Validation Agent**: Validates and scores confidence

### Step 4: View Results
- See real-time agent activity in the log panel
- Monitor metrics (companies processed, sites found, API calls)
- View agent status cards showing current activity
- Progress bar shows overall completion

### Step 5: Download Results
- Click "💾 Download Complete Results CSV"
- Get a comprehensive CSV with all facility data:
  - Family Name
  - Site Name & Location
  - Site Type
  - Address & Phone
  - Products Manufactured
  - Hazmat Categories & Classes
  - Compliance Drivers
  - Confidence Scores
  - Sources & Summary

## 🎯 Key Features

### Multi-Agent Architecture (CrewAI)
- **4 Specialized Agents**: Each with specific expertise and role
- **Sequential Processing**: Agents work in coordinated pipeline
- **Google Gemini Integration**: Powered by Gemini-1.5-Flash model
- **Context Sharing**: Agents build on each other's findings

### Real-Time Monitoring
- **Live Agent Status**: See which agent is currently active
- **Activity Logs**: Detailed logs of agent actions and findings
- **Progress Tracking**: Visual progress bar and metrics
- **Color-Coded Messages**: Info, success, warning, error states

### Professional UI (Streamlit)
- **Responsive Layout**: Two-column design with sidebar
- **Custom Styling**: Gradient headers, card layouts
- **Interactive Elements**: File upload, buttons, progress bars
- **Data Visualization**: Tables, metrics, status cards

### Comprehensive Data Output
- **15+ Data Fields**: Complete facility information
- **Confidence Scoring**: 0-1 scale based on source quality
- **Source Attribution**: URLs and references for verification
- **CSV Export**: Download results for further analysis

## 🔧 Technical Architecture

### Backend (CrewAI + LangChain)

**Agents (`backend/agents.py`)**
- `Knowledge Seeding Agent`: Corporate structure analysis
- `Search Agent`: Multi-source facility discovery
- `Extraction Agent`: Structured data extraction
- `Validation Agent`: Quality assurance and scoring

**Tasks (`backend/tasks.py`)**
- Phase 1: Subsidiary identification
- Phase 2: Facility search (EPA, SEC, logistics, sustainability)
- Phase 3: Data extraction (15+ fields per facility)
- Phase 4: Validation and confidence scoring

**Crew (`backend/crew.py`)**
- `IndustrialResearchCrew`: Main orchestrator
- Sequential process execution
- Progress callbacks for UI updates
- Result parsing and structuring

**Tools (`backend/tools.py`)**
- `WebSearchTool`: General web search
- `EPADatabaseTool`: EPA ECHO database search
- `SECFilingTool`: SEC 10-K filing analysis
- `DataExtractionTool`: Schema-based extraction
- `ConfidenceScoringTool`: Quality scoring

### Frontend (Streamlit)

**Main Components**
- Configuration sidebar (API key, CSV upload)
- Agent status dashboard
- Real-time activity log
- Metrics panel (companies, sites, API calls)
- Results table with download

**State Management**
- Session state for results, logs, metrics
- Real-time updates using `st.rerun()`
- Progress tracking and agent status updates

## 📊 Data Schema

The system extracts the following fields for each facility:

| Field | Description |
|-------|-------------|
| Family Name | Corporate parent company |
| Site Name | Specific facility name |
| Site City/Location | City, State |
| Site Type | Manufacturing Plant, Distribution Center, etc. |
| Location & Address | Full street address |
| Phone Number | Contact number |
| Products Manufactured | Hazmat products/operations |
| Estimated Site Size | Acres or square footage |
| Estimated Employees | Headcount |
| Hazmat Relevance | Why this site handles hazmat |
| Primary Hazmat Categories | Flammable Liquids, Corrosives, etc. |
| Hazmat Classes | DOT Class 3, Class 8, etc. |
| Compliance Drivers | OSHA PSM, EPA RMP, DOT 49 CFR |
| Confidence (0-1) | Data quality score |
| Sources | Reference URLs |
| Summary | One-sentence description |

## 🛠️ Customization

### Adding New Site Types
Edit `backend/crew.py` and add to `site_types` list:
```python
site_types = [
    "Manufacturing Plant",
    "Distribution Center",
    "Your New Type Here"
]
```

### Modifying Confidence Rubric
Edit `backend/tasks.py` in the validation task:
```python
- 1.0: Direct match in SEC 10-K or EPA database
- 0.9: Your custom high-confidence source
- 0.7: Corporate locations page
# etc.
```

### Changing LLM Model
Edit `backend/agents.py`:
```python
llm = ChatGoogleGenerativeAI(
    model="gemini-pro",  # or "gemini-1.5-pro"
    temperature=0.4
)
```

## 🔍 Troubleshooting

### "CrewAI not installed" Warning
The app will run in simplified mode if CrewAI isn't available. Install all dependencies:
```bash
pip install -r requirements.txt --upgrade
```

### API Key Errors
- Verify your API key is valid
- Check you have Gemini API enabled
- Ensure you're within rate limits (60 requests/minute for free tier)

### CSV Upload Issues
- Ensure CSV has headers: "Company Name" and "Homepage URL"
- Check for special characters in company names
- Verify file encoding is UTF-8

### Slow Performance
- Free Gemini API has rate limits
- Processing time: ~30-60 seconds per company
- Consider using fewer companies for testing

## 📚 Dependencies

- **streamlit**: Web interface framework
- **crewai**: Multi-agent orchestration
- **langchain**: LLM integration layer
- **langchain-google-genai**: Google Gemini connector
- **pandas**: Data manipulation
- **python-dotenv**: Environment management

## 🚧 Future Enhancements

- [ ] Real EPA ECHO API integration
- [ ] Real SEC EDGAR API integration
- [ ] Web scraping for company locations pages
- [ ] Database storage (SQLite/PostgreSQL)
- [ ] Authentication and user management
- [ ] Batch processing with queue
- [ ] Export to multiple formats (Excel, JSON)
- [ ] Advanced filtering and search
- [ ] Visualization dashboards (charts, maps)
- [ ] Scheduling and automation

## 📄 License

This is a demonstration system for industrial research automation.

## 🤝 Support

For issues or questions:
1. Check the troubleshooting section
2. Verify all files are correctly named and placed
3. Ensure all dependencies are installed
4. Check API key is valid and has quota

## 🎓 Learning Resources

- **CrewAI Documentation**: https://docs.crewai.com/
- **Streamlit Documentation**: https://docs.streamlit.io/
- **Gemini API Documentation**: https://ai.google.dev/docs
- **LangChain Documentation**: https://python.langchain.com/

---

**Built with ❤️ using CrewAI, Streamlit, and Google Gemini**
