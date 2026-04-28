// Dashboard State
let alerts = [];
let threatChart = null;
let contributionChart = null;
let lastAlertCount = 0;

// Initialize Dashboard
document.addEventListener('DOMContentLoaded', () => {
    initCharts();
    initNavigation();
    initSidePanel();
    initSimulator();
    startPolling();
});

function initSimulator() {
    const simulateBtn = document.getElementById('simulate-btn');
    if (simulateBtn) {
        simulateBtn.addEventListener('click', simulateThreat);
    }
}

function initSidePanel() {
    const closeBtn = document.getElementById('close-panel');
    const panel = document.getElementById('side-panel');
    if (closeBtn && panel) {
        closeBtn.addEventListener('click', () => panel.classList.remove('open'));
    }
}

function initCharts() {
    const ctx = document.getElementById('threatChart').getContext('2d');
    
    // Gradient for the line
    const gradient = ctx.createLinearGradient(0, 0, 0, 400);
    gradient.addColorStop(0, 'rgba(0, 242, 255, 0.2)');
    gradient.addColorStop(1, 'rgba(0, 242, 255, 0)');

    threatChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: Array(30).fill(''),
            datasets: [{
                label: 'Threat Score',
                data: Array(30).fill(0),
                borderColor: '#00f2ff',
                backgroundColor: gradient,
                fill: true,
                tension: 0.4,
                borderWidth: 3,
                pointRadius: 0,
                pointHoverRadius: 6,
                pointBackgroundColor: '#00f2ff',
                pointBorderColor: '#fff',
                pointBorderWidth: 2
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    mode: 'index',
                    intersect: false,
                    backgroundColor: 'rgba(10, 12, 20, 0.9)',
                    titleColor: '#00f2ff',
                    bodyColor: '#fff',
                    borderColor: 'rgba(255, 255, 255, 0.1)',
                    borderWidth: 1,
                    padding: 12,
                    displayColors: false
                }
            },
            scales: {
                y: {
                    min: 0,
                    max: 100,
                    grid: { color: 'rgba(255, 255, 255, 0.05)', drawBorder: false },
                    ticks: { 
                        color: '#94a3b8',
                        font: { size: 11 },
                        callback: (value) => value + '%'
                    }
                },
                x: {
                    grid: { display: false, drawBorder: false },
                    ticks: { display: false }
                }
            },
            interaction: {
                intersect: false,
                mode: 'nearest'
            }
        }
    });

    // Initialize Contribution Chart (Doughnut)
    const cctx = document.getElementById('contributionChart').getContext('2d');
    contributionChart = new Chart(cctx, {
        type: 'doughnut',
        data: {
            labels: ['BERT', 'URL', 'XGBoost', 'GNN', 'Intel'],
            datasets: [{
                data: [20, 20, 20, 20, 20],
                backgroundColor: [
                    '#00f2ff',
                    '#7000ff',
                    '#ff0070',
                    '#00ff70',
                    '#ffb800'
                ],
                borderWidth: 0,
                hoverOffset: 10
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: '70%',
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: {
                        color: '#94a3b8',
                        padding: 20,
                        usePointStyle: true,
                        font: { size: 10 }
                    }
                }
            }
        }
    });
}

function initNavigation() {
    const navItems = document.querySelectorAll('.nav-item');
    const views = document.querySelectorAll('.view');
    const viewTitle = document.getElementById('view-title');
    const viewSubtitle = document.getElementById('view-subtitle');

    const viewConfigs = {
        'dashboard': { title: 'SOC Command Center', subtitle: 'Monitoring enterprise communication streams' },
        'alerts': { title: 'Active Alerts', subtitle: 'Detailed investigation of high-priority threats' },
        'threathunt': { title: 'Threat Hunting', subtitle: 'Advanced search across historical data' },
        'network': { title: 'Network Graph', subtitle: 'Visualizing infection vectors and propagation' },
        'settings': { title: 'System Settings', subtitle: 'Configure detection sensitivity and response' }
    };

    navItems.forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();
            const viewName = item.getAttribute('data-view');
            
            navItems.forEach(n => n.classList.remove('active'));
            item.classList.add('active');

            views.forEach(view => {
                view.classList.add('hidden');
            });

            const targetView = document.getElementById(`view-${viewName}`);
            if (targetView) {
                targetView.classList.remove('hidden');
                
                const config = viewConfigs[viewName];
                if (config) {
                    viewTitle.textContent = config.title;
                    viewSubtitle.textContent = config.subtitle;
                }
            }
        });
    });
}

function startPolling() {
    fetchAlerts();
    // Live update polling
    setInterval(fetchAlerts, 2000);
    // Visual "active scan" effect every 30s
    setInterval(triggerScanAnimation, 30000);
}

async function fetchAlerts() {
    const statusEl = document.getElementById('connection-status');
    try {
        const response = await fetch('/api/alerts');
        if (response.ok) {
            if (statusEl) {
                statusEl.textContent = 'Live';
                statusEl.style.color = '#00f2ff';
            }
            const data = await response.json();
            if (data && data.length > 0) {
                if (data.length > lastAlertCount) {
                    triggerScanAnimation();
                    lastAlertCount = data.length;
                }
                alerts = data;
                updateStats();
                updateAlertLists();
                updateChart();
            }
        } else {
            throw new Error(`API returned ${response.status}`);
        }
    } catch (error) {
        console.error('Fetch error:', error);
        const statusEl = document.getElementById('connection-status');
        if (statusEl) {
            statusEl.textContent = 'Disconnected';
            statusEl.style.color = '#ff0070';
        }
        if (alerts.length === 0) generateMockData();
    }
}

function updateAlertLists() {
    const feed = document.getElementById('alert-feed');
    const fullList = document.getElementById('alerts-full-list');
    
    if (!feed) return;

    // Dashboard mini-feed (last 5)
    feed.innerHTML = '';
    alerts.slice(-5).reverse().forEach(alert => {
        feed.appendChild(createAlertElement(alert));
    });

    // Active Alerts full-list
    if (fullList) {
        if (alerts.length === 0) {
            fullList.innerHTML = '<p style="padding: 2rem; text-align: center; color: var(--text-secondary);">No pending investigations found.</p>';
        } else {
            fullList.innerHTML = '';
            alerts.slice().reverse().forEach(alert => {
                fullList.appendChild(createAlertElement(alert, true));
            });
        }
    }
}

function createAlertElement(alert, detailed = false) {
    const div = document.createElement('div');
    div.className = 'alert-item';
    div.style.animation = 'fadeIn 0.5s ease-out';
    
    const time = new Date(alert.timestamp).toLocaleTimeString();
    const scoreColor = alert.threat_score > 80 ? 'var(--danger)' : (alert.threat_score > 50 ? 'var(--warning)' : 'var(--accent-primary)');

    div.innerHTML = `
        <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 0.5rem;">
            <div style="font-weight: 600; color: white; font-size: 0.9rem;">${alert.subject || 'No Subject'}</div>
            <div style="font-size: 0.8rem; font-weight: 700; color: ${scoreColor}">${alert.threat_score.toFixed(1)}%</div>
        </div>
        <div style="font-size: 0.75rem; color: var(--text-secondary); display: flex; gap: 1rem;">
            <span><i class="ph ph-user"></i> ${alert.sender}</span>
            <span><i class="ph ph-clock"></i> ${time}</span>
        </div>
        ${detailed ? `<div style="margin-top: 0.5rem; font-size: 0.75rem; color: var(--text-secondary); background: rgba(255,255,255,0.05); padding: 0.5rem; border-radius: 4px;">Reason: ${alert.reason}</div>` : ''}
    `;

    div.addEventListener('click', () => showDetails(alert));
    return div;
}

function showDetails(alert) {
    const panel = document.getElementById('side-panel');
    const content = document.getElementById('panel-content');
    
    panel.classList.add('open');
    
    const scores = alert.model_scores || {};
    const urls = alert.urls || [];
    
    content.innerHTML = `
        <div class="detail-section">
            <div class="detail-label">Subject</div>
            <div class="detail-value" style="font-size: 1.2rem; font-weight: 700; color: var(--accent-primary);">${alert.subject || 'No Subject'}</div>
        </div>
        
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin-bottom: 2rem;">
            <div>
                <div class="detail-label">Sender</div>
                <div class="detail-value">${alert.sender}</div>
            </div>
            <div>
                <div class="detail-label">Threat Score</div>
                <div class="detail-value" style="color: ${alert.threat_score > 50 ? 'var(--danger)' : 'var(--success)'}; font-weight: 800;">
                    ${alert.threat_score.toFixed(2)}%
                </div>
            </div>
        </div>

        <div class="detail-section">
            <div class="detail-label">Analysis Reason</div>
            <div class="detail-value" style="background: rgba(255,255,255,0.03); padding: 1rem; border-radius: 12px; border: 1px solid var(--card-border);">
                ${alert.reason}
            </div>
        </div>

        <div class="detail-section">
            <div class="detail-label">Email Body Snippet</div>
            <div class="detail-value" style="font-family: 'Courier New', Courier, monospace; font-size: 0.85rem; opacity: 0.8; white-space: pre-wrap;">${alert.body || 'No body content captured.'}</div>
        </div>

        <div class="detail-section">
            <div class="detail-label">Extracted URLs</div>
            <div style="margin-top: 0.5rem;">
                ${urls.length > 0 ? urls.map(url => `<span class="url-chip">${url}</span>`).join('') : '<span style="color: var(--text-secondary); font-size: 0.8rem;">No URLs detected</span>'}
            </div>
        </div>

        <div class="detail-section">
            <div class="detail-label">Model Decomposition</div>
            <div style="display: flex; flex-direction: column; gap: 8px; margin-top: 10px;">
                ${Object.entries(scores).map(([name, score]) => `
                    <div style="display: flex; justify-content: space-between; align-items: center; background: rgba(255,255,255,0.02); padding: 8px 12px; border-radius: 6px;">
                        <span style="font-size: 0.8rem; text-transform: uppercase; opacity: 0.7;">${name}</span>
                        <div style="flex-grow: 1; height: 4px; background: rgba(255,255,255,0.1); margin: 0 15px; border-radius: 2px; overflow: hidden;">
                            <div style="width: ${score * 100}%; height: 100%; background: var(--accent-primary);"></div>
                        </div>
                        <span style="font-size: 0.8rem; font-weight: 700;">${(score * 100).toFixed(1)}%</span>
                    </div>
                `).join('')}
            </div>
        </div>

        <div style="margin-top: 3rem;">
            <button class="status-badge" style="width: 100%; background: var(--danger); color: white; border: none; padding: 1rem; cursor: pointer; justify-content: center;">
                QUARANTINE MESSAGE
            </button>
        </div>
    `;
}

function triggerScanAnimation() {
    const overlay = document.getElementById('scan-overlay');
    overlay.style.display = 'block';
    setTimeout(() => {
        overlay.style.display = 'none';
    }, 2000);
}

function updateStats() {
    const total = alerts.length;
    const phish = alerts.filter(a => (a.verdict === 'phishing' || a.threat_score > 80)).length;
    const susp = alerts.filter(a => (a.verdict === 'suspicious' || (a.threat_score > 50 && a.threat_score <= 80))).length;
    const avg = total > 0 ? (alerts.reduce((acc, a) => acc + a.threat_score, 0) / total) : 0;
    
    animateValue('total-analyzed', total);
    animateValue('phishing-blocked', phish);
    animateValue('suspicious-flagged', susp);
    animateValue('avg-threat-score', avg.toFixed(1));
}

function animateValue(id, value) {
    const el = document.getElementById(id);
    el.textContent = value;
}

function updateChart() {
    // 1. Update Line Chart (Threat Trend)
    const recentScores = alerts.slice(-30).map(a => a.threat_score);
    const padded = [...Array(Math.max(0, 30 - recentScores.length)).fill(0), ...recentScores];
    
    threatChart.data.datasets[0].data = padded;
    threatChart.update('none');

    // 2. Update Contribution Chart (Latest Alert breakdown)
    if (alerts.length > 0) {
        const latest = alerts[alerts.length - 1];
        const scores = latest.model_scores || {};
        
        contributionChart.data.datasets[0].data = [
            (scores.bert || 0) * 100,
            (scores.url || 0) * 100,
            (scores.xgb || 0) * 100,
            (scores.gnn || 0) * 100,
            (scores.threat_intel || 0) * 100
        ];
        contributionChart.update();
    }
}

function generateMockData() {
    const mockSubjects = [
        "Urgent: System Security Alert",
        "Payroll Update: Please Verify",
        "New Order Confirmation #9921",
        "IT Support: Password Reset",
        "Invoice from Vendor XYZ",
        "Meeting: Project Sync",
        "Action Required: Account Blocked"
    ];
    const mockSenders = [
        "admin@security-portal.net",
        "hr@internal-corp.com",
        "orders@external-shop.biz",
        "support@it-desk.io",
        "billing@vendor-system.com"
    ];

    for (let i = 0; i < 10; i++) {
        alerts.push({
            subject: mockSubjects[Math.floor(Math.random() * mockSubjects.length)],
            sender: mockSenders[Math.floor(Math.random() * mockSenders.length)],
            threat_score: 20 + Math.random() * 75,
            verdict: Math.random() > 0.7 ? 'phishing' : 'suspicious',
            timestamp: new Date(Date.now() - i * 600000).toISOString()
        });
    }
    updateAlertLists();
    updateStats();
    updateChart();
    lastAlertCount = alerts.length;
}

async function simulateThreat() {
    const btn = document.getElementById('simulate-btn');
    const originalText = btn.innerHTML;
    
    btn.innerHTML = '<i class="ph-bold ph-spinner-gap" style="animation: spin 1s linear infinite;"></i> SIMULATING...';
    btn.disabled = true;

    const payloads = [
        {
            message_id: `sim-${Math.random().toString(36).substr(2, 9)}`,
            sender: "security@paypal-verification.com",
            subject: "Urgent: Unusual sign-in activity on your account",
            body: "We detected an unusual sign-in attempt from a new device. If this was not you, please verify your account immediately by clicking the link below: http://paypal-secure-auth.net/verify",
            recipient: "user@enterprise.com",
            urls: ["http://paypal-secure-auth.net/verify"]
        },
        {
            message_id: `sim-${Math.random().toString(36).substr(2, 9)}`,
            sender: "payroll@internal-corp.biz",
            subject: "Action Required: Update your direct deposit information",
            body: "Our payroll system requires a mandatory update of your banking details for the upcoming cycle. Please log in to the employee portal here: http://corporate-payroll.biz/login",
            recipient: "employee@enterprise.com",
            urls: ["http://corporate-payroll.biz/login"]
        },
        {
            message_id: `sim-${Math.random().toString(36).substr(2, 9)}`,
            sender: "admin@it-support-desk.com",
            subject: "Microsoft 365: Your password expires in 24 hours",
            body: "To maintain security standards, your enterprise password must be reset. Use the link below to choose a new password: http://m365-password-reset.com/auth",
            recipient: "it-manager@enterprise.com",
            urls: ["http://m365-password-reset.com/auth"]
        }
    ];

    const payload = payloads[Math.floor(Math.random() * payloads.length)];

    try {
        const response = await fetch('/analyze', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });
        
        if (response.ok) {
            triggerScanAnimation();
            await fetchAlerts();
            // Show detail panel for the new alert
            if (alerts.length > 0) {
                showDetails(alerts[alerts.length - 1]);
            }
        }
    } catch (err) {
        console.error('Simulation failed:', err);
    } finally {
        setTimeout(() => {
            btn.innerHTML = originalText;
            btn.disabled = false;
        }, 1000);
    }
}

// Add CSS animation for items
const style = document.createElement('style');
style.textContent = `
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    @keyframes spin {
        from { transform: rotate(0deg); }
        to { transform: rotate(360deg); }
    }
    .fade-in {
        animation: fadeIn 0.4s ease-out forwards;
    }
`;
document.head.appendChild(style);
