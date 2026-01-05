# Project Overview

This is a **Python desktop application** built with **Tkinter** designed to manage student data processing tasks. It primarily facilitates the reconciliation of Excel data with a MySQL database and the comparison of two Excel files.

## Core Features

1.  **Database Reconciliation (Correspondance):**
    *   Reads an input Excel file containing student information (Code, Name, First Name).
    *   Queries a MySQL database (`etudiants_db`) using the student code (`COD_NNE_IND`).
    *   Generates an output Excel file enriched with database information for matched records or marked as "NON TROUVE" (Not Found) for others.
    *   Includes fields like Name, Date of Birth, Place of Birth, and Arabic transliterations.

2.  **Excel Comparison:**
    *   Compares two Excel files based on a common identifier column.
    *   Identifies records present in both, or unique to either file.
    *   Generates a detailed comparison report and an Excel result file.

3.  **Batch Processing:**
    *   Processes multiple Excel files from a source directory in a single operation.
    *   Saves processed results to a specified destination directory.
    *   Real-time progress tracking and detailed operation logging.

4.  **Analytics & Reporting:**
    *   **Visual Dashboard:** Real-time charts showing distribution of matches, non-matches, and suggestions.
    *   **PDF Export:** Generates professional PDF reports including summary statistics, visual charts, and detailed lists of discrepancies.
    *   **Data Preview:** Integrated interactive preview of Excel files directly within the application.

# Architecture & Key Files

The project follows a modular structure separating GUI, database interaction, and business logic.

*   **`app_matcher.py`**: The main entry point. Sets up the Tkinter GUI, manages the application lifecycle, tabs, and threading for background tasks.
*   **`database_manager.py`**: Manages the MySQL database connection using `mysql-connector-python`. Reads configuration from `config.json`.
*   **`excel_matcher.py`**: Contains the logic for the "Database Reconciliation" feature. It processes the input DataFrame, queries the DB, and formats the output.
*   **`excel_comparator.py`**: Handles the logic for comparing two Excel files.
*   **`analytics_dashboard.py`**: Manages the creation and updates of visual charts using Matplotlib.
*   **`pdf_generator.py`**: Handles PDF report generation using `reportlab` and integrated chart images.
*   **`utils.py`**: Provides logging utilities and common helper functions.
*   **`gui/`**: Directory containing the Tkinter interface components, organized into specialized tabs (Reconciliation, Comparison, Batch, etc.).
*   **`config.json`**: Configuration file for database connection settings.
*   **`requirements.txt`**: Lists Python dependencies (`pandas`, `mysql-connector-python`, `openpyxl`, `matplotlib`, `reportlab`, `thefuzz`, `Pillow`).

# Setup & Usage

## Prerequisites
*   Python 3.x
*   MySQL Server (running and containing the `etudiants_db` database or equivalent schema)

## Installation
1.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
2.  Configure the database connection in `config.json`:
    ```json
    {
        "mysql": {
            "host": "localhost",
            "user": "root",
            "password": "YOUR_PASSWORD",
            "database": "etudiants_db",
            "port": 3306
        }
    }
    ```

## Running the Application
Execute the main script:
```bash
python app_matcher.py
```

# Development Conventions

*   **GUI**: Built with `tkinter` and `tkinter.ttk`. Threading is used for long-running operations to prevent UI freezing.
*   **Data Handling**: `pandas` is the primary tool for Excel file I/O and data manipulation.
*   **Configuration**: Database credentials are strictly separated into `config.json`.
*   **Error Handling**: User-facing errors are displayed using `messagebox`.
