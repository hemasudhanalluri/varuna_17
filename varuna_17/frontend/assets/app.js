const API_BASE = `${window.location.origin}/api`;

let levelChart;
let flowChart;

async function fetchDashboard() {
    const response = await fetch(`${API_BASE}/dashboard?limit=48`);
    if (!response.ok) {
        throw new Error("Unable to load dashboard data");
    }
    return response.json();
}

function renderSummary(summary) {
    document.getElementById("sensor-id").textContent = `Sensor: ${summary.sensor_id}`;
    document.getElementById("last-updated").textContent = `Updated: ${summary.latest_timestamp}`;
    document.getElementById("water-level").textContent = summary.water_level_m.toFixed(2);
    document.getElementById("aquifer-health").textContent = summary.aquifer_health_index.toFixed(1);
    document.getElementById("recharge-extraction").textContent = `${summary.recharge_mm.toFixed(1)} / ${summary.extraction_mm.toFixed(1)}`;
    document.getElementById("trend").textContent = `Trend: ${summary.trend}`;
    document.getElementById("smoothed-level").textContent = `${summary.smoothed_level_m.toFixed(2)} m`;
    document.getElementById("daily-change").textContent = `${summary.change_last_day_m.toFixed(2)} m`;
    document.getElementById("battery").textContent = `${summary.battery_v.toFixed(2)} V`;
    document.getElementById("temperature").textContent = `${summary.temperature_c.toFixed(1)} C`;

    const statusPill = document.getElementById("status-pill");
    statusPill.textContent = summary.status;
    statusPill.className = `status-pill ${summary.status.toLowerCase()}`;
}

function renderAlerts(alerts) {
    const banner = document.getElementById("alert-banner");
    if (!alerts.length) {
        banner.className = "alert-banner hidden";
        banner.textContent = "";
        return;
    }

    const primary = alerts[0];
    banner.className = `alert-banner ${primary.severity}`;
    banner.textContent = `${primary.title}: ${primary.message}`;
}

function renderTable(readings) {
    const body = document.getElementById("readings-body");
    body.innerHTML = readings
        .slice()
        .reverse()
        .map(
            (row) => `
                <tr>
                    <td>${row.timestamp}</td>
                    <td>${Number(row.water_level_m).toFixed(2)}</td>
                    <td>${Number(row.recharge_mm).toFixed(2)}</td>
                    <td>${Number(row.extraction_mm).toFixed(2)}</td>
                </tr>
            `
        )
        .join("");
}

function renderLevelChart(timeseries, thresholds) {
    const data = {
        labels: timeseries.timestamps,
        datasets: [
            {
                label: "Water Level (m)",
                data: timeseries.water_level_m,
                borderColor: "#195c72",
                backgroundColor: "rgba(25, 92, 114, 0.15)",
                fill: true,
                tension: 0.35,
            },
            {
                label: "Smoothed Level (m)",
                data: timeseries.smoothed_level_m,
                borderColor: "#2f7d4b",
                borderDash: [6, 6],
                pointRadius: 0,
                tension: 0.3,
            },
            {
                label: "Warning Threshold",
                data: timeseries.timestamps.map(() => thresholds.warning_m),
                borderColor: "#d98324",
                pointRadius: 0,
                borderDash: [4, 4],
            },
            {
                label: "Critical Threshold",
                data: timeseries.timestamps.map(() => thresholds.critical_m),
                borderColor: "#b93a32",
                pointRadius: 0,
                borderDash: [3, 3],
            },
        ],
    };

    if (levelChart) {
        levelChart.data = data;
        levelChart.update();
        return;
    }

    levelChart = new Chart(document.getElementById("level-chart"), {
        type: "line",
        data,
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: "bottom" },
            },
            scales: {
                x: { ticks: { maxTicksLimit: 8 } },
                y: { beginAtZero: false },
            },
        },
    });
}

function renderFlowChart(timeseries) {
    const data = {
        labels: timeseries.timestamps,
        datasets: [
            {
                type: "bar",
                label: "Recharge (mm)",
                data: timeseries.recharge_mm,
                backgroundColor: "rgba(47, 125, 75, 0.55)",
            },
            {
                type: "line",
                label: "Extraction (mm)",
                data: timeseries.extraction_mm,
                borderColor: "#b93a32",
                backgroundColor: "#b93a32",
                tension: 0.25,
            },
        ],
    };

    if (flowChart) {
        flowChart.data = data;
        flowChart.update();
        return;
    }

    flowChart = new Chart(document.getElementById("flow-chart"), {
        data,
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { position: "bottom" },
            },
            scales: {
                x: { ticks: { maxTicksLimit: 8 } },
                y: { beginAtZero: true },
            },
        },
    });
}

async function refreshDashboard() {
    try {
        const payload = await fetchDashboard();
        renderSummary(payload.summary);
        renderAlerts(payload.alerts);
        renderTable(payload.latest_readings);
        renderLevelChart(payload.timeseries, payload.thresholds);
        renderFlowChart(payload.timeseries);
    } catch (error) {
        const banner = document.getElementById("alert-banner");
        banner.className = "alert-banner critical";
        banner.textContent = error.message;
    }
}

async function simulateReading() {
    await fetch(`${API_BASE}/simulate`, { method: "POST" });
    await refreshDashboard();
}

document.getElementById("simulate-btn").addEventListener("click", simulateReading);

refreshDashboard();
window.setInterval(refreshDashboard, 5000);
