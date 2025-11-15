"""
SCVI Calculation Engine
Implements the complete Supply Chain Vitality Index formula with all 8 sub-metrics
"""

import math
from typing import Dict, List, Tuple

class SCVIEngine:
    """Core calculation engine for Supply Chain Vitality Index"""

    def __init__(self):
        # Industry benchmarks for MTTR (days)
        self.mttr_benchmarks = {
            'automotive': 14,
            'electronics': 21,
            'consumer_goods': 10,
            'industrial': 18,
            'pharmaceuticals': 30,
            'default': 20
        }

        # Regional definitions for geographic diversity
        self.regions = [
            'North America', 'Latin America', 'Europe', 'Middle East/Africa',
            'China', 'India', 'Southeast Asia', 'Japan/Korea'
        ]

    def calculate_scvi(self, supply_chain_data: Dict) -> Dict:
        """
        Calculate complete SCVI score

        Args:
            supply_chain_data: Dictionary containing supplier information

        Returns:
            Dictionary with SCVI score and component breakdowns
        """
        # Calculate three main components
        biodiversity_score = self.calculate_biodiversity(supply_chain_data)
        regenerative_score = self.calculate_regenerative_capacity(supply_chain_data)
        ecosystem_score = self.calculate_ecosystem_value(supply_chain_data)

        # Apply weights: 40% + 40% + 20%
        scvi = (biodiversity_score['total'] * 0.40 +
                regenerative_score['total'] * 0.40 +
                ecosystem_score['total'] * 0.20)

        return {
            'scvi': round(scvi, 1),
            'rating': self.get_rating(scvi),
            'biodiversity': biodiversity_score,
            'regenerative_capacity': regenerative_score,
            'ecosystem_value': ecosystem_score,
            'weighted_scores': {
                'biodiversity_weighted': round(biodiversity_score['total'] * 0.40, 1),
                'regenerative_weighted': round(regenerative_score['total'] * 0.40, 1),
                'ecosystem_weighted': round(ecosystem_score['total'] * 0.20, 1)
            }
        }

    def calculate_biodiversity(self, data: Dict) -> Dict:
        """
        Calculate Biodiversity component (40% of SCVI)
        Sub-metrics: Geographic (15pts), Ownership (15pts), Capability (10pts)
        """
        suppliers = data.get('suppliers', [])
        total_spend = data.get('total_spend', 0)

        # 1. Geographic Diversity (15 points)
        geographic_score = self._geographic_diversity(suppliers, total_spend)

        # 2. Ownership Diversity (15 points)
        ownership_score = self._ownership_diversity(suppliers, total_spend)

        # 3. Capability Diversity (10 points)
        capability_score = self._capability_diversity(data.get('critical_components', []))

        # Total out of 40 points
        total = (geographic_score * 40/15 +
                ownership_score * 40/15 +
                capability_score * 40/10)

        return {
            'total': round(total, 1),
            'geographic_diversity': round(geographic_score, 1),
            'ownership_diversity': round(ownership_score, 1),
            'capability_diversity': round(capability_score, 1)
        }

    def _geographic_diversity(self, suppliers: List[Dict], total_spend: float) -> float:
        """
        Calculate geographic diversity using HHI (Herfindahl-Hirschman Index)
        Formula: (1 - Geographic HHI) × 100 × 0.15
        Target: HHI < 0.20 (highly diversified), 4+ regions
        """
        if not suppliers or total_spend == 0:
            return 0

        # Calculate regional spend shares
        regional_spend = {}
        for supplier in suppliers:
            region = supplier.get('region', 'Unknown')
            spend = supplier.get('annual_spend', 0)
            regional_spend[region] = regional_spend.get(region, 0) + spend

        # Calculate HHI
        hhi = sum((spend / total_spend) ** 2 for spend in regional_spend.values())

        # Score: (1 - HHI) × 100 × 0.15
        score = (1 - hhi) * 100 * 0.15

        return max(0, min(15, score))  # Cap at 15 points

    def _ownership_diversity(self, suppliers: List[Dict], total_spend: float) -> float:
        """
        Calculate ownership diversity
        Formula: (% Diverse Spend) × Balance Factor × 0.15
        Balance Factor = 1 / (1 + Category HHI)
        Categories: MBE, WBE, VBE, LGBTBE, DOBE
        """
        if not suppliers or total_spend == 0:
            return 0

        # Calculate diverse spend by category
        category_spend = {}
        total_diverse_spend = 0

        for supplier in suppliers:
            spend = supplier.get('annual_spend', 0)
            certifications = supplier.get('diversity_certifications', [])

            if certifications:
                total_diverse_spend += spend
                for cert in certifications:
                    category_spend[cert] = category_spend.get(cert, 0) + spend

        if total_diverse_spend == 0:
            return 0

        # Calculate percentage of diverse spend
        diverse_pct = (total_diverse_spend / total_spend) * 100

        # Calculate balance factor (penalize concentration in one category)
        category_hhi = sum((spend / total_diverse_spend) ** 2
                          for spend in category_spend.values())
        balance_factor = 1 / (1 + category_hhi)

        # Score
        score = (diverse_pct / 100) * balance_factor * 15

        return max(0, min(15, score))  # Cap at 15 points

    def _capability_diversity(self, critical_components: List[Dict]) -> float:
        """
        Calculate capability diversity
        Formula: (% Critical Components with 3+ Suppliers) × 100 × 0.10
        Target: 80%+ coverage
        """
        if not critical_components:
            return 0

        covered_count = sum(1 for comp in critical_components
                          if comp.get('supplier_count', 0) >= 3)

        coverage_pct = covered_count / len(critical_components)

        score = coverage_pct * 10

        return max(0, min(10, score))  # Cap at 10 points

    def calculate_regenerative_capacity(self, data: Dict) -> Dict:
        """
        Calculate Regenerative Capacity (40% of SCVI)
        Sub-metrics: Recovery Speed (15pts), Adaptation Rate (15pts), Financial Health (10pts)
        """
        # 1. Recovery Speed (15 points)
        recovery_score = self._recovery_speed(
            data.get('mttr', 0),
            data.get('industry', 'default')
        )

        # 2. Adaptation Rate (15 points)
        adaptation_score = self._adaptation_rate(
            data.get('new_suppliers_annual', 0),
            data.get('total_suppliers', 1)
        )

        # 3. Supplier Financial Health (10 points)
        financial_score = self._supplier_financial_health(data.get('suppliers', []))

        # Total out of 40 points
        total = (recovery_score * 40/15 +
                adaptation_score * 40/15 +
                financial_score * 40/10)

        return {
            'total': round(total, 1),
            'recovery_speed': round(recovery_score, 1),
            'adaptation_rate': round(adaptation_score, 1),
            'supplier_financial_health': round(financial_score, 1)
        }

    def _recovery_speed(self, mttr: float, industry: str) -> float:
        """
        Calculate recovery speed score
        Formula: max(0, 100 - (Actual MTTR / Benchmark × 100)) × 0.15
        Target: <50% of benchmark
        """
        benchmark = self.mttr_benchmarks.get(industry, self.mttr_benchmarks['default'])

        if mttr == 0 or benchmark == 0:
            return 0

        ratio = (mttr / benchmark) * 100
        score = max(0, 100 - ratio) * 0.15

        return max(0, min(15, score))

    def _adaptation_rate(self, new_suppliers: int, total_suppliers: int) -> float:
        """
        Calculate adaptation rate
        Formula: (New Suppliers / Target) × 100 × 0.15
        Target: 10-15% annual refresh
        """
        if total_suppliers == 0:
            return 0

        refresh_rate = (new_suppliers / total_suppliers) * 100
        target = 12.5  # Midpoint of 10-15%

        score = (refresh_rate / target) * 15

        return max(0, min(15, score))

    def _supplier_financial_health(self, suppliers: List[Dict]) -> float:
        """
        Calculate average supplier financial health
        Health Index: Growth (40%), Credit (30%), Profitability (20%), Liquidity (10%)
        """
        if not suppliers:
            return 0

        health_scores = []
        for supplier in suppliers:
            financial = supplier.get('financial_metrics', {})

            # Calculate health index (0-100)
            growth_score = min(100, max(0, financial.get('growth_rate', 0) * 10))
            credit_score = self._credit_rating_to_score(financial.get('credit_rating', 'B'))
            profit_score = min(100, max(0, financial.get('profit_margin', 0) * 5))
            liquid_score = min(100, max(0, financial.get('liquidity_ratio', 1) * 50))

            health_index = (growth_score * 0.4 +
                          credit_score * 0.3 +
                          profit_score * 0.2 +
                          liquid_score * 0.1)

            health_scores.append(health_index)

        avg_health = sum(health_scores) / len(health_scores)

        # Scale to 10 points
        score = (avg_health / 100) * 10

        return max(0, min(10, score))

    def _credit_rating_to_score(self, rating: str) -> float:
        """Convert credit rating to 0-100 score"""
        rating_scores = {
            'AAA': 100, 'AA': 95, 'A': 85,
            'BBB': 75, 'BB': 60, 'B': 45,
            'CCC': 30, 'CC': 15, 'C': 5, 'D': 0
        }
        return rating_scores.get(rating, 50)

    def calculate_ecosystem_value(self, data: Dict) -> Dict:
        """
        Calculate Ecosystem Value (20% of SCVI)
        Sub-metrics: Economic Multiplier (8pts), Job Creation (8pts), Ecosystem Deepening (4pts)
        """
        # 1. Economic Multiplier (8 points)
        multiplier_score = self._economic_multiplier(data.get('economic_multiplier', 1.0))

        # 2. Job Creation & Quality (8 points)
        job_score = self._job_creation_quality(
            data.get('jobs_per_million', 0),
            data.get('wage_premium', 0)
        )

        # 3. Ecosystem Deepening (4 points)
        deepening_score = self._ecosystem_deepening(data.get('tier23_growth', 0))

        # Total out of 20 points
        total = (multiplier_score * 20/8 +
                job_score * 20/8 +
                deepening_score * 20/4)

        return {
            'total': round(total, 1),
            'economic_multiplier': round(multiplier_score, 1),
            'job_creation': round(job_score, 1),
            'ecosystem_deepening': round(deepening_score, 1)
        }

    def _economic_multiplier(self, multiplier: float) -> float:
        """
        Calculate economic multiplier score
        Formula: (Actual Multiplier / 1.8x) × 100 × 0.08
        Target: 1.8x in disadvantaged communities
        """
        target = 1.8
        score = (multiplier / target) * 8

        return max(0, min(8, score))

    def _job_creation_quality(self, jobs_per_million: float, wage_premium_pct: float) -> float:
        """
        Calculate job creation and quality score
        Formula: [(Jobs per $1M / 15) × 0.6 + (Wage / Local Median) × 0.4] × 0.08
        """
        job_target = 15
        wage_target = 20  # 20% premium

        job_component = (jobs_per_million / job_target) * 0.6
        wage_component = (wage_premium_pct / wage_target) * 0.4

        score = (job_component + wage_component) * 8

        return max(0, min(8, score))

    def _ecosystem_deepening(self, tier23_growth_pct: float) -> float:
        """
        Calculate ecosystem deepening score
        Formula: (Tier 2/3 Growth / 15%) × 100 × 0.04
        Target: 15%+ YoY growth
        """
        target = 15
        score = (tier23_growth_pct / target) * 4

        return max(0, min(4, score))

    def get_rating(self, scvi_score: float) -> Dict:
        """
        Convert SCVI score to rating category

        Returns:
            Dictionary with rating, interpretation, and color
        """
        if scvi_score >= 85:
            return {
                'rating': 'Industry Leader',
                'interpretation': 'Best-in-class resilience',
                'color': '#1B4D3E',  # Dark green
                'icon': '🏆'
            }
        elif scvi_score >= 75:
            return {
                'rating': 'Advanced',
                'interpretation': 'Strong resilience, room to optimize',
                'color': '#4A9B7F',  # Medium green
                'icon': '✓'
            }
        elif scvi_score >= 60:
            return {
                'rating': 'Developing',
                'interpretation': 'Foundation established',
                'color': '#90CAA8',  # Light green
                'icon': '→'
            }
        elif scvi_score >= 40:
            return {
                'rating': 'Vulnerable',
                'interpretation': 'High disruption risk',
                'color': '#F5A623',  # Orange
                'icon': '⚠'
            }
        else:
            return {
                'rating': 'Critical',
                'interpretation': 'Immediate action needed',
                'color': '#D0021B',  # Red
                'icon': '⚠'
            }

    def calculate_impact_delta(self, current_data: Dict, improved_data: Dict) -> Dict:
        """
        Calculate the impact of improvements on SCVI score

        Returns:
            Dictionary showing before/after comparison
        """
        current_scvi = self.calculate_scvi(current_data)
        improved_scvi = self.calculate_scvi(improved_data)

        return {
            'current_score': current_scvi['scvi'],
            'improved_score': improved_scvi['scvi'],
            'delta': round(improved_scvi['scvi'] - current_scvi['scvi'], 1),
            'percent_improvement': round(
                ((improved_scvi['scvi'] - current_scvi['scvi']) / current_scvi['scvi']) * 100, 1
            ),
            'current_rating': current_scvi['rating'],
            'improved_rating': improved_scvi['rating'],
            'component_improvements': {
                'biodiversity': round(
                    improved_scvi['biodiversity']['total'] - current_scvi['biodiversity']['total'], 1
                ),
                'regenerative': round(
                    improved_scvi['regenerative_capacity']['total'] -
                    current_scvi['regenerative_capacity']['total'], 1
                ),
                'ecosystem': round(
                    improved_scvi['ecosystem_value']['total'] -
                    current_scvi['ecosystem_value']['total'], 1
                )
            }
        }


# Example usage and testing
if __name__ == '__main__':
    engine = SCVIEngine()

    # Sample supply chain data
    sample_data = {
        'total_spend': 100000000,  # $100M
        'suppliers': [
            {
                'id': 'SUP001',
                'name': 'TechCorp China',
                'region': 'China',
                'annual_spend': 40000000,
                'diversity_certifications': [],
                'financial_metrics': {
                    'growth_rate': 5,
                    'credit_rating': 'BBB',
                    'profit_margin': 8,
                    'liquidity_ratio': 1.5
                }
            },
            {
                'id': 'SUP002',
                'name': 'InnovateMX (WBE)',
                'region': 'Latin America',
                'annual_spend': 15000000,
                'diversity_certifications': ['WBE'],
                'financial_metrics': {
                    'growth_rate': 12,
                    'credit_rating': 'A',
                    'profit_margin': 10,
                    'liquidity_ratio': 2.0
                }
            }
        ],
        'critical_components': [
            {'name': 'Semiconductors', 'supplier_count': 2},
            {'name': 'PCB Boards', 'supplier_count': 4},
            {'name': 'Displays', 'supplier_count': 3}
        ],
        'mttr': 28,  # days
        'industry': 'electronics',
        'new_suppliers_annual': 5,
        'total_suppliers': 50,
        'economic_multiplier': 1.77,
        'jobs_per_million': 16,
        'wage_premium': 25,  # 25% above local median
        'tier23_growth': 18  # 18% YoY growth
    }

    # Calculate SCVI
    result = engine.calculate_scvi(sample_data)

    print("=" * 60)
    print("SCVI CALCULATION RESULT")
    print("=" * 60)
    print(f"\nOverall SCVI Score: {result['scvi']}")
    print(f"Rating: {result['rating']['rating']} - {result['rating']['interpretation']}")
    print(f"\nComponent Breakdown:")
    print(f"  Biodiversity: {result['biodiversity']['total']}/100")
    print(f"    - Geographic: {result['biodiversity']['geographic_diversity']}")
    print(f"    - Ownership: {result['biodiversity']['ownership_diversity']}")
    print(f"    - Capability: {result['biodiversity']['capability_diversity']}")
    print(f"  Regenerative Capacity: {result['regenerative_capacity']['total']}/100")
    print(f"  Ecosystem Value: {result['ecosystem_value']['total']}/100")
    print(f"\nWeighted Contributions:")
    print(f"  Biodiversity (40%): {result['weighted_scores']['biodiversity_weighted']}")
    print(f"  Regenerative (40%): {result['weighted_scores']['regenerative_weighted']}")
    print(f"  Ecosystem (20%): {result['weighted_scores']['ecosystem_weighted']}")
    print("=" * 60)
