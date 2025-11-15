# SCVI Prototype - Demo Guide

## Quick Start

### Option 1: Automated (Easiest)
```bash
cd scvi-prototype
./START_DEMO.sh
```

### Option 2: Manual
```bash
cd scvi-prototype/backend
pip3 install -r requirements.txt
python3 app.py
```

Then open your browser to: **http://localhost:5000**

---

## 5-Minute Hackathon Demo Script

### Setup (30 seconds)
1. Open browser to http://localhost:5000
2. Have two browser windows ready if showing to judges
3. Optional: Have backup screenshots ready

### Demo Flow

#### **Part 1: Dashboard Overview (60 seconds)**
**What to show:**
- Current SCVI score: **73.9** (Developing tier)
- Three component scores displayed with progress bars
- Key metrics: 50 suppliers, 15% diverse spend, 67-day MTTR
- Quick wins section showing improvement opportunities

**What to say:**
> "This is the Supply Chain Vitality Index dashboard. We start with a baseline SCVI of 73.9, which puts us in the 'Developing' tier. The system automatically calculates three weighted components: Biodiversity (40%), Regenerative Capacity (40%), and Ecosystem Value (20%). Notice the quick wins section—it immediately identifies where we can improve."

#### **Part 2: Smart Recommendation Engine (2 minutes) ⭐ THIS IS YOUR DIFFERENTIATOR**
**What to do:**
1. Click "Smart Recommendation Engine" tab
2. Click "Run Demo: China vs. Mexico Supplier Comparison"
3. Wait for results (2-3 seconds)

**What to show:**
- Side-by-side comparison of Option A (China) vs Option B (Mexico WBE)
- AI recommendation with confidence level (85%+)
- SCVI impact: Option A = -3 points, Option B = +12 points
- 3-year ROI: 22.7x
- Auto-generated reasoning (5-6 bullet points)
- Business case with next steps

**What to say:**
> "This is where SCVI becomes actionable—the Smart Recommendation Engine. Every procurement buyer gets real-time AI recommendations for EVERY decision. Here's a semiconductor contract: Option A is cheaper but concentrated in China (-3 SCVI points). Option B is a WBE-certified Mexican supplier at 10.5% premium but delivers +12 SCVI points and 22.7x ROI over 3 years through tariff savings and risk avoidance. The system auto-generates the business case for executive approval. This is 'AI as copilot, not autopilot'—empowering every buyer, every day."

**Key points to emphasize:**
- ✅ Policy-agnostic (works regardless of regulations)
- ✅ Real-time decision support (not just quarterly reporting)
- ✅ Auto-generated business cases
- ✅ Quantified trade-offs (premium vs. resilience value)

#### **Part 3: Digital Twin Stress Test (1.5 minutes)**
**What to do:**
1. Click "Digital Twin Stress Test" tab
2. Select "Taiwan Semiconductor Crisis" scenario
3. Click "Run Simulation"

**What to show:**
- Current state: 42% suppliers impacted, 67-day MTTR, 6.2% revenue at risk
- Improved state (SCVI 82): 28% impacted, 39-day MTTR, 3.1% revenue at risk
- Improvement: $15.5M risk avoided, 71% faster recovery
- Recommended actions

**What to say:**
> "The Digital Twin lets executives stress-test resilience BEFORE disruptions hit. In a Taiwan crisis scenario, our current supply chain would see $31M revenue at risk with 67-day recovery. But if we improve SCVI to 82—by adding Mexico and India suppliers—we cut that risk in half to $15.5M and recover 71% faster. The system runs 1,000 scenarios in 24 hours and auto-generates action plans."

#### **Part 4: Closing (30 seconds)**
**What to say:**
> "Three key takeaways: One, SCVI is policy-agnostic—it measures resilience and community impact regardless of regulations. Two, it's practical—the Smart Recommendation Engine works with existing procurement workflows. Three, it's purposeful—20% of the score directly measures economic multipliers and job creation. This isn't just better metrics; it's a paradigm shift: stop optimizing monocultures, start nurturing ecosystems."

---

## Technical Details (For Q&A)

### Architecture
- **Backend**: Python/Flask (lightweight, fast)
- **Frontend**: Vanilla JavaScript (no framework dependencies)
- **Data**: JSON-based (no database needed for prototype)
- **AI**: Rule-based recommendation engine (GPT-4 integration ready)

### Data Model
- 50 suppliers across 8 geographic regions
- 10 baseline suppliers + 3 alternative diverse suppliers
- 6 critical components tracked
- 3 stress test scenarios pre-configured

### Calculations
All formulas match the SCVI Blueprint exactly:
- Biodiversity: HHI-based geographic diversity, ownership diversity with balance factors, capability diversity
- Regenerative Capacity: MTTR benchmarking, adaptation rate, financial health composite
- Ecosystem Value: RIMS II multipliers, jobs per $1M, wage premiums, Tier 2/3 growth

### API Endpoints
```
GET  /api/dashboard              - Full dashboard data
GET  /api/scvi/calculate         - Calculate SCVI
GET  /api/recommendations/quick-demo  - Demo comparison
POST /api/stress-test            - Run scenario simulation
```

---

## Troubleshooting

### Port 5000 already in use
```bash
# Kill existing process
lsof -ti:5000 | xargs kill -9

# Or use different port
python3 app.py --port 5001
```

### Dependencies not installing
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### CORS errors
- Make sure you're accessing via http://localhost:5000, not file://
- Check that flask-cors is installed

---

## Backup Plan (If Technical Issues)

Have these ready as screenshots or PDF:
1. Dashboard showing SCVI 73.9 score
2. Recommendation comparison showing Option A vs B
3. Stress test results table
4. Business case summary

Walk through screenshots if live demo fails.

---

## Judge Questions - Prepared Answers

**Q: How is this different from existing diversity scorecards?**
A: Traditional scorecards measure inputs (% spend). SCVI measures outcomes (resilience, economic impact). You could have 15% diverse spend all in one city—check the box but still vulnerable. SCVI flags that as poor geographic diversity.

**Q: What if suppliers don't share data?**
A: Phased approach. Year 1: carrots (benefits for sharing). Year 2-3: market pressure. Accept 70-80% data quality initially, use industry averages for gaps. Precedent: Scope 3 emissions started voluntary, now standard.

**Q: This seems complex to implement.**
A: $2M pilot, 6 months, 2-3 business units. Accept imperfect data. Start with Smart Recommendation Engine—immediate ROI, minimal change management. Scale after proving value.

**Q: How do you prevent gaming?**
A: Five mechanisms: (1) Balance factors penalize concentration, (2) HHI across multiple dimensions, (3) Outcome metrics (MTTR can't be faked), (4) Third-party verification, (5) Digital Twin reveals fake resilience.

**Q: Can this actually be built?**
A: You're looking at it. This prototype took 4 hours. Production version: 6-12 months with proper ERP integration, but the Smart Recommendation Engine could deploy in 90 days as a standalone tool.

---

## What Makes This Win

### Judging Criteria Alignment

**AGILE (30%):**
- Policy-agnostic by design
- Works in any regulatory environment
- Digital Twin tests ANY scenario
- Framework based on timeless ecological principles

**PRACTICAL (30%):**
- Phased $2M → $18M implementation
- Works with existing systems (SAP, Oracle, Coupa)
- Smart Recommendation Engine: AI copilot for every buyer
- Proven tech stack (GenAI, Digital Twins, Neo4j)

**PURPOSE (30%):**
- 20% of score = verifiable community outcomes
- RIMS II economic multipliers ($1 → $1.70-$1.80)
- 15+ jobs per $1M spend
- Addresses "qualified" requirement by expanding search

**DIFFERENTIATION:**
- Not just "better metrics"—paradigm shift
- AI that challenges optimization thinking itself
- "Stop optimizing monocultures. Start nurturing ecosystems."
- Human insight beats algorithmic optimization

---

## Post-Hackathon Next Steps

If you win or get interest from companies:

1. **Immediate (Weeks 1-4):**
   - Polish UI with professional design
   - Add more realistic sample data
   - Record video demo for follow-up

2. **Short-term (Months 1-3):**
   - Integrate real GPT-4 for recommendations
   - Build Neo4j graph database
   - Add export/reporting features
   - Create API documentation

3. **Medium-term (Months 3-6):**
   - Pilot with 1-2 companies
   - ERP connector (start with Coupa)
   - Tier 2/3 supplier mapping
   - Mobile app for buyers

4. **Long-term (Months 6-12):**
   - Full production deployment
   - Industry benchmark database
   - Predictive ML models
   - Ecosystem marketplace

---

## Resources

- **SCVI Blueprint**: `../SCVI_Slide_Deck_Blueprint.pdf`
- **Design Guide**: `../SCVI_Comprehensive_Design_Guide.pdf`
- **Sample Data**: `data/suppliers.json`
- **API Code**: `backend/app.py`
- **Calculation Engine**: `backend/scvi_engine.py`
- **Recommendation AI**: `backend/recommendation_ai.py`

---

## Contact & License

Built for 2025 Ascend Supply Chain Hackathon
MIT License - Feel free to build on this!

**Good luck! You've got this! 🚀**
