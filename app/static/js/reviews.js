/**
 * JavaScript для страницы отзывов
 */

let currentPage = 1;
const perPage = 20;

// Загрузка отзывов
async function loadReviews(page = 1) {
    try {
        const sentiment = document.getElementById('filter-sentiment').value;
        const aspect = document.getElementById('filter-aspect').value;
        const rating = document.getElementById('filter-rating').value;
        
        const params = new URLSearchParams({
            page: page,
            per_page: perPage
        });
        
        if (sentiment) params.append('sentiment', sentiment);
        if (aspect) params.append('aspect', aspect);
        if (rating) params.append('rating', rating);
        
        const response = await fetch(`/api/reviews?${params}`);
        const data = await response.json();
        
        if (data.reviews.length === 0) {
            document.getElementById('reviews-container').innerHTML = `
                <div class="text-center py-8">
                    <p class="text-gray-500">Отзывов не найдено</p>
                </div>
            `;
            document.getElementById('pagination').innerHTML = '';
            document.getElementById('total-count').textContent = '0';
            return;
        }
        
        displayReviews(data.reviews);
        displayPagination(data.page, data.pages, data.total);
        document.getElementById('total-count').textContent = data.total;
        
        currentPage = page;
        
    } catch (error) {
        console.error('Ошибка загрузки отзывов:', error);
        document.getElementById('reviews-container').innerHTML = `
            <div class="text-center py-8">
                <p class="text-red-500">Ошибка загрузки отзывов</p>
            </div>
        `;
    }
}

// Отображение отзывов
function displayReviews(reviews) {
    const container = document.getElementById('reviews-container');
    
    const html = `
        <table class="min-w-full divide-y divide-gray-200">
            <thead class="bg-gray-50">
                <tr>
                    <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Оценка</th>
                    <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Текст</th>
                    <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Тема</th>
                    <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Тональность</th>
                    <th class="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase">Критичность</th>
                </tr>
            </thead>
            <tbody class="bg-white divide-y divide-gray-200">
                ${reviews.map(review => `
                    <tr class="hover:bg-gray-50">
                        <td class="px-6 py-4 whitespace-nowrap">
                            <span class="text-yellow-500">${'★'.repeat(review.rating)}</span>
                        </td>
                        <td class="px-6 py-4">
                            <p class="text-sm text-gray-900">${review.text}</p>
                        </td>
                        <td class="px-6 py-4 whitespace-nowrap">
                            <span class="text-sm text-gray-600">${review.aspect}</span>
                        </td>
                        <td class="px-6 py-4 whitespace-nowrap">
                            <span class="px-2 py-1 text-xs rounded ${getSentimentClass(review.sentiment)}">
                                ${getSentimentLabel(review.sentiment)}
                            </span>
                        </td>
                        <td class="px-6 py-4 whitespace-nowrap">
                            <span class="px-2 py-1 text-xs rounded ${getCriticalityClass(review.criticality)}">
                                ${getCriticalityLabel(review.criticality)}
                            </span>
                        </td>
                    </tr>
                `).join('')}
            </tbody>
        </table>
    `;
    
    container.innerHTML = html;
}

// Отображение пагинации
function displayPagination(currentPage, totalPages, totalItems) {
    const container = document.getElementById('pagination');
    
    if (totalPages <= 1) {
        container.innerHTML = '';
        return;
    }
    
    let html = '<div class="flex items-center gap-2">';
    
    // Кнопка "Назад"
    if (currentPage > 1) {
        html += `<button onclick="loadReviews(${currentPage - 1})" class="px-3 py-1 bg-white border rounded hover:bg-gray-50">← Назад</button>`;
    }
    
    // Номера страниц
    const maxPages = 5;
    let startPage = Math.max(1, currentPage - Math.floor(maxPages / 2));
    let endPage = Math.min(totalPages, startPage + maxPages - 1);
    
    if (endPage - startPage < maxPages - 1) {
        startPage = Math.max(1, endPage - maxPages + 1);
    }
    
    for (let i = startPage; i <= endPage; i++) {
        const activeClass = i === currentPage ? 'bg-blue-600 text-white' : 'bg-white hover:bg-gray-50';
        html += `<button onclick="loadReviews(${i})" class="px-3 py-1 border rounded ${activeClass}">${i}</button>`;
    }
    
    // Кнопка "Вперед"
    if (currentPage < totalPages) {
        html += `<button onclick="loadReviews(${currentPage + 1})" class="px-3 py-1 bg-white border rounded hover:bg-gray-50">Вперед →</button>`;
    }
    
    html += '</div>';
    container.innerHTML = html;
}

// Применение фильтров
function applyFilters() {
    loadReviews(1);
}

// Сброс фильтров
function resetFilters() {
    document.getElementById('filter-sentiment').value = '';
    document.getElementById('filter-aspect').value = '';
    document.getElementById('filter-rating').value = '';
    loadReviews(1);
}

// Вспомогательные функции
function getSentimentClass(sentiment) {
    const classes = {
        'positive': 'bg-green-100 text-green-800',
        'neutral': 'bg-yellow-100 text-yellow-800',
        'negative': 'bg-red-100 text-red-800'
    };
    return classes[sentiment] || '';
}

function getSentimentLabel(sentiment) {
    const labels = {
        'positive': 'Позитивный',
        'neutral': 'Нейтральный',
        'negative': 'Негативный'
    };
    return labels[sentiment] || sentiment;
}

function getCriticalityClass(criticality) {
    const classes = {
        'low': 'bg-gray-100 text-gray-800',
        'medium': 'bg-orange-100 text-orange-800',
        'high': 'bg-red-100 text-red-800'
    };
    return classes[criticality] || '';
}

function getCriticalityLabel(criticality) {
    const labels = {
        'low': 'Низкая',
        'medium': 'Средняя',
        'high': 'Высокая'
    };
    return labels[criticality] || criticality;
}

// Загрузка при открытии страницы
document.addEventListener('DOMContentLoaded', function() {
    loadReviews(1);
});
