"""
SCVI Prototype Flask API
Backend server for the Supply Chain Vitality Index prototype
"""

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import json
import os

from scvi_engine import SCVIEngine
from recommendation_ai import SmartRecommendationEngine

app = Flask(__name__, static_folder='../frontend', static_url_path='')
CORS(app)  # Enable CORS for frontend access

# Initialize engines
scvi_engine = SCVIEngine()
recommendation_engine = SmartRecommendationEngine()

# Load data
DATA_DIR = os.path.join(os.path.dirname(__file__), '../data')

def load_json_file(filename):
    """Load JSON data file"""
    filepath = os.path.join(DATA_DIR, filename)
    with open(filepath, 'r') as f:
        return json.load(f)

# Load suppliers data on startup
try:
    suppliers_data = load_json_file('suppliers_realistic.json')
    print("✓ Loaded realistic supplier data")
except:
    # Fallback to original data
    suppliers_data = load_json_file('suppliers.json')
    print("✓ Loaded basic supplier data")


# ==================== ROUTES ====================

@app.route('/')
def index():
    """Serve the frontend"""
    return send_from_directory('../frontend', 'index.html')


@app.route('/api/health')
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'version': '1.0.0',
        'engines': {
            'scvi_engine': 'ready',
            'recommendation_engine': 'ready'
        }
    })


@app.route('/api/scvi/calculate', methods=['GET', 'POST'])
def calculate_scvi():
    """
    Calculate SCVI score for supply chain
    GET: Use baseline data
    POST: Use provided supply chain data
    """
    if request.method == 'POST':
        supply_chain_data = request.json
    else:
        supply_chain_data = suppliers_data['supply_chain_baseline']

    try:
        result = scvi_engine.calculate_scvi(supply_chain_data)
        return jsonify({
            'success': True,
            'data': result
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/scvi/baseline', methods=['GET'])
def get_baseline_scvi():
    """Get baseline supply chain data and SCVI calculation"""
    baseline_data = suppliers_data['supply_chain_baseline']
    scvi_result = scvi_engine.calculate_scvi(baseline_data)

    return jsonify({
        'success': True,
        'data': {
            'supply_chain': baseline_data,
            'scvi': scvi_result
        }
    })


@app.route('/api/suppliers', methods=['GET'])
def get_suppliers():
    """Get all suppliers in the baseline supply chain"""
    return jsonify({
        'success': True,
        'data': suppliers_data['supply_chain_baseline']['suppliers']
    })


@app.route('/api/suppliers/alternative', methods=['GET'])
def get_alternative_suppliers():
    """Get alternative supplier options"""
    return jsonify({
        'success': True,
        'data': suppliers_data['alternative_suppliers']
    })


@app.route('/api/recommendations/compare', methods=['POST'])
def compare_suppliers():
    """
    Compare two supplier options with AI recommendation

    Request body:
    {
        "decision_context": {
            "decision_name": "Widget Manufacturing Contract",
            "contract_value": 12000000,
            "duration_years": 3
        },
        "option_a": {...},  // Supplier data
        "option_b": {...}   // Supplier data
    }
    """
    data = request.json

    decision_context = data.get('decision_context', {})
    option_a = data.get('option_a')
    option_b = data.get('option_b')

    if not option_a or not option_b:
        return jsonify({
            'success': False,
            'error': 'Both option_a and option_b are required'
        }), 400

    try:
        # Use baseline supply chain for comparison
        current_chain = suppliers_data['supply_chain_baseline']

        result = recommendation_engine.compare_suppliers(
            decision_context,
            option_a,
            option_b,
            current_chain
        )

        return jsonify({
            'success': True,
            'data': result
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/recommendations/quick-demo', methods=['GET'])
def quick_demo_recommendation():
    """
    Quick demo of supplier comparison
    Uses pre-configured Option A (China) vs Option B (Mexico WBE)
    """
    baseline_chain = suppliers_data['supply_chain_baseline']
    alternative = suppliers_data['alternative_suppliers'][0]  # Monterrey Manufacturing

    # Create existing supplier data for comparison
    existing_china_supplier = {
        'id': 'SUP001',
        'name': 'TechComponents China Ltd',
        'region': 'China',
        'potential_annual_spend': 12000000,
        'products': ['Semiconductors', 'Microcontrollers'],
        'diversity_certifications': [],
        'tier': 1,
        'financial_metrics': {
            'growth_rate': 5,
            'credit_rating': 'BBB',
            'profit_margin': 7,
            'liquidity_ratio': 1.3
        },
        'performance': {
            'quality_score': 92,
            'on_time_delivery': 94,
            'mttr_days': 85
        },
        'pricing': {
            'quote_amount': 11400000,
            'premium_vs_current': 0,
            'tariff_savings_annual': 0
        },
        'impact_metrics': {
            'local_jobs_created': 45,
            'wage_premium_percent': 10,
            'economic_multiplier': 1.3,
            'tier2_suppliers_developed': 3
        },
        'scvi_impact': {
            'total_scvi_gain': -3  # Would decrease SCVI due to concentration
        }
    }

    decision_context = {
        'decision_name': 'Semiconductor Manufacturing Contract',
        'contract_value': 12000000,
        'duration_years': 3
    }

    try:
        result = recommendation_engine.compare_suppliers(
            decision_context,
            existing_china_supplier,
            alternative,
            baseline_chain
        )

        return jsonify({
            'success': True,
            'data': result
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/stress-test', methods=['POST'])
def run_stress_test():
    """
    Run digital twin stress test

    Request body:
    {
        "scenario": "taiwan_crisis",
        "current_scvi": 73.9
    }
    """
    data = request.json
    scenario_id = data.get('scenario')
    current_scvi = data.get('current_scvi', 73.9)

    # Find scenario
    scenario = next(
        (s for s in suppliers_data['stress_test_scenarios'] if s['id'] == scenario_id),
        None
    )

    if not scenario:
        return jsonify({
            'success': False,
            'error': f'Scenario not found: {scenario_id}'
        }), 404

    # Simulate improved SCVI scenario
    improved_scvi = 82  # Target after improvements

    # Calculate impact differential
    baseline_impact = {
        'scvi': current_scvi,
        'suppliers_impacted_percent': scenario.get('impact_percentage', 0),
        'mttr_days': scenario.get('baseline_mttr', 67),
        'revenue_at_risk_percent': scenario.get('baseline_revenue_at_risk', 6.2),
        'revenue_at_risk_amount': scenario.get('baseline_revenue_at_risk', 6.2) * 10000000  # $100M base
    }

    improved_impact = {
        'scvi': improved_scvi,
        'suppliers_impacted_percent': round(scenario.get('impact_percentage', 0) * 0.65, 1),  # 35% reduction
        'mttr_days': scenario.get('improved_mttr', 39),
        'revenue_at_risk_percent': scenario.get('improved_revenue_at_risk', 3.1),
        'revenue_at_risk_amount': scenario.get('improved_revenue_at_risk', 3.1) * 10000000
    }

    improvement = {
        'suppliers_impacted_reduction': round(
            baseline_impact['suppliers_impacted_percent'] - improved_impact['suppliers_impacted_percent'], 1
        ),
        'mttr_reduction_days': baseline_impact['mttr_days'] - improved_impact['mttr_days'],
        'mttr_reduction_percent': round(
            ((baseline_impact['mttr_days'] - improved_impact['mttr_days']) / baseline_impact['mttr_days']) * 100, 1
        ),
        'revenue_risk_reduction': baseline_impact['revenue_at_risk_amount'] - improved_impact['revenue_at_risk_amount'],
        'revenue_risk_reduction_percent': round(
            ((baseline_impact['revenue_at_risk_amount'] - improved_impact['revenue_at_risk_amount']) /
             baseline_impact['revenue_at_risk_amount']) * 100, 1
        )
    }

    result = {
        'scenario': scenario,
        'simulation_results': {
            'baseline': baseline_impact,
            'improved': improved_impact,
            'improvement': improvement
        },
        'recommendation': {
            'summary': f"Improving SCVI from {current_scvi} to {improved_scvi} would reduce revenue at risk by "
                      f"${improvement['revenue_risk_reduction']:,.0f} ({improvement['revenue_risk_reduction_percent']}%) "
                      f"and accelerate recovery by {improvement['mttr_reduction_days']} days "
                      f"({improvement['mttr_reduction_percent']}% faster).",
            'action_items': [
                "Add 2-3 suppliers in Mexico and India to reduce Asia-Pacific concentration",
                "Qualify backup semiconductor sources (target: 3 suppliers per critical component)",
                "Increase inventory buffer for high-risk components to 60 days",
                "Implement quarterly supply chain stress testing"
            ]
        }
    }

    return jsonify({
        'success': True,
        'data': result
    })


@app.route('/api/stress-test/scenarios', methods=['GET'])
def get_stress_test_scenarios():
    """Get available stress test scenarios"""
    return jsonify({
        'success': True,
        'data': suppliers_data['stress_test_scenarios']
    })


@app.route('/api/dashboard', methods=['GET'])
def get_dashboard_data():
    """
    Get complete dashboard data
    - Current SCVI score
    - Supplier network
    - Key metrics
    - Recommendations
    """
    baseline_data = suppliers_data['supply_chain_baseline']
    scvi_result = scvi_engine.calculate_scvi(baseline_data)

    # Calculate key metrics
    total_suppliers = len(baseline_data['suppliers'])
    diverse_suppliers = len([s for s in baseline_data['suppliers']
                            if s.get('diversity_certifications', [])])
    diverse_spend = sum(s['annual_spend'] for s in baseline_data['suppliers']
                       if s.get('diversity_certifications', []))
    total_spend = baseline_data['total_annual_spend']

    # Geographic distribution
    regional_distribution = {}
    for supplier in baseline_data['suppliers']:
        region = supplier['region']
        spend = supplier['annual_spend']
        if region not in regional_distribution:
            regional_distribution[region] = {'count': 0, 'spend': 0}
        regional_distribution[region]['count'] += 1
        regional_distribution[region]['spend'] += spend

    # Quick wins (areas for improvement)
    quick_wins = []
    if scvi_result['biodiversity']['geographic_diversity'] < 10:
        quick_wins.append({
            'area': 'Geographic Diversity',
            'current_score': scvi_result['biodiversity']['geographic_diversity'],
            'target_score': 12,
            'action': 'Add suppliers in 2+ new regions',
            'impact': '+5 SCVI points'
        })
    if scvi_result['biodiversity']['ownership_diversity'] < 12:
        quick_wins.append({
            'area': 'Ownership Diversity',
            'current_score': scvi_result['biodiversity']['ownership_diversity'],
            'target_score': 15,
            'action': 'Increase diverse spend to 25%',
            'impact': '+4 SCVI points'
        })

    dashboard_data = {
        'scvi': scvi_result,
        'metrics': {
            'total_suppliers': total_suppliers,
            'diverse_suppliers': diverse_suppliers,
            'diverse_spend_amount': diverse_spend,
            'diverse_spend_percent': round((diverse_spend / total_spend) * 100, 1),
            'total_annual_spend': total_spend,
            'mttr_days': baseline_data.get('current_mttr', 67),
            'economic_multiplier': baseline_data.get('economic_multiplier', 1.45)
        },
        'regional_distribution': regional_distribution,
        'quick_wins': quick_wins,
        'critical_components': baseline_data['critical_components']
    }

    return jsonify({
        'success': True,
        'data': dashboard_data
    })


# ==================== ERROR HANDLERS ====================

@app.errorhandler(404)
def not_found(error):
    return jsonify({
        'success': False,
        'error': 'Endpoint not found'
    }), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({
        'success': False,
        'error': 'Internal server error'
    }), 500


# ==================== MAIN ====================

if __name__ == '__main__':
    print("=" * 60)
    print("SCVI Prototype Backend Server")
    print("=" * 60)

    # Get port from environment variable (Render sets this) or default to 5000
    port = int(os.environ.get('PORT', 5000))
    print(f"Server starting on port {port}")

    print("\nAvailable endpoints:")
    print("  GET  /                              - Frontend dashboard")
    print("  GET  /api/health                    - Health check")
    print("  GET  /api/scvi/calculate            - Calculate SCVI (baseline)")
    print("  GET  /api/scvi/baseline             - Get baseline data + SCVI")
    print("  GET  /api/dashboard                 - Complete dashboard data")
    print("  GET  /api/suppliers                 - Get all suppliers")
    print("  GET  /api/suppliers/alternative     - Get alternative suppliers")
    print("  GET  /api/recommendations/quick-demo - Quick comparison demo")
    print("  POST /api/recommendations/compare   - Compare two suppliers")
    print("  POST /api/stress-test               - Run stress test")
    print("  GET  /api/stress-test/scenarios     - Get stress test scenarios")
    print("=" * 60)

    app.run(debug=False, host='0.0.0.0', port=port)
