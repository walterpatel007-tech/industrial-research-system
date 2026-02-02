# Industrial Research Multi-Agent System
# Backend + Frontend with CrewAI & Streamlit

## Installation Instructions

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run the application
streamlit run app.py
```

## Project Structure
```
industrial-research-system/
├── app.py                 # Streamlit frontend
├── backend/
│   ├── __init__.py
│   ├── agents.py         # CrewAI agents definition
│   ├── tasks.py          # Task definitions
│   ├── tools.py          # Custom tools
│   └── crew.py           # Crew orchestration
├── data/
│   └── sample_companies.csv
├── requirements.txt
└── README.md
```

## Features
- 4 specialized AI agents using CrewAI framework
- Real-time logging and progress tracking
- CSV upload and processing
- Google Gemini API integration
- Downloadable results
- Professional UI with Streamlit
