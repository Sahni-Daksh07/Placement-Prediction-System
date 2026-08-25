/**
 * Chart.js Visualizations for Student & Administrator Dashboards
 */

function renderStudentPredictionChart(canvasId, labels, dataPoints) {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;

    new Chart(ctx, {
        type: 'line',
        data: {
            labels: labels && labels.length ? labels : ['Assessment 1'],
            datasets: [{
                label: 'Placement Probability (%)',
                data: dataPoints && dataPoints.length ? dataPoints : [0],
                borderColor: '#3b82f6',
                backgroundColor: 'rgba(59, 130, 246, 0.1)',
                borderWidth: 3,
                fill: true,
                tension: 0.35,
                pointBackgroundColor: '#2563eb',
                pointBorderColor: '#ffffff',
                pointBorderWidth: 2,
                pointRadius: 5,
                pointHoverRadius: 7
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: (context) => `Placement Probability: ${context.parsed.y}%`
                    }
                }
            },
            scales: {
                y: {
                    min: 0,
                    max: 100,
                    grid: { color: '#f1f5f9' },
                    ticks: {
                        callback: (value) => `${value}%`
                    }
                },
                x: {
                    grid: { display: false }
                }
            }
        }
    });
}

function renderAdminCharts(config) {
    // 1. Branch Distribution Chart
    const branchCtx = document.getElementById('adminBranchChart');
    if (branchCtx && config.branchLabels) {
        new Chart(branchCtx, {
            type: 'doughnut',
            data: {
                labels: config.branchLabels,
                datasets: [{
                    data: config.branchValues,
                    backgroundColor: [
                        '#3b82f6', '#6366f1', '#10b981', '#f59e0b', '#ec4899', '#8b5cf6', '#06b6d4'
                    ],
                    borderWidth: 2,
                    borderColor: '#ffffff'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { position: 'bottom' }
                }
            }
        });
    }

    // 2. Readiness Breakdown Chart
    const readinessCtx = document.getElementById('adminReadinessChart');
    if (readinessCtx && config.readinessLabels) {
        new Chart(readinessCtx, {
            type: 'pie',
            data: {
                labels: config.readinessLabels,
                datasets: [{
                    data: config.readinessValues,
                    backgroundColor: [
                        '#ef4444', // Low
                        '#f59e0b', // Moderate
                        '#0ea5e9', // High
                        '#10b981'  // Excellent
                    ],
                    borderWidth: 2,
                    borderColor: '#ffffff'
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { position: 'bottom' }
                }
            }
        });
    }

    // 3. In-Demand Skills Bar Chart
    const skillsCtx = document.getElementById('adminSkillsChart');
    if (skillsCtx && config.skillLabels) {
        new Chart(skillsCtx, {
            type: 'bar',
            data: {
                labels: config.skillLabels,
                datasets: [{
                    label: 'Recruiter Demand Count',
                    data: config.skillValues,
                    backgroundColor: '#4f46e5',
                    borderRadius: 6
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: { display: false }
                },
                scales: {
                    y: {
                        beginAtZero: true,
                        ticks: { stepSize: 1 }
                    },
                    x: {
                        grid: { display: false }
                    }
                }
            }
        });
    }
}
