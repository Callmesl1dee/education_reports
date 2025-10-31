/**
 * JavaScript для страницы аналитики
 */

let aspectChart, criticalityChart;

// Загрузка списка батчей
async function loadBatches() {
    try {
        const response = await fetch('/api/batches');
        const data = await response.json();
        
        const select = document.getElementById('batch-select');
        
        data.batches.forEach(batch => {
            const option = document.createElement('option');
            option.value = batch.id;
            option.textContent = `${batch.id} (${batch.review_count} отзывов)`;
            select.appendChild(option);
        });
        
    } catch (error) {
        console.error('Ошибка загрузки батчей:', error);
    }
}

// Загрузка аналитики
async function loadAnalytics() {
    try {
        const batchId = document.getElementById('batch-select').value;
        const params = batchId ? `?batch_id=${batchId}` : '';
        
        const response = await fetch(`/api/metrics${params}`);
        const metrics = await response.json();
        
        // Обновление графиков
        updateAspectChart(metrics.aspect_distribution);
        updateCriticalityChart(metrics.criticality_distribution);
        updateTopIssues(metrics.top_issues);
        
    } catch (error) {
        console.error('Ошибка загрузки аналитики:', error);
    }
}

// График распределения по темам
function updateAspectChart(distribution) {
    const ctx = document.getElementById('aspectChart').getContext('2d');
    
    const labels = Object.keys(distribution);
    const data = Object.values(distribution);
    
    if (aspectChart) {
        aspectChart.destroy();
    }
    
    aspectChart = new Chart(ctx, {
        type: 'bar',
        data: {
            labels: labels,
            datasets: [{
                label: 'Количество отзывов',
                data: data,
                backgroundColor: [
                    'rgba(59, 130, 246, 0.5)',
                    'rgba(16, 185, 129, 0.5)',
                    'rgba(245, 158, 11, 0.5)',
                    'rgba(239, 68, 68, 0.5)',
                    'rgba(139, 92, 246, 0.5)'
                ],
                borderColor: [
                    'rgba(59, 130, 246, 1)',
                    'rgba(16, 185, 129, 1)',
                    'rgba(245, 158, 11, 1)',
                    'rgba(239, 68, 68, 1)',
                    'rgba(139, 92, 246, 1)'
                ],
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            scales: {
                y: {
                    beginAtZero: true,
                    ticks: {
                        stepSize: 1
                    }
                }
            }
        }
    });
}

// График распределения по критичности
function updateCriticalityChart(distribution) {
    const ctx = document.getElementById('criticalityChart').getContext('2d');
    
    const labels = ['Низкая', 'Средняя', 'Высокая'];
    const data = [
        distribution.low || 0,
        distribution.medium || 0,
        distribution.high || 0
    ];
    
    if (criticalityChart) {
        criticalityChart.destroy();
    }
    
    criticalityChart = new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: labels,
            datasets: [{
                data: data,
                backgroundColor: [
                    'rgba(156, 163, 175, 0.5)',
                    'rgba(251, 146, 60, 0.5)',
                    'rgba(239, 68, 68, 0.5)'
                ],
                borderColor: [
                    'rgba(156, 163, 175, 1)',
                    'rgba(251, 146, 60, 1)',
                    'rgba(239, 68, 68, 1)'
                ],
                borderWidth: 1
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: true,
            plugins: {
                legend: {
                    position: 'right'
                }
            }
        }
    });
}

// Отображение топ-проблем
function updateTopIssues(issues) {
    const container = document.getElementById('top-issues');
    
    if (!issues || issues.length === 0) {
        container.innerHTML = '<p class="text-gray-500">Негативных отзывов не найдено</p>';
        return;
    }
    
    const html = issues.map((issue, index) => `
        <div class="flex items-center justify-between p-4 bg-gray-50 rounded-lg">
            <div class="flex items-center gap-4">
                <span class="text-2xl font-bold text-gray-400">${index + 1}</span>
                <div>
                    <p class="font-medium text-gray-900">${issue.aspect}</p>
                    <p class="text-sm text-gray-500">Негативных отзывов: ${issue.count}</p>
                </div>
            </div>
            <div class="text-right">
                <span class="inline-block px-3 py-1 bg-red-100 text-red-800 rounded-full text-sm font-medium">
                    Проблема
                </span>
            </div>
        </div>
    `).join('');
    
    container.innerHTML = html;
}

// Инициализация при загрузке страницы
document.addEventListener('DOMContentLoaded', function() {
    loadBatches();
    loadAnalytics();
});
