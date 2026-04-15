/**
 * Dashboard — metrics and charts
 */

const CATEGORY_COLORS = {
    billing: "#cfe2ff",
    technical: "#d1ecf1",
    general: "#e2e3e5",
    complaint: "#f8d7da",
    refund: "#d4edda",
    unknown: "#f5f5f5",
};

const PRIORITY_COLORS = {
    low: "#d4edda",
    medium: "#fff3cd",
    high: "#f8d7da",
    urgent: "#d32f2f",
};

let charts = {};

async function loadMetrics() {
    try {
        const res = await apiFetch("/api/v1/metrics");
        if (!res.ok) throw new Error("Failed to load metrics");
        const data = await res.json();
        renderKPIs(data);
        renderCharts(data);
    } catch (err) {
        console.error("Dashboard error:", err);
    }
}

function renderKPIs(data) {
    document.getElementById("totalEmails").textContent = data.total_emails ?? 0;
    document.getElementById("pendingReviews").textContent = data.pending_reviews ?? 0;
    document.getElementById("autoSent").textContent = data.auto_sent ?? 0;
    document.getElementById("totalReviewed").textContent = data.total_reviewed ?? 0;
    document.getElementById("approved").textContent = data.review_decisions?.approve ?? 0;
    document.getElementById("rejected").textContent = data.review_decisions?.reject ?? 0;
}

function renderCharts(data) {
    // Emails per day
    const days = data.emails_per_day || [];
    renderOrUpdate("emailsPerDayChart", {
        type: "bar",
        data: {
            labels: days.map((d) => d.date),
            datasets: [{
                label: "Emails",
                data: days.map((d) => d.count),
                backgroundColor: "#0066cc",
                borderRadius: 4,
            }],
        },
        options: {
            plugins: { legend: { display: false } },
            scales: { y: { beginAtZero: true, ticks: { stepSize: 1 } } },
        },
    });

    // By category
    const cats = data.by_category || [];
    renderOrUpdate("categoryChart", {
        type: "doughnut",
        data: {
            labels: cats.map((c) => c.category),
            datasets: [{
                data: cats.map((c) => c.count),
                backgroundColor: cats.map((c) => CATEGORY_COLORS[c.category] || "#e9ecef"),
                borderWidth: 1,
            }],
        },
        options: { plugins: { legend: { position: "right" } } },
    });

    // By priority
    const pris = data.by_priority || [];
    renderOrUpdate("priorityChart", {
        type: "doughnut",
        data: {
            labels: pris.map((p) => p.priority),
            datasets: [{
                data: pris.map((p) => p.count),
                backgroundColor: pris.map((p) => PRIORITY_COLORS[p.priority] || "#e9ecef"),
                borderWidth: 1,
            }],
        },
        options: { plugins: { legend: { position: "right" } } },
    });
}

function renderOrUpdate(canvasId, config) {
    if (charts[canvasId]) {
        charts[canvasId].destroy();
    }
    const ctx = document.getElementById(canvasId).getContext("2d");
    charts[canvasId] = new Chart(ctx, config);
}

// Add Dashboard link to other pages nav (done via HTML) — init
loadMetrics();
setInterval(loadMetrics, 30000);
