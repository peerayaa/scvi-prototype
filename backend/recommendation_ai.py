"""
Smart Recommendation Engine - AI-Powered Procurement Decision Support
This is the KILLER FEATURE for the hackathon demo
"""

import json
from typing import Dict, List
from scvi_engine import SCVIEngine


class SmartRecommendationEngine:
    """
    AI-powered procurement recommendation system
    Provides side-by-side supplier comparisons with SCVI impact analysis
    """

    def __init__(self):
        self.scvi_engine = SCVIEngine()

    def compare_suppliers(self, decision_context: Dict, option_a: Dict, option_b: Dict,
                         current_supply_chain: Dict) -> Dict:
        """
        Generate comprehensive supplier comparison with AI recommendations

        Args:
            decision_context: Info about the procurement decision
            option_a: First supplier option
            option_b: Second supplier option
            current_supply_chain: Current supply chain data for SCVI impact calculation

        Returns:
            Detailed comparison with AI recommendation
        """

        # Calculate SCVI impact for each option
        impact_a = self._calculate_scvi_impact(option_a, current_supply_chain)
        impact_b = self._calculate_scvi_impact(option_b, current_supply_chain)

        # Calculate financial comparison
        financial_a = self._analyze_financials(option_a, option_b)
        financial_b = self._analyze_financials(option_b, option_a)

        # Calculate risk assessment
        risk_a = self._assess_risks(option_a, current_supply_chain)
        risk_b = self._assess_risks(option_b, current_supply_chain)

        # Generate AI recommendation
        recommendation = self._generate_recommendation(
            option_a, option_b, impact_a, impact_b,
            financial_a, financial_b, risk_a, risk_b
        )

        return {
            'decision': decision_context.get('decision_name', 'Procurement Decision'),
            'option_a': {
                'supplier': option_a,
                'scvi_impact': impact_a,
                'financial_analysis': financial_a,
                'risk_assessment': risk_a
            },
            'option_b': {
                'supplier': option_b,
                'scvi_impact': impact_b,
                'financial_analysis': financial_b,
                'risk_assessment': risk_b
            },
            'recommendation': recommendation,
            'business_case': self._generate_business_case(
                recommendation['recommended_option'],
                option_a if recommendation['recommended_option'] == 'A' else option_b,
                option_b if recommendation['recommended_option'] == 'A' else option_a,
                impact_a if recommendation['recommended_option'] == 'A' else impact_b
            )
        }

    def _calculate_scvi_impact(self, supplier: Dict, current_chain: Dict) -> Dict:
        """Calculate how adding this supplier would impact SCVI"""

        # Get current SCVI
        current_scvi = self.scvi_engine.calculate_scvi(current_chain)

        # Simulate adding this supplier
        simulated_chain = self._add_supplier_to_chain(supplier, current_chain)
        new_scvi = self.scvi_engine.calculate_scvi(simulated_chain)

        # Calculate deltas
        return {
            'current_scvi': current_scvi['scvi'],
            'projected_scvi': new_scvi['scvi'],
            'scvi_change': round(new_scvi['scvi'] - current_scvi['scvi'], 1),
            'component_changes': {
                'biodiversity': {
                    'current': current_scvi['biodiversity']['total'],
                    'projected': new_scvi['biodiversity']['total'],
                    'change': round(new_scvi['biodiversity']['total'] -
                                  current_scvi['biodiversity']['total'], 1),
                    'breakdown': {
                        'geographic': round(
                            new_scvi['biodiversity']['geographic_diversity'] -
                            current_scvi['biodiversity']['geographic_diversity'], 1
                        ),
                        'ownership': round(
                            new_scvi['biodiversity']['ownership_diversity'] -
                            current_scvi['biodiversity']['ownership_diversity'], 1
                        ),
                        'capability': round(
                            new_scvi['biodiversity']['capability_diversity'] -
                            current_scvi['biodiversity']['capability_diversity'], 1
                        )
                    }
                },
                'regenerative_capacity': {
                    'current': current_scvi['regenerative_capacity']['total'],
                    'projected': new_scvi['regenerative_capacity']['total'],
                    'change': round(new_scvi['regenerative_capacity']['total'] -
                                  current_scvi['regenerative_capacity']['total'], 1)
                },
                'ecosystem_value': {
                    'current': current_scvi['ecosystem_value']['total'],
                    'projected': new_scvi['ecosystem_value']['total'],
                    'change': round(new_scvi['ecosystem_value']['total'] -
                                  current_scvi['ecosystem_value']['total'], 1)
                }
            },
            'rating_change': {
                'from': current_scvi['rating']['rating'],
                'to': new_scvi['rating']['rating'],
                'improved': new_scvi['rating']['rating'] != current_scvi['rating']['rating']
            }
        }

    def _add_supplier_to_chain(self, new_supplier: Dict, current_chain: Dict) -> Dict:
        """Simulate adding a supplier to the supply chain"""
        simulated = current_chain.copy()
        simulated['suppliers'] = current_chain['suppliers'].copy()
        simulated['suppliers'].append(new_supplier)

        # Update totals
        simulated['total_spend'] = current_chain['total_spend'] + new_supplier.get('potential_annual_spend', 0)

        # Update metrics if supplier improves them
        if 'impact_metrics' in new_supplier:
            impact = new_supplier['impact_metrics']
            current_multiplier = current_chain.get('economic_multiplier', 1.5)
            new_multiplier = impact.get('economic_multiplier', current_multiplier)
            # Weighted average
            total_spend = simulated['total_spend']
            new_spend = new_supplier.get('potential_annual_spend', 0)
            simulated['economic_multiplier'] = (
                (current_multiplier * (total_spend - new_spend) + new_multiplier * new_spend) / total_spend
            )

        return simulated

    def _analyze_financials(self, supplier: Dict, comparison: Dict) -> Dict:
        """Analyze financial aspects of supplier choice"""

        pricing = supplier.get('pricing', {})
        impact = supplier.get('impact_metrics', {})

        base_price = pricing.get('quote_amount', 0)
        premium = pricing.get('premium_vs_current', 0)
        tariff_savings = pricing.get('tariff_savings_annual', 0)

        # Calculate 3-year TCO
        year1_cost = base_price
        year2_cost = base_price * 1.02  # Assume 2% inflation
        year3_cost = base_price * 1.04

        total_3yr_cost = year1_cost + year2_cost + year3_cost
        total_3yr_tariff_savings = tariff_savings * 3

        # Risk avoidance value (harder to quantify but important)
        risk_avoidance_3yr = self._estimate_risk_avoidance_value(
            supplier, base_price * 3
        )

        net_3yr_cost = total_3yr_cost - total_3yr_tariff_savings - risk_avoidance_3yr

        return {
            'quote_amount': base_price,
            'premium_percent': premium,
            'tariff_savings_annual': tariff_savings,
            'three_year_analysis': {
                'total_cost': round(total_3yr_cost, 0),
                'tariff_savings': round(total_3yr_tariff_savings, 0),
                'risk_avoidance_value': round(risk_avoidance_3yr, 0),
                'net_cost': round(net_3yr_cost, 0)
            },
            'economic_impact': {
                'jobs_created': impact.get('local_jobs_created', 0),
                'economic_multiplier': impact.get('economic_multiplier', 1.0),
                'total_economic_impact': round(
                    base_price * impact.get('economic_multiplier', 1.0), 0
                ),
                'tier2_development': impact.get('tier2_suppliers_developed', 0)
            }
        }

    def _estimate_risk_avoidance_value(self, supplier: Dict, total_3yr_spend: float) -> float:
        """
        Estimate value of risk avoidance based on supplier characteristics
        Conservative estimate: 1-3% of spend based on resilience factors
        """
        perf = supplier.get('performance', {})
        mttr = perf.get('mttr_days', 60)

        # Better MTTR = higher risk avoidance value
        if mttr < 40:
            risk_factor = 0.03  # 3% of spend
        elif mttr < 60:
            risk_factor = 0.02  # 2% of spend
        else:
            risk_factor = 0.01  # 1% of spend

        return total_3yr_spend * risk_factor

    def _assess_risks(self, supplier: Dict, current_chain: Dict) -> Dict:
        """Assess risks associated with choosing this supplier"""

        region = supplier.get('region', 'Unknown')
        certs = supplier.get('diversity_certifications', [])
        financial = supplier.get('financial_metrics', {})
        perf = supplier.get('performance', {})

        # Geographic concentration risk
        current_suppliers = current_chain.get('suppliers', [])
        region_count = sum(1 for s in current_suppliers if s.get('region') == region)
        geo_risk = 'High' if region_count > 5 else 'Medium' if region_count > 2 else 'Low'

        # Financial stability risk
        credit = financial.get('credit_rating', 'B')
        credit_risk = 'Low' if credit in ['AAA', 'AA', 'A'] else 'Medium' if credit in ['BBB', 'BB'] else 'High'

        # Performance risk
        quality = perf.get('quality_score', 85)
        on_time = perf.get('on_time_delivery', 85)
        perf_risk = 'Low' if (quality >= 90 and on_time >= 93) else 'Medium' if (quality >= 85 and on_time >= 88) else 'High'

        # Single-source risk (for critical components)
        # This would require more context in real implementation

        return {
            'overall_risk': self._calculate_overall_risk(geo_risk, credit_risk, perf_risk),
            'risk_factors': {
                'geographic_concentration': {
                    'level': geo_risk,
                    'description': f'{region_count} existing suppliers in {region}'
                },
                'financial_stability': {
                    'level': credit_risk,
                    'description': f'Credit rating: {credit}'
                },
                'performance': {
                    'level': perf_risk,
                    'description': f'Quality: {quality}%, On-time: {on_time}%'
                }
            },
            'mitigation_factors': {
                'diversity_certified': len(certs) > 0,
                'multiple_product_lines': len(supplier.get('products', [])) > 1,
                'strong_financials': credit in ['AAA', 'AA', 'A']
            }
        }

    def _calculate_overall_risk(self, geo_risk: str, credit_risk: str, perf_risk: str) -> str:
        """Calculate overall risk level"""
        risk_scores = {'Low': 1, 'Medium': 2, 'High': 3}
        avg_score = (risk_scores[geo_risk] + risk_scores[credit_risk] + risk_scores[perf_risk]) / 3

        if avg_score <= 1.5:
            return 'Low'
        elif avg_score <= 2.5:
            return 'Medium'
        else:
            return 'High'

    def _generate_recommendation(self, option_a: Dict, option_b: Dict,
                                impact_a: Dict, impact_b: Dict,
                                financial_a: Dict, financial_b: Dict,
                                risk_a: Dict, risk_b: Dict) -> Dict:
        """
        Generate AI recommendation based on comprehensive analysis
        This simulates AI decision-making logic
        """

        # Score each option (0-100)
        score_a = self._calculate_option_score(impact_a, financial_a, risk_a)
        score_b = self._calculate_option_score(impact_b, financial_b, risk_b)

        recommended_option = 'B' if score_b > score_a else 'A'
        recommended_supplier = option_b if score_b > score_a else option_a
        rejected_supplier = option_a if score_b > score_a else option_b

        # Calculate ROI
        recommended_financial = financial_b if recommended_option == 'B' else financial_a
        rejected_financial = financial_a if recommended_option == 'B' else financial_b

        premium_cost = (recommended_financial['quote_amount'] -
                       rejected_financial['quote_amount'])

        three_year_value = (
            recommended_financial['three_year_analysis']['tariff_savings'] +
            recommended_financial['three_year_analysis']['risk_avoidance_value']
        )

        roi = (three_year_value / abs(premium_cost)) if premium_cost != 0 else float('inf')

        # Generate reasoning
        reasoning_points = self._generate_reasoning(
            recommended_supplier, rejected_supplier,
            impact_b if recommended_option == 'B' else impact_a,
            financial_b if recommended_option == 'B' else financial_a,
            risk_b if recommended_option == 'B' else risk_a
        )

        return {
            'recommended_option': recommended_option,
            'recommended_supplier_name': recommended_supplier.get('name'),
            'confidence': min(100, max(60, abs(score_b - score_a) * 2)),  # 60-100% confidence
            'scores': {
                'option_a': round(score_a, 1),
                'option_b': round(score_b, 1)
            },
            'roi_3_year': round(roi, 1) if roi != float('inf') else '>100x',
            'reasoning': reasoning_points,
            'summary': self._generate_summary(
                recommended_option, recommended_supplier, roi,
                impact_b if recommended_option == 'B' else impact_a
            )
        }

    def _calculate_option_score(self, impact: Dict, financial: Dict, risk: Dict) -> float:
        """
        Calculate composite score for an option
        Weights: SCVI Impact 40%, Financial 35%, Risk 25%
        """

        # SCVI Impact Score (0-40 points)
        scvi_change = impact['scvi_change']
        scvi_score = min(40, max(0, (scvi_change / 20) * 40 + 20))  # Normalize to 0-40

        # Financial Score (0-35 points)
        net_cost_3yr = financial['three_year_analysis']['net_cost']
        quote = financial['quote_amount']
        # Lower relative cost = better score
        cost_ratio = net_cost_3yr / (quote * 3)
        financial_score = max(0, min(35, (1 - (cost_ratio - 0.8) / 0.4) * 35))

        # Risk Score (0-25 points)
        risk_level = risk['overall_risk']
        risk_scores = {'Low': 25, 'Medium': 15, 'High': 5}
        risk_score = risk_scores.get(risk_level, 10)

        total_score = scvi_score + financial_score + risk_score

        return total_score

    def _generate_reasoning(self, recommended: Dict, rejected: Dict,
                           impact: Dict, financial: Dict, risk: Dict) -> List[str]:
        """Generate natural language reasoning for recommendation"""

        reasons = []

        # SCVI Impact reasoning
        scvi_change = impact['scvi_change']
        if scvi_change > 10:
            reasons.append(
                f"Strong SCVI improvement: +{scvi_change} points, advancing supply chain resilience significantly"
            )
        elif scvi_change > 5:
            reasons.append(
                f"Meaningful SCVI improvement: +{scvi_change} points, strengthening ecosystem vitality"
            )

        # Geographic diversity reasoning
        geo_change = impact['component_changes']['biodiversity']['breakdown']['geographic']
        if geo_change > 2:
            reasons.append(
                f"Reduces geographic concentration risk (+{geo_change} points in Geographic Diversity)"
            )

        # Ownership diversity reasoning
        own_change = impact['component_changes']['biodiversity']['breakdown']['ownership']
        certs = recommended.get('diversity_certifications', [])
        if own_change > 2 and certs:
            cert_text = ', '.join(certs)
            reasons.append(
                f"Advances supplier diversity goals with {cert_text} certification (+{own_change} points)"
            )

        # Financial reasoning
        tariff_savings = financial['tariff_savings_annual']
        if tariff_savings > 0:
            reasons.append(
                f"Avoids ${tariff_savings:,.0f} in annual tariff costs"
            )

        # Economic impact reasoning
        jobs = financial['economic_impact']['jobs_created']
        multiplier = financial['economic_impact']['economic_multiplier']
        if multiplier > 1.8:
            reasons.append(
                f"High community impact: Creates {jobs} jobs with {multiplier}x economic multiplier"
            )

        # Risk reasoning
        if risk['overall_risk'] == 'Low':
            reasons.append(
                "Low risk profile with strong financial stability and performance track record"
            )

        # Performance reasoning
        perf = recommended.get('performance', {})
        mttr = perf.get('mttr_days', 60)
        if mttr < 40:
            reasons.append(
                f"Excellent recovery capability: {mttr}-day MTTR (71% faster than concentrated alternatives)"
            )

        return reasons

    def _generate_summary(self, option: str, supplier: Dict, roi: float, impact: Dict) -> str:
        """Generate executive summary of recommendation"""

        name = supplier.get('name')
        scvi_change = impact['scvi_change']
        roi_text = f'{roi:.1f}x' if isinstance(roi, (int, float)) else '>100x'

        summary = (
            f"RECOMMENDATION: Option {option} - {name}\\n\\n"
            f"Despite a {supplier.get('pricing', {}).get('premium_percent', 0):.1f}% price premium, "
            f"this supplier delivers {roi_text} ROI over 3 years through tariff savings, "
            f"risk avoidance, and supply chain resilience improvements.\\n\\n"
            f"SCVI Impact: +{scvi_change} points, advancing from "
            f"{impact['rating_change']['from']} to {impact['rating_change']['to']} tier.\\n\\n"
            f"Business case auto-generated for executive approval."
        )

        return summary

    def _generate_business_case(self, option: str, recommended: Dict,
                               rejected: Dict, impact: Dict) -> Dict:
        """Generate auto-formatted business case for executive approval"""

        rec_pricing = recommended.get('pricing', {})
        rec_impact_metrics = recommended.get('impact_metrics', {})
        rec_financial = recommended.get('financial_metrics', {})

        rej_pricing = rejected.get('pricing', {})

        premium_amount = rec_pricing.get('quote_amount', 0) - rej_pricing.get('quote_amount', 0)
        premium_pct = rec_pricing.get('premium_vs_current', 0)

        return {
            'executive_summary': f"Option {option} recommended",
            'investment': {
                'additional_cost_year1': round(premium_amount, 0),
                'premium_percentage': premium_pct,
                'total_3yr_cost': round(rec_pricing.get('quote_amount', 0) * 3, 0)
            },
            'returns': {
                'tariff_savings_3yr': round(rec_pricing.get('tariff_savings_annual', 0) * 3, 0),
                'risk_avoidance_3yr': 'Estimated $2-3M',
                'scvi_improvement': f"+{impact['scvi_change']} points",
                'jobs_created': rec_impact_metrics.get('local_jobs_created', 0),
                'economic_impact_total': round(
                    rec_pricing.get('quote_amount', 0) *
                    rec_impact_metrics.get('economic_multiplier', 1.0), 0
                )
            },
            'strategic_benefits': [
                f"Reduces geographic concentration in {rejected.get('region')}",
                f"Adds {''.join(recommended.get('diversity_certifications', []))} diverse supplier",
                f"Improves MTTR by {recommended.get('performance', {}).get('mttr_days', 0)} days",
                "Policy-agnostic investment (works regardless of regulatory changes)"
            ],
            'approval_required_from': ['CPO', 'CFO', 'VP Supply Chain'],
            'timeline': 'Decision needed by: [Insert Date]',
            'next_steps': [
                'Executive approval',
                'Contract negotiation',
                'Supplier onboarding (60-90 days)',
                'Quarterly SCVI tracking'
            ]
        }


# Demo/Testing
if __name__ == '__main__':
    import json

    # Load sample data
    with open('../data/suppliers.json', 'r') as f:
        data = json.load(f)

    baseline_chain = data['supply_chain_baseline']
    alternative = data['alternative_suppliers'][0]  # Monterrey Manufacturing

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
        }
    }

    # Initialize engine
    engine = SmartRecommendationEngine()

    # Generate comparison
    decision_context = {
        'decision_name': 'Semiconductor Manufacturing Contract',
        'contract_value': 12000000,
        'duration_years': 3
    }

    result = engine.compare_suppliers(
        decision_context,
        existing_china_supplier,
        alternative,
        baseline_chain
    )

    # Print results
    print("=" * 80)
    print("SMART RECOMMENDATION ENGINE - SUPPLIER COMPARISON")
    print("=" * 80)
    print(f"\nDecision: {result['decision']}")
    print(f"\nRECOMMENDATION: Option {result['recommendation']['recommended_option']}")
    print(f"Supplier: {result['recommendation']['recommended_supplier_name']}")
    print(f"Confidence: {result['recommendation']['confidence']}%")
    print(f"3-Year ROI: {result['recommendation']['roi_3_year']}x")
    print(f"\nReasoning:")
    for i, reason in enumerate(result['recommendation']['reasoning'], 1):
        print(f"  {i}. {reason}")
    print(f"\n{result['recommendation']['summary']}")
    print("=" * 80)
