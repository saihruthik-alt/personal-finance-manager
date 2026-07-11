# 💰 SmartFinance - Personal Portfolio & Budget Tracker (Web Application)

A professional, feature-rich, and visually stunning web-based Personal Finance Manager built using **Python**, **Flask**, **SQLite**, and **HTML5/CSS3/JavaScript** with **Chart.js** for responsive, interactive financial insights and **ReportLab** for PDF statement generation.

---

## ✨ Features

- **🔐 Session Hashing Security**: Secure user registration and login system utilizing PBKDF2 password hashing (built-in salting, no external server dependencies).
- **📝 Ledger Log**: Register income and expenses with categories, dates, and optional notes.
- **🛡️ Category Budgets Tracker**: Configure spending limits for custom category budgets. Displays real-time visual caution metrics (green, orange warning, and red exceeded progress bars).
- **🎯 Savings Targets Manager**: Set up long-term milestones (emergency funds, purchases, travels) and adjust balances with instant save/withdraw actions.
- **📈 Interactive Chart.js Dashboards**: Smoothly animated visual comparisons:
  - **Expense Spreads**: Interactive doughnut chart representing categories.
  - **Net Income vs. Expenses**: Responsive column bar chart.
- **📄 Downloadable PDF Statements**: Automatically compiles records into a beautifully styled monthly financial report (generated using ReportLab).

---

## 🛠️ Tech Stack

- **Backend**: Python 3.9+, Flask
- **Database**: SQLite3 (relational, file-based database)
- **Frontend**: HTML5, CSS3 (glassmorphic dark theme variables), Vanilla JavaScript
- **Visualization**: Chart.js (client-side canvas rendering)
- **PDF Generator**: ReportLab (dynamic document compiler)

---

## 🚀 Getting Started

### Prerequisites
- Python 3.9+
- Pip (Python Package Installer)

### Installation & Run

1. Clone or download this repository.
2. Open a terminal and navigate to the project directory:
   ```bash
   cd personal_finance_manager
   ```
3. Create and activate a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
4. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
5. Run the web server:
   ```bash
   python3 main.py
   ```
6. Access the dashboard:
   Open your browser and navigate to **`http://127.0.0.1:5000`**

---

## 📂 Project Structure

```text
├── main.py                     # Flask entry point & routing configuration
├── requirements.txt            # Project dependencies (Flask, ReportLab)
├── database.py                 # SQLite database query API helpers
├── auth.py                     # Secure password salting & verification handlers
├── utils/
│   └── pdf_generator.py        # ReportLab programmatic PDF layout generator
├── templates/
│   ├── base.html               # Shared base layout (sidebar navigation wrapper)
│   ├── login.html              # Glassmorphic user login/sign-up screen
│   ├── dashboard.html          # Financial standing summaries & caution indicators
│   ├── transactions.html       # Income/Expense forms & ledger list logs
│   ├── budgets.html            # Category budget limits configurator
│   ├── savings.html            # Target milestones details & deposit sliders
│   └── reports.html            # Interactive Chart.js graphs & download buttons
└── static/
    ├── css/
    │   └── style.css           # Custom dark theme variables & styles
    └── js/
        └── charts.js           # AJAX stats queries and Chart.js canvas renderers
```
