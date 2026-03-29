/**
 * Dashboard JavaScript — Chart.js and SocketIO Integration
 * Handles real-time chart updates and data visualization.
 * Developed by: Member 4
 */

let ratingDistChart, mealTypeChart, dayChart;

/* ========== Chart Color Palette ========== */
const chartColors = {
    primary: '#FF6B35',
    secondary: '#F7C948',
    accent: '#FF8E72',
    success: '#28C76F',
    info: '#00CFE8',
    danger: '#EA5455',
    warning: '#FF9F43',
    purple: '#7367F0',
    gradient1: ['rgba(255, 107, 53, 0.85)', 'rgba(247, 201, 72, 0.85)', 'rgba(255, 142, 114, 0.85)',
                'rgba(40, 199, 111, 0.85)', 'rgba(0, 207, 232, 0.85)'],
    gradient1Border: ['#FF6B35', '#F7C948', '#FF8E72', '#28C76F', '#00CFE8']
};

/* ========== Initialize All Charts ========== */
function initDashboardCharts(data) {
    Chart.defaults.font.family = "'Inter', sans-serif";
    Chart.defaults.color = '#495057';

    initRatingDistChart(data.ratingDistribution);
    initMealTypeChart(data.mealRatings);
    initDayChart(data.dayData);
}

/* ========== Rating Distribution Bar Chart ========== */
function initRatingDistChart(distribution) {
    const ctx = document.getElementById('ratingDistChart');
    if (!ctx) return;

    const labels = distribution.map(d => d.star + ' Star' + (d.star > 1 ? 's' : ''));
    const counts = distribution.map(d => d.count);

    ratingDistChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Number of Ratings',
                data: counts,
                backgroundColor: chartColors.gradient1,
                borderColor: chartColors.gradient1Border,
                borderWidth: 2,
                borderRadius: 8,
                borderSkipped: false
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: 'rgba(44, 62, 80, 0.9)',
                    titleFont: { weight: 'bold' },
                    padding: 12,
                    cornerRadius: 8
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    grid: { color: 'rgba(0,0,0,0.05)' },
                    ticks: { stepSize: 1 }
                },
                x: {
                    grid: { display: false }
                }
            }
        }
    });
}

/* ========== Meal Type Doughnut Chart ========== */
function initMealTypeChart(mealRatings) {
    const ctx = document.getElementById('mealTypeChart');
    if (!ctx) return;

    const labels = mealRatings.map(m => m.meal.charAt(0).toUpperCase() + m.meal.slice(1));
    const avgs = mealRatings.map(m => m.avg);
    const totals = mealRatings.map(m => m.total);

    mealTypeChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                label: 'Avg Rating',
                data: avgs,
                backgroundColor: chartColors.gradient1.slice(0, labels.length),
                borderColor: '#FFFFFF',
                borderWidth: 3,
                hoverOffset: 10
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom',
                    labels: { padding: 20, usePointStyle: true, pointStyle: 'circle' }
                },
                tooltip: {
                    backgroundColor: 'rgba(44, 62, 80, 0.9)',
                    padding: 12,
                    cornerRadius: 8,
                    callbacks: {
                        label: function (context) {
                            const idx = context.dataIndex;
                            return `${context.label}: ${context.raw}/5 (${totals[idx]} reviews)`;
                        }
                    }
                }
            },
            cutout: '55%'
        }
    });
}

/* ========== Day-wise Line Chart ========== */
function initDayChart(dayData) {
    const ctx = document.getElementById('dayChart');
    if (!ctx) return;

    const days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
    const avgs = days.map(d => dayData[d] ? dayData[d].avg : 0);

    dayChart = new Chart(ctx, {
        type: 'line',
        data: {
            labels: days.map(d => d.substring(0, 3)),
            datasets: [{
                label: 'Avg Rating',
                data: avgs,
                borderColor: chartColors.primary,
                backgroundColor: 'rgba(255, 107, 53, 0.1)',
                borderWidth: 3,
                fill: true,
                tension: 0.4,
                pointBackgroundColor: chartColors.primary,
                pointBorderColor: '#FFFFFF',
                pointBorderWidth: 2,
                pointRadius: 6,
                pointHoverRadius: 8
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: { display: false },
                tooltip: {
                    backgroundColor: 'rgba(44, 62, 80, 0.9)',
                    padding: 12,
                    cornerRadius: 8,
                    callbacks: {
                        label: function (context) {
                            const day = days[context.dataIndex];
                            const total = dayData[day] ? dayData[day].total : 0;
                            return `${context.raw}/5 (${total} reviews)`;
                        }
                    }
                }
            },
            scales: {
                y: {
                    min: 0,
                    max: 5,
                    grid: { color: 'rgba(0,0,0,0.05)' },
                    ticks: { stepSize: 1 }
                },
                x: {
                    grid: { display: false }
                }
            }
        }
    });
}

/* ========== SocketIO Real-Time Updates ========== */
function initSocketIO() {
    try {
        const socket = io();

        socket.on('connect', function () {
            console.log('🔌 SocketIO connected — Live updates enabled');
            const statusEl = document.getElementById('live-status');
            if (statusEl) statusEl.style.color = '#28C76F';
        });

        socket.on('disconnect', function () {
            console.log('❌ SocketIO disconnected');
            const statusEl = document.getElementById('live-status');
            if (statusEl) statusEl.style.color = '#EA5455';
        });

        // Listen for new feedback events
        socket.on('new_feedback', function (data) {
            console.log('📊 New feedback received:', data);
            showToast(`${data.user} rated "${data.menu_item}" — ${data.rating}⭐`, 'success');
            refreshDashboardData();
        });

        // Listen for updated feedback
        socket.on('feedback_updated', function (data) {
            console.log('✏️ Feedback updated:', data);
            showToast(`Feedback updated for "${data.menu_item}"`, 'info');
            refreshDashboardData();
        });

        // Listen for deleted feedback
        socket.on('feedback_deleted', function (data) {
            console.log('🗑️ Feedback deleted:', data);
            refreshDashboardData();
        });

        // Listen for low rating alerts
        socket.on('low_rating_alert', function (data) {
            console.log('⚠️ Low rating alert:', data);
            showToast(data.message, 'warning', 8000);

            // Request browser notification
            if (typeof requestNotificationPermission === 'function') {
                sendBrowserNotification(
                    'Low Rating Alert! ⚠️',
                    `${data.menu_item} has a rating of ${data.avg_rating}/5`
                );
            }
        });

    } catch (e) {
        console.log('SocketIO not available, running in static mode');
    }
}

/* ========== Refresh Dashboard Data via API ========== */
function refreshDashboardData() {
    fetch('/api/stats')
        .then(response => response.json())
        .then(data => {
            // Update stat cards
            const usersEl = document.getElementById('stat-users');
            const reviewsEl = document.getElementById('stat-reviews');
            const avgEl = document.getElementById('stat-avg');
            const itemsEl = document.getElementById('stat-items');

            if (usersEl) usersEl.textContent = data.total_users;
            if (reviewsEl) reviewsEl.textContent = data.total_feedbacks;
            if (avgEl) avgEl.textContent = data.avg_rating;
            if (itemsEl) itemsEl.textContent = data.total_menu_items;

            // Update rating distribution chart
            if (ratingDistChart && data.rating_distribution) {
                const newCounts = [1, 2, 3, 4, 5].map(s => data.rating_distribution[s] || 0);
                ratingDistChart.data.datasets[0].data = newCounts;
                ratingDistChart.update('none');
            }

            // Update meal averages chart
            if (mealTypeChart && data.meal_averages) {
                const meals = Object.keys(data.meal_averages);
                const avgs = meals.map(m => data.meal_averages[m]);
                mealTypeChart.data.labels = meals.map(m => m.charAt(0).toUpperCase() + m.slice(1));
                mealTypeChart.data.datasets[0].data = avgs;
                mealTypeChart.update('none');
            }

            // Update day chart
            if (dayChart && data.day_averages) {
                const days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];
                const dayAvgs = days.map(d => data.day_averages[d] || 0);
                dayChart.data.datasets[0].data = dayAvgs;
                dayChart.update('none');
            }
        })
        .catch(err => console.log('Could not refresh dashboard:', err));
}
