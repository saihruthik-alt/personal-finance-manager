/**
 * SmartFinance - Interactive Charts Client Script (Chart.js)
 */

document.addEventListener("DOMContentLoaded", () => {
    const monthSelect = document.getElementById("filter-month");
    const yearSelect = document.getElementById("filter-year");
    const loadBtn = document.getElementById("btn-load-report");
    const pdfBtn = document.getElementById("btn-export-pdf");
    
    const noDataPanel = document.getElementById("no-data-msg");
    const chartsPanel = document.getElementById("charts-pane");
    
    // Matplotlib alternatives Chart instances
    let pieChartInstance = null;
    let barChartInstance = null;
    
    // Core Fetch & Drawing pipeline
    const fetchAndRenderCharts = async () => {
        const month = monthSelect.value;
        const year = yearSelect.value;
        
        try {
            const response = await fetch(`/api/reports-data?month=${month}&year=${year}`);
            if (!response.ok) throw new Error("Database fetch error");
            
            const data = await response.json();
            
            const income = data.summary.income || 0;
            const expense = data.summary.expense || 0;
            const expenseCategories = data.expense_categories || [];
            const expenseAmounts = data.expense_amounts || [];
            
            // Check for empty data states
            if (income === 0 && expense === 0 && expenseCategories.length === 0) {
                noDataPanel.style.display = "block";
                chartsPanel.style.display = "none";
                return;
            }
            
            noDataPanel.style.display = "none";
            chartsPanel.style.display = "grid";
            
            // Render 1: Pie Chart (Category Spreads)
            renderPieChart(expenseCategories, expenseAmounts);
            
            // Render 2: Bar Chart (Income vs Expense Cashflow)
            renderBarChart(income, expense);
            
        } catch (error) {
            console.error("Error loading charts:", error);
        }
    };
    
    const renderPieChart = (categories, amounts) => {
        const ctx = document.getElementById("chart-pie").getContext("2d");
        
        if (pieChartInstance) {
            pieChartInstance.destroy();
        }
        
        if (categories.length === 0) {
            // Draw empty canvas overlay text or handle it
            // Simple placeholder is sufficient since there are no category expenses
            categories = ["No Expenses"];
            amounts = [0];
        }
        
        pieChartInstance = new Chart(ctx, {
            type: 'doughnut',
            data: {
                labels: categories,
                datasets: [{
                    data: amounts,
                    backgroundColor: [
                        '#38BDF8', '#10B981', '#EF4444', '#F59E0B', 
                        '#8B5CF6', '#EC4899', '#FBBF24', '#06B6D4'
                    ],
                    borderColor: '#1E293B',
                    borderWidth: 2
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                plugins: {
                    legend: {
                        position: 'right',
                        labels: {
                            color: '#F1F5F9',
                            font: { family: 'Inter', size: 12 }
                        }
                    },
                    tooltip: {
                        callbacks: {
                            label: (context) => ` $${context.raw.toFixed(2)}`
                        }
                    }
                }
            }
        });
    };
    
    const renderBarChart = (income, expense) => {
        const ctx = document.getElementById("chart-bar").getContext("2d");
        
        if (barChartInstance) {
            barChartInstance.destroy();
        }
        
        barChartInstance = new Chart(ctx, {
            type: 'bar',
            data: {
                labels: ['Total Income', 'Total Expenses'],
                datasets: [{
                    label: 'Cashflow ($)',
                    data: [income, expense],
                    backgroundColor: ['#10B981', '#EF4444'],
                    borderRadius: 6,
                    maxBarThickness: 50
                }]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        grid: { color: '#334155' },
                        ticks: {
                            color: '#94A3B8',
                            font: { family: 'Inter' },
                            callback: (val) => `$${val}`
                        }
                    },
                    x: {
                        grid: { display: false },
                        ticks: {
                            color: '#F1F5F9',
                            font: { family: 'Inter', weight: 'bold' }
                        }
                    }
                },
                plugins: {
                    legend: { display: false },
                    tooltip: {
                        callbacks: {
                            label: (context) => ` $${context.raw.toFixed(2)}`
                        }
                    }
                }
            }
        });
    };
    
    // Add Event Listeners
    loadBtn.addEventListener("click", fetchAndRenderCharts);
    
    pdfBtn.addEventListener("click", () => {
        const month = monthSelect.value;
        const year = yearSelect.value;
        // Trigger report PDF download
        window.location.href = `/export-pdf?month=${month}&year=${year}`;
    });
    
    // Initial draw trigger
    fetchAndRenderCharts();
});
