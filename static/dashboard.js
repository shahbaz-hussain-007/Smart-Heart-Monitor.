/**
 * Smart Heart Monitor — Real-Time Dashboard JS
 * Polls /api/latest every 5 seconds, renders sensor values, charts, and table.
 */

const POLL_INTERVAL = 5000; // 5 seconds
const CHART_HISTORY_COUNT = 30; // points to show on chart

// -- DOM references --
const els = {
    statusValue: document.getElementById('statusValue'),
    confidenceValue: document.getElementById('confidenceValue'),
    statusBanner: document.getElementById('statusBanner'),
    statusText: document.getElementById('statusText'),
    statusDot: document.querySelector('.status-dot'),
    heartRate: document.getElementById('heartRate'),
    spo2: document.getElementById('spo2'),
    temperature: document.getElementById('temperature'),
    pressureScore: document.getElementById('pressureScore'),
    activityLevel: document.getElementById('activityLevel'),
    edaMoisture: document.getElementById('edaMoisture'),
    readingsBody: document.getElementById('readingsBody'),
};

// -- Chart.js instances --
let heartChart, tempChart;

/**
 * Initialize Chart.js charts.
 */
function initCharts() {
    const chartDefaults = {
        responsive: true,
        maintainAspectRatio: false,
        interaction: { intersect: false, mode: 'index' },
        plugins: {
            legend: { labels: { color: '#e0e0e0', font: { size: 12 } } },
        },
        scales: {
            x: {
                ticks: { color: '#999', maxTicksLimit: 8 },
                grid: { color: 'rgba(255,255,255,0.05)' },
            },
            y: {
                ticks: { color: '#999' },
                grid: { color: 'rgba(255,255,255,0.05)' },
            },
        },
    };

    // Heart Rate + SpO2 chart
    const ctx1 = document.getElementById('heartChart').getContext('2d');
    heartChart = new Chart(ctx1, {
        type: 'line',
        data: {
            labels: [],
            datasets: [
                {
                    label: 'Heart Rate (bpm)',
                    data: [],
                    borderColor: '#ff6b6b',
                    backgroundColor: 'rgba(255,107,107,0.1)',
                    borderWidth: 2,
                    tension: 0.3,
                    fill: true,
                    pointRadius: 3,
                },
                {
                    label: 'SpO₂ (%)',
                    data: [],
                    borderColor: '#4ecdc4',
                    backgroundColor: 'rgba(78,205,196,0.1)',
                    borderWidth: 2,
                    tension: 0.3,
                    fill: true,
                    pointRadius: 3,
                    yAxisID: 'y1',
                },
            ],
        },
        options: {
            ...chartDefaults,
            scales: {
                ...chartDefaults.scales,
                y: { ...chartDefaults.scales.y, position: 'left', title: { display: true, text: 'bpm', color: '#999' } },
                y1: { position: 'right', grid: { drawOnChartArea: false }, ticks: { color: '#4ecdc4' }, title: { display: true, text: '%', color: '#4ecdc4' } },
            },
        },
    });

    // Temperature + Pressure chart
    const ctx2 = document.getElementById('tempChart').getContext('2d');
    tempChart = new Chart(ctx2, {
        type: 'line',
        data: {
            labels: [],
            datasets: [
                {
                    label: 'Temperature (°C)',
                    data: [],
                    borderColor: '#ffd93d',
                    backgroundColor: 'rgba(255,217,61,0.1)',
                    borderWidth: 2,
                    tension: 0.3,
                    fill: true,
                    pointRadius: 3,
                },
                {
                    label: 'Pressure Score',
                    data: [],
                    borderColor: '#a66cff',
                    backgroundColor: 'rgba(166,108,255,0.1)',
                    borderWidth: 2,
                    tension: 0.3,
                    fill: true,
                    pointRadius: 3,
                    yAxisID: 'y1',
                },
            ],
        },
        options: {
            ...chartDefaults,
            scales: {
                ...chartDefaults.scales,
                y: { ...chartDefaults.scales.y, position: 'left', title: { display: true, text: '°C', color: '#999' } },
                y1: { position: 'right', grid: { drawOnChartArea: false }, ticks: { color: '#a66cff' }, title: { display: true, text: 'score', color: '#a66cff' } },
            },
        },
    });
}

/**
 * Update the status banner based on prediction.
 */
function updateStatus(status, confidence) {
    els.statusValue.textContent = status || '—';
    els.confidenceValue.textContent = confidence ? (confidence * 100).toFixed(1) + '%' : '—';

    // Remove all status classes
    els.statusBanner.classList.remove('status-normal', 'status-warning', 'status-critical');

    if (!status) return;

    const cls = status.toLowerCase();
    if (cls === 'normal') {
        els.statusBanner.classList.add('status-normal');
    } else if (cls === 'warning') {
        els.statusBanner.classList.add('status-warning');
    } else if (cls === 'critical') {
        els.statusBanner.classList.add('status-critical');
    }
}

/**
 * Update the sensor cards with latest values.
 */
function updateSensorCards(data) {
    els.heartRate.textContent = data.HeartRate != null ? data.HeartRate.toFixed(1) : '—';
    els.spo2.textContent = data.SpO2 != null ? data.SpO2.toFixed(1) : '—';
    els.temperature.textContent = data.Temperature != null ? data.Temperature.toFixed(1) : '—';
    els.pressureScore.textContent = data.Pressure_Score != null ? data.Pressure_Score.toFixed(0) : '—';
    els.activityLevel.textContent = data.Activity_Level != null ? data.Activity_Level.toFixed(2) : '—';
    els.edaMoisture.textContent = data.EDA_Moisture != null ? data.EDA_Moisture.toFixed(1) : '—';
}

/**
 * Update charts with history data.
 */
function updateCharts(historyData) {
    if (!historyData || historyData.length === 0) return;

    const labels = historyData.map(r => {
        const t = r.timestamp || '';
        // Extract time portion only
        return t.length > 10 ? t.slice(11, 19) : t;
    });

    // Heart chart
    heartChart.data.labels = labels;
    heartChart.data.datasets[0].data = historyData.map(r => r.HeartRate);
    heartChart.data.datasets[1].data = historyData.map(r => r.SpO2);
    heartChart.update('none');

    // Temp chart
    tempChart.data.labels = labels;
    tempChart.data.datasets[0].data = historyData.map(r => r.Temperature);
    tempChart.data.datasets[1].data = historyData.map(r => r.Pressure_Score);
    tempChart.update('none');
}

/**
 * Update the readings table.
 */
function updateTable(historyData) {
    if (!historyData || historyData.length === 0) {
        els.readingsBody.innerHTML = '<tr><td colspan="9" class="no-data">No readings yet. Waiting for ESP32 data...</td></tr>';
        return;
    }

    // Show most recent first, limited to 10 rows
    const rows = historyData.slice().reverse().slice(0, 10);
    els.readingsBody.innerHTML = rows.map(r => {
        const status = r.predicted_status || '—';
        const statusClass = status.toLowerCase();
        const confidence = r.confidence != null ? (r.confidence * 100).toFixed(1) + '%' : '—';
        const time = r.timestamp ? r.timestamp.slice(11, 19) : '—';
        return `<tr>
            <td>${time}</td>
            <td>${r.HeartRate != null ? r.HeartRate.toFixed(1) : '—'}</td>
            <td>${r.SpO2 != null ? r.SpO2.toFixed(1) : '—'}</td>
            <td>${r.Temperature != null ? r.Temperature.toFixed(1) : '—'}</td>
            <td>${r.EDA_Moisture != null ? r.EDA_Moisture.toFixed(1) : '—'}</td>
            <td>${r.Pressure_Score != null ? r.Pressure_Score.toFixed(0) : '—'}</td>
            <td>${r.Activity_Level != null ? r.Activity_Level.toFixed(2) : '—'}</td>
            <td><span class="status-badge ${statusClass}">${status}</span></td>
            <td>${confidence}</td>
        </tr>`;
    }).join('');
}

/**
 * Set connection status indicator.
 */
function setConnected(connected) {
    els.statusDot.className = 'status-dot ' + (connected ? 'online' : 'offline');
    els.statusText.textContent = connected ? 'Connected' : 'Disconnected — waiting for data...';
}

/**
 * Fetch latest reading and update dashboard.
 */
async function fetchLatest() {
    try {
        const res = await fetch('/api/latest');
        if (!res.ok) throw new Error('No data');
        const data = await res.json();

        setConnected(true);
        updateStatus(data.predicted_status, data.confidence);
        updateSensorCards(data);
    } catch (err) {
        setConnected(false);
    }
}

/**
 * Fetch history and update charts + table.
 */
async function fetchHistory() {
    try {
        const res = await fetch(`/api/history?n=${CHART_HISTORY_COUNT}`);
        if (!res.ok) throw new Error('No history');
        const data = await res.json();

        updateCharts(data);
        updateTable(data);
    } catch (err) {
        // Keep current state
    }
}

/**
 * Main poll function.
 */
async function poll() {
    await fetchLatest();
    await fetchHistory();
}

// -- Initialize --
initCharts();
poll(); // immediate first fetch
setInterval(poll, POLL_INTERVAL);