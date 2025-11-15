// SCVI Prototype Frontend JavaScript
// Use relative URL to work with Flask serving
const API_BASE = '/api';

// State
let dashboardData = null;

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    initializeTabs();
    loadDashboard();
    setupEventListeners();
});

// Tab Navigation
function initializeTabs() {
    const tabBtns = document.querySelectorAll('.tab-btn');
    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const tabName = btn.dataset.tab;
            switchTab(tabName);
        });
    });
}

function switchTab(tabName) {
    // Update buttons
    document.querySelectorAll('.tab-btn').forEach(btn => {
        btn.classList.toggle('active', btn.dataset.tab === tabName);
    });

    // Update panes
    document.querySelectorAll('.tab-pane').forEach(pane => {
        pane.classList.toggle('active', pane.id === `${tabName}-tab`);
    });

    // Load network data if switching to network tab
    if (tabName === 'network' && dashboardData) {
        updateNetworkStats();
    }
}

// Event Listeners
function setupEventListeners() {
    document.getElementById('run-recommendation').addEventListener('click', runRecommendationDemo);
    document.getElementById('run-stress-test').addEventListener('click', runStressTest);
}

// Load Dashboard Data
async function loadDashboard() {
    try {
        console.log('Loading dashboard from:', `${API_BASE}/dashboard`);
        const response = await fetch(`${API_BASE}/dashboard`);

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }

        const result = await response.json();
        console.log('Dashboard data received:', result);

        if (result.success) {
            dashboardData = result.data;
            renderDashboard(dashboardData);
            console.log('Dashboard rendered successfully');
        } else {
            showError('Failed to load dashboard data: ' + (result.error || 'Unknown error'));
        }
    } catch (error) {
        console.error('Error loading dashboard:', error);
        showError('Error connecting to API: ' + error.message);
    }
}

// Render Dashboard
function renderDashboard(data) {
    // SCVI Score
    const scviScore = data.scvi.scvi;
    const rating = data.scvi.rating;

    document.querySelector('.score-number').textContent = scviScore.toFixed(1);
    document.querySelector('.score-rating').textContent = `${rating.rating} - ${rating.interpretation}`;

    // Apply color based on rating
    const scoreDisplay = document.querySelector('.score-display');
    scoreDisplay.style.backgroundColor = rating.color + '20';  // 20 = 20% opacity

    // Score Components
    renderScoreComponents(data.scvi);

    // Key Metrics
    renderMetrics(data.metrics);

    // Quick Wins
    renderQuickWins(data.quick_wins);
}

// Render Score Components
function renderScoreComponents(scvi) {
    const container = document.getElementById('score-components');
    container.innerHTML = '';

    const components = [
        {
            name: 'Biodiversity',
            score: scvi.biodiversity.total,
            max: 100,
            weight: '40%'
        },
        {
            name: 'Regenerative Capacity',
            score: scvi.regenerative_capacity.total,
            max: 100,
            weight: '40%'
        },
        {
            name: 'Ecosystem Value',
            score: scvi.ecosystem_value.total,
            max: 100,
            weight: '20%'
        }
    ];

    components.forEach(comp => {
        const percentage = (comp.score / comp.max) * 100;

        const html = `
            <div class="component-bar">
                <div class="component-header">
                    <span class="component-name">${comp.name} (${comp.weight})</span>
                    <span class="component-score">${comp.score.toFixed(1)}</span>
                </div>
                <div class="progress-bar">
                    <div class="progress-fill" style="width: ${percentage}%"></div>
                </div>
            </div>
        `;

        container.innerHTML += html;
    });
}

// Render Metrics
function renderMetrics(metrics) {
    const container = document.getElementById('metrics-grid');
    container.innerHTML = '';

    const metricsList = [
        { value: metrics.total_suppliers, label: 'Total Suppliers' },
        { value: metrics.diverse_suppliers, label: 'Diverse Suppliers' },
        { value: `${metrics.diverse_spend_percent}%`, label: 'Diverse Spend' },
        { value: `${metrics.mttr_days}d`, label: 'MTTR' },
        { value: `${metrics.economic_multiplier.toFixed(2)}x`, label: 'Economic Multiplier' }
    ];

    metricsList.forEach(metric => {
        const html = `
            <div class="metric-item">
                <div class="metric-value">${metric.value}</div>
                <div class="metric-label">${metric.label}</div>
            </div>
        `;
        container.innerHTML += html;
    });
}

// Render Quick Wins
function renderQuickWins(quickWins) {
    const container = document.getElementById('quick-wins');

    if (!quickWins || quickWins.length === 0) {
        container.innerHTML = '<p style="text-align: center; color: var(--medium-green);">No immediate opportunities - you\'re doing great!</p>';
        return;
    }

    container.innerHTML = '';

    quickWins.forEach(win => {
        const html = `
            <div class="quick-win-item">
                <div class="quick-win-area">${win.area}</div>
                <div class="quick-win-action">${win.action}</div>
                <div class="quick-win-impact">${win.impact}</div>
            </div>
        `;
        container.innerHTML += html;
    });
}

// Run Recommendation Demo
async function runRecommendationDemo() {
    console.log('Starting recommendation demo...');
    const button = document.getElementById('run-recommendation');
    const resultsContainer = document.getElementById('comparison-results');

    button.textContent = 'Running analysis...';
    button.disabled = true;

    try {
        console.log('Fetching from:', `${API_BASE}/recommendations/quick-demo`);
        const response = await fetch(`${API_BASE}/recommendations/quick-demo`);

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }

        const result = await response.json();
        console.log('Recommendation result:', result);

        if (result.success) {
            renderComparisonResults(result.data);
            resultsContainer.style.display = 'block';
            console.log('Comparison results rendered');
        } else {
            showError('Failed to run recommendation: ' + (result.error || 'Unknown error'));
        }
    } catch (error) {
        console.error('Error running recommendation:', error);
        showError('Error connecting to API: ' + error.message);
    } finally {
        button.textContent = 'Run Demo: China vs. Mexico Supplier Comparison';
        button.disabled = false;
    }
}

// Render Comparison Results
function renderComparisonResults(data) {
    const container = document.getElementById('comparison-results');

    const optionA = data.option_a;
    const optionB = data.option_b;
    const recommendation = data.recommendation;

    const recommendedOption = recommendation.recommended_option;

    const html = `
        <div class="recommendation-summary">
            <h3>AI RECOMMENDATION: Option ${recommendedOption}</h3>
            <p><strong>Supplier:</strong> ${recommendation.recommended_supplier_name}</p>
            <p><strong>Confidence:</strong> ${recommendation.confidence}%</p>
            <p><strong>3-Year ROI:</strong> ${recommendation.roi_3_year}x</p>
            <p style="margin-top: 15px;"><strong>Reasoning:</strong></p>
            <ul class="reasoning-list">
                ${recommendation.reasoning.map(r => `<li>${r}</li>`).join('')}
            </ul>
        </div>

        <div class="comparison-grid">
            <div class="option-card ${recommendedOption === 'A' ? 'recommended' : ''}">
                <div class="option-header">
                    <span class="option-title">Option A</span>
                    ${recommendedOption === 'A' ? '<span class="recommended-badge">RECOMMENDED</span>' : ''}
                </div>
                <h4>${optionA.supplier.name}</h4>
                <div class="option-details">
                    <div class="detail-row">
                        <span class="detail-label">Region:</span>
                        <span class="detail-value">${optionA.supplier.region}</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Quote:</span>
                        <span class="detail-value">$${(optionA.financial_analysis.quote_amount / 1000000).toFixed(1)}M</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Certifications:</span>
                        <span class="detail-value">${optionA.supplier.diversity_certifications.length > 0 ? optionA.supplier.diversity_certifications.join(', ') : 'None'}</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">MTTR:</span>
                        <span class="detail-value">${optionA.supplier.performance.mttr_days}d</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Risk Level:</span>
                        <span class="detail-value">${optionA.risk_assessment.overall_risk}</span>
                    </div>
                </div>
                <div class="scvi-impact">
                    <div>SCVI Impact</div>
                    <div class="scvi-impact-value">${optionA.scvi_impact.scvi_change > 0 ? '+' : ''}${optionA.scvi_impact.scvi_change}</div>
                </div>
            </div>

            <div class="option-card ${recommendedOption === 'B' ? 'recommended' : ''}">
                <div class="option-header">
                    <span class="option-title">Option B</span>
                    ${recommendedOption === 'B' ? '<span class="recommended-badge">RECOMMENDED</span>' : ''}
                </div>
                <h4>${optionB.supplier.name}</h4>
                <div class="option-details">
                    <div class="detail-row">
                        <span class="detail-label">Region:</span>
                        <span class="detail-value">${optionB.supplier.region}</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Quote:</span>
                        <span class="detail-value">$${(optionB.financial_analysis.quote_amount / 1000000).toFixed(1)}M</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Certifications:</span>
                        <span class="detail-value">${optionB.supplier.diversity_certifications.length > 0 ? optionB.supplier.diversity_certifications.join(', ') : 'None'}</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">MTTR:</span>
                        <span class="detail-value">${optionB.supplier.performance.mttr_days}d</span>
                    </div>
                    <div class="detail-row">
                        <span class="detail-label">Risk Level:</span>
                        <span class="detail-value">${optionB.risk_assessment.overall_risk}</span>
                    </div>
                </div>
                <div class="scvi-impact">
                    <div>SCVI Impact</div>
                    <div class="scvi-impact-value">${optionB.scvi_impact.scvi_change > 0 ? '+' : ''}${optionB.scvi_impact.scvi_change}</div>
                </div>
            </div>
        </div>

        <div class="business-case">
            <h4>Auto-Generated Business Case</h4>
            <div class="roi-display">
                <div class="roi-value">${recommendation.roi_3_year}x</div>
                <div class="roi-label">3-Year Return on Investment</div>
            </div>
            <p><strong>Next Steps:</strong></p>
            <ul>
                <li>Executive approval (CPO, CFO)</li>
                <li>Contract negotiation</li>
                <li>Supplier onboarding (60-90 days)</li>
                <li>Quarterly SCVI tracking</li>
            </ul>
        </div>
    `;

    container.innerHTML = html;
}

// Run Stress Test
async function runStressTest() {
    const button = document.getElementById('run-stress-test');
    const resultsContainer = document.getElementById('stress-test-results');
    const scenario = document.getElementById('scenario-select').value;

    button.textContent = 'Running simulation...';
    button.disabled = true;

    try {
        const response = await fetch(`${API_BASE}/stress-test`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                scenario: scenario,
                current_scvi: dashboardData.scvi.scvi
            })
        });

        const result = await response.json();

        if (result.success) {
            renderStressTestResults(result.data);
            resultsContainer.style.display = 'block';
        } else {
            showError('Failed to run stress test');
        }
    } catch (error) {
        console.error('Error running stress test:', error);
        showError('Error connecting to API');
    } finally {
        button.textContent = 'Run Simulation';
        button.disabled = false;
    }
}

// Render Stress Test Results
function renderStressTestResults(data) {
    const container = document.getElementById('stress-test-results');

    const scenario = data.scenario;
    const baseline = data.simulation_results.baseline;
    const improved = data.simulation_results.improved;
    const improvement = data.simulation_results.improvement;

    const html = `
        <div class="scenario-info">
            <h4>${scenario.name}</h4>
            <p>${scenario.description}</p>
        </div>

        <div class="comparison-table">
            <div class="comparison-column">
                <div class="column-header">Current State<br>(SCVI ${baseline.scvi})</div>
                <div class="metric-display">
                    <div class="metric-display-value">${baseline.suppliers_impacted_percent}%</div>
                    <div class="metric-display-label">Suppliers Impacted</div>
                </div>
                <div class="metric-display">
                    <div class="metric-display-value">${baseline.mttr_days}d</div>
                    <div class="metric-display-label">MTTR</div>
                </div>
                <div class="metric-display">
                    <div class="metric-display-value">${baseline.revenue_at_risk_percent}%</div>
                    <div class="metric-display-label">Revenue at Risk</div>
                </div>
            </div>

            <div class="comparison-column improved">
                <div class="column-header">After Improvements<br>(SCVI ${improved.scvi})</div>
                <div class="metric-display">
                    <div class="metric-display-value">${improved.suppliers_impacted_percent}%</div>
                    <div class="metric-display-label">Suppliers Impacted</div>
                </div>
                <div class="metric-display">
                    <div class="metric-display-value">${improved.mttr_days}d</div>
                    <div class="metric-display-label">MTTR</div>
                </div>
                <div class="metric-display">
                    <div class="metric-display-value">${improved.revenue_at_risk_percent}%</div>
                    <div class="metric-display-label">Revenue at Risk</div>
                </div>
            </div>

            <div class="comparison-column">
                <div class="column-header">Improvement</div>
                <div class="metric-display">
                    <div class="metric-display-value" style="color: var(--medium-green);">-${improvement.suppliers_impacted_reduction}%</div>
                    <div class="metric-display-label">Fewer Impacted</div>
                </div>
                <div class="metric-display">
                    <div class="metric-display-value" style="color: var(--medium-green);">-${improvement.mttr_reduction_days}d</div>
                    <div class="metric-display-label">${improvement.mttr_reduction_percent}% Faster</div>
                </div>
                <div class="metric-display">
                    <div class="metric-display-value" style="color: var(--medium-green);">$${(improvement.revenue_risk_reduction / 1000000).toFixed(1)}M</div>
                    <div class="metric-display-label">Risk Avoided</div>
                </div>
            </div>
        </div>

        <div class="recommendation-summary">
            <h3>Recommendation</h3>
            <p>${data.recommendation.summary}</p>
            <p style="margin-top: 15px;"><strong>Action Items:</strong></p>
            <ul class="reasoning-list">
                ${data.recommendation.action_items.map(item => `<li>${item}</li>`).join('')}
            </ul>
        </div>
    `;

    container.innerHTML = html;
}

// Update Network Stats and Render Graph
function updateNetworkStats() {
    if (!dashboardData) return;

    const stats = document.getElementById('network-stats');
    const regions = Object.keys(dashboardData.regional_distribution).length;
    const suppliers = dashboardData.metrics.total_suppliers;
    const diverseSuppliers = dashboardData.metrics.diverse_suppliers;

    stats.textContent = `${suppliers} suppliers across ${regions} regions | ${diverseSuppliers} diverse suppliers`;

    // Render the network graph
    renderNetworkGraph();
}

// Render D3.js Network Graph
function renderNetworkGraph() {
    if (!dashboardData) return;

    // Get suppliers from baseline data
    fetch(`${API_BASE}/suppliers`)
        .then(response => response.json())
        .then(result => {
            if (result.success) {
                createNetworkVisualization(result.data);
            }
        })
        .catch(error => console.error('Error loading suppliers for graph:', error));
}

function createNetworkVisualization(suppliers) {
    const svg = d3.select("#network-graph");
    const width = svg.node().getBoundingClientRect().width;
    const height = 600;

    // Clear existing
    svg.selectAll("*").remove();

    // Create central company node
    const centerNode = {
        id: 'company',
        name: 'GlobalTech Corp',
        type: 'company',
        x: width / 2,
        y: height / 2
    };

    // Transform suppliers into nodes
    const supplierNodes = suppliers.slice(0, 15).map((supplier, i) => {
        const mttr = supplier.performance.mttr_days;
        const isDiverse = supplier.diversity_certifications && supplier.diversity_certifications.length > 0;

        let status = 'green';
        if (mttr > 60) status = 'red';
        else if (mttr > 40) status = 'yellow';

        return {
            id: supplier.id,
            name: supplier.name,
            region: supplier.region,
            type: 'supplier',
            status: status,
            isDiverse: isDiverse,
            mttr: mttr,
            spend: supplier.annual_spend
        };
    });

    const nodes = [centerNode, ...supplierNodes];

    // Create links from company to all suppliers
    const links = supplierNodes.map(supplier => ({
        source: 'company',
        target: supplier.id,
        value: 1
    }));

    // Calculate radius scale based on spending
    const spendExtent = d3.extent(supplierNodes, d => d.spend);
    const radiusScale = d3.scaleSqrt()
        .domain(spendExtent)
        .range([10, 25]); // Min radius 10px, max radius 25px

    // Create force simulation
    const simulation = d3.forceSimulation(nodes)
        .force("link", d3.forceLink(links).id(d => d.id).distance(150))
        .force("charge", d3.forceManyBody().strength(-300))
        .force("center", d3.forceCenter(width / 2, height / 2))
        .force("collision", d3.forceCollide().radius(d => d.type === 'company' ? 30 : radiusScale(d.spend) + 5));

    // Add links
    const link = svg.append("g")
        .selectAll("line")
        .data(links)
        .join("line")
        .attr("stroke", "#999")
        .attr("stroke-opacity", 0.6)
        .attr("stroke-width", 2);

    // Add nodes
    const node = svg.append("g")
        .selectAll("g")
        .data(nodes)
        .join("g")
        .call(drag(simulation));

    // Add circles for nodes
    node.append("circle")
        .attr("r", d => d.type === 'company' ? 25 : radiusScale(d.spend))
        .attr("fill", d => {
            if (d.type === 'company') return '#4B2E83'; // UW Dark Purple
            if (d.isDiverse) return '#7558A3'; // Medium Purple for diverse
            if (d.status === 'green') return '#28a745'; // Green for healthy
            if (d.status === 'yellow') return '#ffc107'; // Yellow for watch
            return '#D0021B'; // Red for at risk
        })
        .attr("stroke", "#fff")
        .attr("stroke-width", 2);

    // Add labels
    node.append("text")
        .text(d => {
            if (d.type === 'company') return d.name;
            // Shorten supplier names
            const name = d.name.split('(')[0].trim();
            return name.length > 20 ? name.substring(0, 17) + '...' : name;
        })
        .attr("x", 0)
        .attr("y", d => d.type === 'company' ? -30 : -(radiusScale(d.spend) + 5))
        .attr("text-anchor", "middle")
        .attr("font-size", d => d.type === 'company' ? "14px" : "10px")
        .attr("font-weight", d => d.type === 'company' ? "bold" : "normal")
        .attr("fill", "#333");

    // Add tooltips
    node.append("title")
        .text(d => {
            if (d.type === 'company') return d.name;
            return `${d.name}\nRegion: ${d.region}\nMTTR: ${d.mttr} days\nSpend: $${(d.spend / 1000000).toFixed(1)}M${d.isDiverse ? '\nDiverse Supplier ✓' : ''}`;
        });

    // Update positions on each tick
    simulation.on("tick", () => {
        link
            .attr("x1", d => d.source.x)
            .attr("y1", d => d.source.y)
            .attr("x2", d => d.target.x)
            .attr("y2", d => d.target.y);

        node
            .attr("transform", d => `translate(${d.x},${d.y})`);
    });

    // Drag functionality
    function drag(simulation) {
        function dragstarted(event) {
            if (!event.active) simulation.alphaTarget(0.3).restart();
            event.subject.fx = event.subject.x;
            event.subject.fy = event.subject.y;
        }

        function dragged(event) {
            event.subject.fx = event.x;
            event.subject.fy = event.y;
        }

        function dragended(event) {
            if (!event.active) simulation.alphaTarget(0);
            event.subject.fx = null;
            event.subject.fy = null;
        }

        return d3.drag()
            .on("start", dragstarted)
            .on("drag", dragged)
            .on("end", dragended);
    }
}

// Error Handling
function showError(message) {
    alert(`Error: ${message}`);
}

// Format Currency
function formatCurrency(amount) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD',
        minimumFractionDigits: 0,
        maximumFractionDigits: 0
    }).format(amount);
}
