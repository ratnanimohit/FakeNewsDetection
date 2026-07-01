document.addEventListener('DOMContentLoaded', () => {
    // API URL
    const API_URL = '';

    // Routing Logic
    const navItems = document.querySelectorAll('.nav-item');
    const viewSections = document.querySelectorAll('.view-section');

    function switchView(targetId) {
        viewSections.forEach(section => section.classList.remove('active'));
        navItems.forEach(item => item.classList.remove('active'));
        
        const targetSection = document.getElementById(targetId);
        if (targetSection) targetSection.classList.add('active');
        
        const activeNav = document.querySelector(`.nav-item[data-target="${targetId}"]`);
        if (activeNav) activeNav.classList.add('active');
    }

    navItems.forEach(item => {
        item.addEventListener('click', (e) => {
            e.preventDefault();
            switchView(item.getAttribute('data-target'));
            history.replaceState(null, null, item.getAttribute('href'));
        });
    });

    if (window.location.hash) {
        const hash = window.location.hash;
        const matchingNav = document.querySelector(`.nav-item[href="${hash}"]`);
        if (matchingNav) switchView(matchingNav.getAttribute('data-target'));
    }
    
    document.querySelectorAll('.go-to-history').forEach(btn => {
        btn.addEventListener('click', (e) => { e.preventDefault(); switchView('view-history'); });
    });
    document.querySelectorAll('.go-to-analyzer').forEach(btn => {
        btn.addEventListener('click', (e) => { e.preventDefault(); switchView('view-analyzer'); });
    });

    // Animated Counters
    function animateValue(obj, start, end, duration) {
        let startTimestamp = null;
        const step = (timestamp) => {
            if (!startTimestamp) startTimestamp = timestamp;
            const progress = Math.min((timestamp - startTimestamp) / duration, 1);
            obj.innerHTML = Math.floor(progress * (end - start) + start).toLocaleString();
            if (progress < 1) window.requestAnimationFrame(step);
        };
        window.requestAnimationFrame(step);
    }

    // Toast
    function showToast(message, type = 'info') {
        const container = document.getElementById('toastContainer');
        const toast = document.createElement('div');
        toast.className = `toast ${type}`;
        toast.textContent = message;
        container.appendChild(toast);
        setTimeout(() => { if(toast.parentElement) toast.remove(); }, 3500);
    }

    // Charts Setup
    let dashboardChartInstance = null;
    let gaugeChartInstance = null;
    
    const colors = {
        text: '#030711',
        grid: 'rgba(205, 228, 216, 0.5)',
        success: '#2d8a57',
        successBg: 'rgba(45, 138, 87, 0.2)',
        danger: '#e86464',
        dangerBg: 'rgba(232, 100, 100, 0.2)',
        empty: '#e2ede8'
    };

    function initCharts() {
        // Line chart for Dashboard "Analysis Overview"
        const ctxDash = document.getElementById('dashboardLineChart');
        if (ctxDash) {
            dashboardChartInstance = new Chart(ctxDash.getContext('2d'), {
                type: 'line',
                data: {
                    labels: ['Jun 1', 'Jun 8', 'Jun 15', 'Jun 22', 'Jun 29'],
                    datasets: [
                        {
                            label: 'Real News',
                            data: [60, 75, 65, 85, 70],
                            borderColor: colors.success,
                            backgroundColor: colors.successBg,
                            tension: 0.4,
                            fill: true
                        },
                        {
                            label: 'Fake News',
                            data: [25, 45, 30, 45, 35],
                            borderColor: colors.danger,
                            backgroundColor: colors.dangerBg,
                            tension: 0.4,
                            fill: true
                        }
                    ]
                },
                options: {
                    responsive: true, maintainAspectRatio: false,
                    plugins: { legend: { position: 'top', align: 'center', labels: { usePointStyle: true, boxWidth: 8 } } },
                    scales: {
                        y: { beginAtZero: true, max: 100, grid: { color: colors.grid } },
                        x: { grid: { display: false } }
                    }
                }
            });
        }

        const ctxGauge = document.getElementById('gaugeChart');
        if (ctxGauge) {
            gaugeChartInstance = new Chart(ctxGauge.getContext('2d'), {
                type: 'doughnut',
                data: {
                    labels: ['Confidence', ''],
                    datasets: [{
                        data: [0, 100],
                        backgroundColor: [colors.empty, 'transparent'],
                        borderWidth: 0,
                        circumference: 180,
                        rotation: 270
                    }]
                },
                options: {
                    responsive: true, maintainAspectRatio: false, cutout: '80%',
                    plugins: { legend: { display: false }, tooltip: { enabled: false } }
                }
            });
        }
    }
    initCharts();

    function updateGauge(confidence, isReal) {
        if (!gaugeChartInstance) return;
        const color = isReal ? colors.success : colors.danger;
        gaugeChartInstance.data.datasets[0].data = [confidence, 100 - confidence];
        gaugeChartInstance.data.datasets[0].backgroundColor = [color, colors.empty];
        gaugeChartInstance.update();
    }

    // Analyzer Logic
    const analyzeBtn = document.getElementById('analyzeBtn');
    const newsInput = document.getElementById('newsInput');
    const charCount = document.getElementById('charCount');
    const clearBtn = document.getElementById('clearBtn');
    const exampleBtn = document.getElementById('exampleBtn');
    const analyzerEmptyState = document.getElementById('analyzerEmptyState');
    const analyzerResultState = document.getElementById('analyzerResultState');
    const predictionText = document.getElementById('predictionText');
    const confidencePercentage = document.getElementById('confidencePercentage');
    const confidenceBar = document.getElementById('confidenceBar');
    const explanationText = document.getElementById('explanationText');

    if (newsInput) {
        newsInput.addEventListener('input', () => { charCount.textContent = newsInput.value.length; });
    }

    if (clearBtn) {
        clearBtn.addEventListener('click', () => {
            newsInput.value = ''; charCount.textContent = '0';
            analyzerEmptyState.classList.remove('hidden'); analyzerResultState.classList.add('hidden');
            if(gaugeChartInstance) {
                gaugeChartInstance.data.datasets[0].data = [0, 100];
                gaugeChartInstance.data.datasets[0].backgroundColor = [colors.empty, 'transparent'];
                gaugeChartInstance.update();
            }
        });
    }

    if (exampleBtn) {
        exampleBtn.addEventListener('click', () => {
            newsInput.value = "Shocking: Scientists confirm that the Earth is actually flat and surrounded by a giant ice wall guarded by the military!";
            charCount.textContent = newsInput.value.length;
        });
    }

    if (analyzeBtn) {
        analyzeBtn.addEventListener('click', async () => {
            const text = newsInput.value.trim();
            if (text.length < 10) { showToast('Please enter at least 10 characters.', 'error'); return; }

            const btnText = analyzeBtn.querySelector('.btn-text');
            const spinner = analyzeBtn.querySelector('.spinner');
            btnText.classList.add('hidden'); spinner.classList.remove('hidden'); analyzeBtn.disabled = true;
            
            analyzerResultState.classList.add('hidden'); analyzerEmptyState.classList.add('hidden'); confidenceBar.style.width = '0%';

            try {
                const response = await fetch(`${API_URL}/predict`, {
                    method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ text })
                });

                const data = await response.json();
                if (!response.ok) throw new Error(data.detail || 'Analysis failed.');

                const isReal = data.prediction === 'Real News';
                analyzerResultState.className = `result-state ${isReal ? 'is-real' : 'is-fake'}`;
                predictionText.textContent = data.prediction;
                confidencePercentage.textContent = `${data.confidence.toFixed(1)}%`;
                explanationText.textContent = data.explanation;
                
                analyzerResultState.classList.remove('hidden');
                setTimeout(() => { confidenceBar.style.width = `${data.confidence}%`; }, 100);
                updateGauge(data.confidence, isReal);
                showToast('Analysis complete!', 'info');
                fetchHistoryAndStats();
            } catch (error) {
                showToast(error.message, 'error'); analyzerEmptyState.classList.remove('hidden');
            } finally {
                btnText.classList.remove('hidden'); spinner.classList.add('hidden'); analyzeBtn.disabled = false;
            }
        });
    }

    // Data Fetching
    const statTotal = document.getElementById('stat-total');
    const statFake = document.getElementById('stat-fake');
    const statReal = document.getElementById('stat-real');
    const historyCardsContainer = document.getElementById('historyCardsContainer');
    const recentActivityFeed = document.getElementById('recentActivityFeed');
    const refreshHistoryBtn = document.getElementById('refreshHistoryBtn');

    let currentTotal = 0, currentFake = 0, currentReal = 0;

    async function fetchHistoryAndStats() {
        try {
            const statsRes = await fetch(`${API_URL}/stats`);
            if (statsRes.ok) {
                const stats = await statsRes.json();
                if (stats.total !== currentTotal && statTotal) animateValue(statTotal, currentTotal, stats.total, 1000);
                if (stats.fake !== currentFake && statFake) animateValue(statFake, currentFake, stats.fake, 1000);
                if (stats.real !== currentReal && statReal) animateValue(statReal, currentReal, stats.real, 1000);
                currentTotal = stats.total; currentFake = stats.fake; currentReal = stats.real;
            }

            const histRes = await fetch(`${API_URL}/history?limit=20`);
            if (histRes.ok) {
                const history = await histRes.json();
                renderHistoryCards(history);
                renderRecentActivity(history.slice(0, 4)); // top 4 for dashboard
            }
        } catch (error) { console.error("Error fetching data:", error); }
    }

    function renderHistoryCards(history) {
        if (!historyCardsContainer) return;
        historyCardsContainer.innerHTML = '';
        if (history.length === 0) {
            historyCardsContainer.innerHTML = '<div style="color:var(--text-muted)">No prediction history found.</div>'; return;
        }

        history.forEach(item => {
            const isReal = item.prediction === 'Real News';
            const dateStr = new Date(item.timestamp).toLocaleDateString();
            const textPrev = item.text.length > 100 ? item.text.substring(0, 100) + '...' : item.text;
            
            const div = document.createElement('div');
            div.className = 'hist-card';
            div.innerHTML = `
                <div>
                    <div class="hist-card-header">
                        <span class="hist-date">${dateStr}</span>
                        <span class="act-badge ${isReal ? 'real' : 'fake'}">${item.prediction}</span>
                    </div>
                    <div class="hist-text">"${textPrev}"</div>
                </div>
                <div class="hist-footer">
                    <span style="font-size:0.85rem; color:var(--text-muted)">Confidence</span>
                    <span class="hist-score" style="color:${isReal ? 'var(--success)' : 'var(--danger)'}">${item.confidence.toFixed(1)}%</span>
                </div>
            `;
            historyCardsContainer.appendChild(div);
        });
    }

    function renderRecentActivity(history) {
        if (!recentActivityFeed) return;
        recentActivityFeed.innerHTML = '';
        history.forEach(item => {
            const isReal = item.prediction === 'Real News';
            const textPrev = item.text.length > 50 ? item.text.substring(0, 50) + '...' : item.text;
            
            const div = document.createElement('div');
            div.className = 'activity-item';
            div.innerHTML = `
                <div class="act-left">
                    <div class="act-icon" style="background:${isReal ? 'var(--success-bg)' : 'var(--danger-bg)'}; color:${isReal ? 'var(--success)' : 'var(--danger)'}">📄</div>
                    <div>
                        <div class="act-title">"${textPrev}"</div>
                        <div class="act-time">${new Date(item.timestamp).toLocaleTimeString()}</div>
                    </div>
                </div>
                <div class="act-right">
                    <div class="act-badge ${isReal ? 'real' : 'fake'}">${item.prediction}</div>
                    <div class="act-score">${item.confidence.toFixed(1)}%</div>
                </div>
            `;
            recentActivityFeed.appendChild(div);
        });
    }

    if (refreshHistoryBtn) {
        refreshHistoryBtn.addEventListener('click', () => { fetchHistoryAndStats(); showToast('History refreshed', 'info'); });
    }

    fetchHistoryAndStats();
});
