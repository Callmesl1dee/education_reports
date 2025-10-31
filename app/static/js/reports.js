/**
 * JavaScript для страницы отчетов
 */

// Загрузка списка батчей
async function loadBatches() {
    try {
        const response = await fetch('/api/batches');
        const data = await response.json();
        
        const select = document.getElementById('report-batch-select');
        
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

// Генерация отчета
async function generateReport() {
    try {
        const batchId = document.getElementById('report-batch-select').value;
        
        const response = await fetch('/api/reports/generate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ batch_id: batchId || null })
        });
        
        const data = await response.json();
        
        if (response.ok) {
            alert('Отчет успешно сгенерирован!');
            loadReports();
        } else {
            alert('Ошибка: ' + (data.error || 'Неизвестная ошибка'));
        }
    } catch (error) {
        console.error('Ошибка:', error);
        alert('Ошибка при генерации отчета');
    }
}

// Загрузка списка отчетов
async function loadReports() {
    try {
        const response = await fetch('/api/reports');
        const data = await response.json();
        
        const container = document.getElementById('reports-container');
        
        if (!data.reports || data.reports.length === 0) {
            container.innerHTML = '<p class="text-gray-500 text-center py-8">Отчетов пока нет. Сгенерируйте первый отчет!</p>';
            return;
        }
        
        const html = `
            <div class="space-y-4">
                ${data.reports.map(report => `
                    <div class="border rounded-lg p-4 hover:bg-gray-50">
                        <div class="flex justify-between items-start">
                            <div>
                                <h3 class="font-medium text-gray-900">${report.filename}</h3>
                                <p class="text-sm text-gray-500 mt-1">
                                    Батч: ${report.batch_id || 'Все отзывы'}
                                </p>
                                <p class="text-sm text-gray-500">
                                    Создан: ${new Date(report.generated_at).toLocaleString('ru-RU')}
                                </p>
                            </div>
                            <div class="flex gap-2">
                                <a href="${report.file_path}" download class="px-4 py-2 bg-blue-600 text-white rounded hover:bg-blue-700">
                                    Скачать PDF
                                </a>
                            </div>
                        </div>
                    </div>
                `).join('')}
            </div>
        `;
        
        container.innerHTML = html;
        
    } catch (error) {
        console.error('Ошибка загрузки отчетов:', error);
        document.getElementById('reports-container').innerHTML = 
            '<p class="text-red-500 text-center py-8">Ошибка загрузки отчетов</p>';
    }
}

// Инициализация при загрузке страницы
document.addEventListener('DOMContentLoaded', function() {
    loadBatches();
    loadReports();
});
