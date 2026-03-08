// Dashboard JS 
// Dashboard Specific JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Initialize charts if on dashboard
    if (document.getElementById('projectStatusChart')) {
        initProjectStatusChart();
    }
    
    if (document.getElementById('progressChart')) {
        initProgressChart();
    }
    
    // Real-time notifications
    if (document.getElementById('notificationBell')) {
        initNotifications();
    }
    
    // Project progress sliders
    document.querySelectorAll('.progress-slider').forEach(slider => {
        initProgressSlider(slider);
    });
    
    // Data tables with search
    document.querySelectorAll('.data-table').forEach(table => {
        initDataTable(table);
    });
    
    // Quick action buttons
    document.querySelectorAll('.quick-action').forEach(button => {
        button.addEventListener('click', handleQuickAction);
    });
    
    // Export functionality
    document.getElementById('exportData')?.addEventListener('click', exportDashboardData);
});

// Initialize project status chart
function initProjectStatusChart() {
    const ctx = document.getElementById('projectStatusChart').getContext('2d');
    
    // Get data from data attributes
    const chartData = JSON.parse(document.getElementById('projectStatusChart').dataset.chart || '{}');
    
    new Chart(ctx, {
        type: 'doughnut',
        data: {
            labels: chartData.labels || ['Not Started', 'In Progress', 'On Hold', 'Completed'],
            datasets: [{
                data: chartData.values || [5, 12, 3, 8],
                backgroundColor: [
                    '#6c757d',
                    '#0d6efd',
                    '#ffc107',
                    '#198754'
                ],
                borderWidth: 0
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom'
                }
            },
            cutout: '70%'
        }
    });
}

// Initialize progress chart
function initProgressChart() {
    const ctx = document.getElementById('progressChart').getContext('2d');
    
    new Chart(ctx, {
        type: 'line',
        data: {
            labels: ['Week 1', 'Week 2', 'Week 3', 'Week 4', 'Week 5', 'Week 6'],
            datasets: [{
                label: 'Planned Progress',
                data: [10, 25, 40, 55, 70, 85],
                borderColor: '#0d6efd',
                backgroundColor: 'rgba(13, 110, 253, 0.1)',
                tension: 0.4,
                fill: true
            }, {
                label: 'Actual Progress',
                data: [8, 22, 38, 52, 68, 82],
                borderColor: '#198754',
                backgroundColor: 'rgba(25, 135, 84, 0.1)',
                tension: 0.4,
                fill: true
            }]
        },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
                legend: {
                    position: 'bottom'
                }
            },
            scales: {
                y: {
                    beginAtZero: true,
                    max: 100,
                    ticks: {
                        callback: function(value) {
                            return value + '%';
                        }
                    }
                }
            }
        }
    });
}

// Initialize progress slider
function initProgressSlider(slider) {
    const input = slider.querySelector('input[type="range"]');
    const valueDisplay = slider.querySelector('.progress-value');
    const progressBar = slider.querySelector('.progress-bar');
    
    if (input && valueDisplay) {
        // Update on input
        input.addEventListener('input', function() {
            valueDisplay.textContent = this.value + '%';
            if (progressBar) {
                progressBar.style.width = this.value + '%';
            }
        });
        
        // Update on change
        input.addEventListener('change', function() {
            updateProjectProgress(this.dataset.projectId, this.value);
        });
    }
}

// Update project progress via AJAX
async function updateProjectProgress(projectId, progress) {
    try {
        const response = await ajaxRequest(`/dashboard/projects/${projectId}/update-progress/`, 'POST', {
            progress: progress
        });
        
        if (response.success) {
            showToast('Progress updated successfully!', 'success');
        } else {
            showToast('Failed to update progress', 'error');
        }
    } catch (error) {
        showToast('An error occurred', 'error');
    }
}

// Initialize notifications
function initNotifications() {
    // Check for new notifications every 30 seconds
    setInterval(checkNotifications, 30000);
    
    // Mark as read on click
    document.querySelectorAll('.notification-item').forEach(item => {
        item.addEventListener('click', markNotificationAsRead);
    });
}

// Check for new notifications
async function checkNotifications() {
    try {
        const response = await ajaxRequest('/dashboard/notifications/check/', 'GET');
        
        if (response.count > 0) {
            updateNotificationBadge(response.count);
            
            // Show notification toast
            showToast(`You have ${response.count} new notification(s)`, 'info');
        }
    } catch (error) {
        console.error('Failed to check notifications:', error);
    }
}

// Update notification badge
function updateNotificationBadge(count) {
    const badge = document.querySelector('.notification-badge');
    if (badge) {
        badge.textContent = count;
        badge.classList.remove('d-none');
    }
}

// Mark notification as read
async function markNotificationAsRead(e) {
    const notificationId = this.dataset.notificationId;
    
    try {
        await ajaxRequest(`/dashboard/notifications/${notificationId}/read/`, 'POST');
        this.classList.remove('unread');
        
        // Update badge count
        const unreadCount = document.querySelectorAll('.notification-item.unread').length;
        updateNotificationBadge(unreadCount);
    } catch (error) {
        console.error('Failed to mark notification as read:', error);
    }
}

// Initialize data table with search
function initDataTable(table) {
    const searchInput = table.querySelector('.table-search');
    const rows = table.querySelectorAll('tbody tr');
    
    if (searchInput) {
        searchInput.addEventListener('input', debounce(function() {
            const searchTerm = this.value.toLowerCase();
            
            rows.forEach(row => {
                const text = row.textContent.toLowerCase();
                if (text.includes(searchTerm)) {
                    row.style.display = '';
                } else {
                    row.style.display = 'none';
                }
            });
        }, 300));
    }
}

// Handle quick actions
function handleQuickAction(e) {
    const action = this.dataset.action;
    const target = this.dataset.target;
    
    switch(action) {
        case 'refresh':
            refreshWidget(target);
            break;
        case 'expand':
            expandWidget(target);
            break;
        case 'export':
            exportWidgetData(target);
            break;
    }
}

// Refresh widget
async function refreshWidget(widgetId) {
    const widget = document.getElementById(widgetId);
    if (!widget) return;
    
    // Show loading
    const loading = showLoading();
    
    try {
        const response = await ajaxRequest(`/dashboard/widgets/${widgetId}/refresh/`, 'GET');
        
        if (response.html) {
            widget.innerHTML = response.html;
        }
    } catch (error) {
        showToast('Failed to refresh widget', 'error');
    } finally {
        hideLoading(loading);
    }
}

// Export dashboard data
async function exportDashboardData() {
    const format = document.getElementById('exportFormat')?.value || 'csv';
    
    try {
        const response = await ajaxRequest(`/dashboard/export/?format=${format}`, 'GET');
        
        if (response.url) {
            window.location.href = response.url;
        }
    } catch (error) {
        showToast('Failed to export data', 'error');
    }
}

// Widget expansion
function expandWidget(widgetId) {
    const widget = document.getElementById(widgetId);
    if (widget) {
        widget.classList.toggle('expanded');
        
        // Trigger resize for charts
        window.dispatchEvent(new Event('resize'));
    }
}

// Export widget data
function exportWidgetData(widgetId) {
    const widget = document.getElementById(widgetId);
    if (!widget) return;
    
    const data = {
        widget: widgetId,
        title: widget.querySelector('.card-title')?.textContent,
        data: extractWidgetData(widget)
    };
    
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    
    const a = document.createElement('a');
    a.href = url;
    a.download = `widget-${widgetId}-${new Date().toISOString()}.json`;
    a.click();
    
    URL.revokeObjectURL(url);
}

// Extract data from widget
function extractWidgetData(widget) {
    const data = {};
    
    // Extract table data
    const table = widget.querySelector('table');
    if (table) {
        data.table = [];
        const headers = [];
        
        table.querySelectorAll('thead th').forEach(th => {
            headers.push(th.textContent);
        });
        
        table.querySelectorAll('tbody tr').forEach(row => {
            const rowData = {};
            row.querySelectorAll('td').forEach((td, index) => {
                rowData[headers[index] || `col${index}`] = td.textContent.trim();
            });
            data.table.push(rowData);
        });
    }
    
    // Extract chart data
    const chart = widget.querySelector('canvas');
    if (chart && chart.chart) {
        data.chart = chart.chart.data;
    }
    
    return data;
}

// Filter dashboard by date range
function filterByDateRange(startDate, endDate) {
    const filters = {
        start_date: startDate,
        end_date: endDate
    };
    
    // Reload dashboard with filters
    window.location.href = updateQueryStringParameter(window.location.href, filters);
}

// Update query string parameters
function updateQueryStringParameter(uri, params) {
    const url = new URL(uri);
    
    Object.keys(params).forEach(key => {
        if (params[key]) {
            url.searchParams.set(key, params[key]);
        } else {
            url.searchParams.delete(key);
        }
    });
    
    return url.toString();
}

// Toggle sidebar on mobile
function toggleSidebar() {
    const sidebar = document.querySelector('.dashboard-sidebar');
    if (sidebar) {
        sidebar.classList.toggle('show');
    }
}

// Initialize drag-and-drop for dashboard widgets
function initDashboardDragDrop() {
    const widgets = document.querySelectorAll('.dashboard-widget');
    
    widgets.forEach(widget => {
        widget.setAttribute('draggable', 'true');
        
        widget.addEventListener('dragstart', handleDragStart);
        widget.addEventListener('dragend', handleDragEnd);
        widget.addEventListener('dragover', handleDragOver);
        widget.addEventListener('drop', handleDrop);
    });
}

function handleDragStart(e) {
    this.classList.add('dragging');
    e.dataTransfer.setData('text/plain', this.id);
}

function handleDragEnd(e) {
    this.classList.remove('dragging');
}

function handleDragOver(e) {
    e.preventDefault();
}

function handleDrop(e) {
    e.preventDefault();
    const id = e.dataTransfer.getData('text/plain');
    const draggable = document.getElementById(id);
    
    if (draggable && draggable !== this) {
        const parent = this.parentNode;
        const children = Array.from(parent.children);
        const fromIndex = children.indexOf(draggable);
        const toIndex = children.indexOf(this);
        
        if (fromIndex < toIndex) {
            parent.insertBefore(draggable, this.nextSibling);
        } else {
            parent.insertBefore(draggable, this);
        }
        
        // Save layout preference
        saveDashboardLayout();
    }
}

// Save dashboard layout
async function saveDashboardLayout() {
    const widgets = document.querySelectorAll('.dashboard-widget');
    const layout = Array.from(widgets).map(w => w.id);
    
    try {
        await ajaxRequest('/dashboard/save-layout/', 'POST', { layout });
    } catch (error) {
        console.error('Failed to save layout:', error);
    }
}

// Initialize dashboard on load
document.addEventListener('DOMContentLoaded', function() {
    // Initialize drag-drop if on dashboard
    if (document.querySelector('.dashboard-widget')) {
        initDashboardDragDrop();
    }
    
    // Add mobile sidebar toggle
    if (window.innerWidth <= 768) {
        const toggleBtn = document.createElement('button');
        toggleBtn.className = 'btn btn-primary d-md-none position-fixed';
        toggleBtn.style.cssText = 'bottom: 20px; right: 20px; z-index: 1000; border-radius: 50%; width: 56px; height: 56px;';
        toggleBtn.innerHTML = '<i class="fas fa-bars"></i>';
        toggleBtn.onclick = toggleSidebar;
        document.body.appendChild(toggleBtn);
    }
});