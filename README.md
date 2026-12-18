# FrugalTesting Assignment

## Project Overview

This project demonstrates UI testing, API testing, and visual testing using Python-based automation tools. It focuses on validating application functionality, handling asynchronous behavior, identifying UI issues, and generating automated test reports.

The project uses **Playwright, Pytest, FastAPI, and Python** to automate and validate different aspects of a web application.

## Technologies Used

- **Python** – Programming language
- **Playwright** – Browser automation and UI testing
- **Pytest** – Automated test execution framework
- **FastAPI** – Backend API framework
- **Uvicorn** – ASGI server
- **Pytest-HTML** – HTML test report generation
- **HTML, CSS, JavaScript** – Frontend application

## Project Structure

```text
FrugalTesting_Assignment/
│
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── src/
│   └── storefront.html
│
├── tests/
│   ├── test_q1_ui.py
│   ├── test_q2_api.py
│   └── test_q3_visual.py
│
├── screenshots/
│   ├── baseline_storefront.png
│   ├── current_storefront.png
│   ├── q1_final.png
│   └── visual_difference.png
│
├── reports/
│   ├── q2_report.html
│   ├── q3_visual_report.html
│   └── final_report.html
│
└── videos/
    └── Playwright execution recordings
```

## Prerequisites

Make sure the following are installed:

- Python 3.10 or later
- Visual Studio Code
- Git
- Google Chrome or Chromium browser

## Installation and Setup

### 1. Clone the Repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd FrugalTesting_Assignment
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate the Virtual Environment

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 5. Install Playwright Browser

```bash
python -m playwright install chromium
```

## Running the Application

Start the FastAPI backend:

```bash
python -m uvicorn app:app --reload --port 8000
```

Open the storefront in your browser:

```text
http://127.0.0.1:8000/storefront.html
```

Keep the backend running while executing the tests.

## Running Automated Tests

Run individual test files:

**Q1 – UI Testing**

```bash
python -m pytest tests/test_q1_ui.py -v -s
```

**Q2 – API Testing**

```bash
python -m pytest tests/test_q2_api.py -v -s
```

**Q3 – Visual Testing**

```bash
python -m pytest tests/test_q3_visual.py -v -s
```

### Run All Tests

```bash
python -m pytest tests/ -v -s
```

## Generate HTML Test Report

Generate a consolidated HTML report:

```bash
python -m pytest tests/ -v --html=reports/final_report.html --self-contained-html
```

Open the generated report:

```powershell
Start-Process .\reports\final_report.html
```

## Screenshots and Recordings

The `screenshots/` directory contains visual evidence captured during testing.

The `videos/` directory stores browser execution recordings when video recording is enabled in Playwright.

The `reports/` directory contains HTML reports generated during automated testing.

## Key Features

- Automated browser-based UI testing
- API functionality validation
- Visual comparison and regression testing
- Asynchronous UI behavior testing
- Handling delayed network responses
- Automated test execution using Pytest
- HTML test report generation
- Screenshots and browser execution recordings

## Troubleshooting

**Application is not opening:**

Verify that the FastAPI server is running on port 8000.

**Playwright browser error:**

```bash
python -m playwright install chromium
```

**Missing Python dependencies:**

```bash
python -m pip install -r requirements.txt
```

**No tests discovered:**

Ensure test files use the `test_` naming convention and test functions begin with `test_`.

## Author

Developed as part of the FrugalTesting Assignment.

---

**Project Status:** Automated testing project with UI, API, and visual testing components.
