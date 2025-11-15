# SCVI Prototype - Supply Chain Vitality Index

## Overview
Interactive prototype demonstrating the Supply Chain Vitality Index (SCVI) framework with AI-powered procurement recommendations.

## Key Features

### 1. SCVI Calculation Engine
- Real-time scoring across 3 components (Biodiversity, Regenerative Capacity, Ecosystem Value)
- 8 sub-metrics with industry benchmarks
- Score interpretation (0-100 scale)

### 2. Smart Recommendation Engine (AI-Powered)
- Side-by-side supplier comparisons
- SCVI impact analysis for each procurement decision
- Auto-generated business cases with ROI calculations
- Tariff savings estimates

### 3. Interactive Dashboard
- Supply chain network visualization (Neo4j-style graph)
- Color-coded supplier health (Green/Yellow/Red)
- Drill-down capability for individual suppliers
- Real-time SCVI score updates

### 4. Demo Scenarios
- **Scenario 1**: Choosing between concentrated vs. diverse supplier
- **Scenario 2**: Taiwan semiconductor crisis stress test
- **Scenario 3**: Geographic diversification impact

## Tech Stack
- **Backend**: Python 3.9+, Flask
- **Frontend**: HTML/CSS/JavaScript, D3.js for visualizations
- **AI**: OpenAI API (GPT-4) for recommendations
- **Data**: JSON-based sample data

## Quick Start

### Installation
```bash
cd scvi-prototype
pip install -r requirements.txt
```

### Running the Demo
```bash
# Start backend server
cd backend
python app.py

# Open frontend
# Navigate to http://localhost:5000
```

### Demo Flow (5 minutes)
1. **Dashboard View** (30s): Show overall SCVI score and supply chain network
2. **Supplier Comparison** (2min): Use Smart Recommendation Engine to compare suppliers
3. **Stress Test** (1.5min): Run "Taiwan Crisis" scenario in Digital Twin
4. **Impact Visualization** (1min): Show before/after SCVI improvements

## File Structure
```
scvi-prototype/
├── backend/
│   ├── app.py                 # Flask API server
│   ├── scvi_engine.py         # Core calculation engine
│   ├── recommendation_ai.py   # AI recommendation logic
│   └── requirements.txt
├── frontend/
│   ├── index.html            # Main dashboard
│   ├── app.js                # Frontend logic
│   └── styles.css            # Styling
├── data/
│   ├── suppliers.json        # Sample supplier data
│   ├── scenarios.json        # Stress test scenarios
│   └── benchmarks.json       # Industry benchmarks
└── README.md
```

## Sample Data
- 50 diverse suppliers across 8 geographic regions
- 5 diversity categories (MBE, WBE, VBE, LGBTBE, DOBE)
- Realistic financial metrics (credit ratings, growth rates)
- Pre-calculated SCVI components

## API Endpoints

### GET /api/scvi/calculate
Calculate SCVI score for current supply chain state

### POST /api/recommendations/compare
Compare two supplier options with AI analysis
```json
{
  "decision": "Widget Manufacturing Contract",
  "optionA": {"supplier_id": "SUP001", "price": 950000},
  "optionB": {"supplier_id": "SUP045", "price": 1050000}
}
```

### POST /api/stress-test
Run digital twin stress test
```json
{
  "scenario": "taiwan_crisis",
  "current_scvi": 73.9
}
```

## Notes for Hackathon Presentation
- **Demo takes 3-5 minutes** (perfect for 10-minute presentation)
- **Focus on Smart Recommendation Engine** - this is the differentiator
- **Have backup screenshots** in case of technical issues
- **Emphasize**: "Every procurement decision, every day" - AI copilot approach

## Future Enhancements (Post-Hackathon)
- Neo4j integration for real graph database
- ERP system connectors (SAP, Oracle, Coupa)
- Real-time supplier data feeds
- Machine learning for predictive alerts
- Mobile app for procurement buyers

## License
MIT License - Built for 2025 Ascend Supply Chain Hackathon
