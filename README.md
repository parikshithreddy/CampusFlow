# CampusFlow — Smart Canteen Console

CampusFlow is a desktop-based canteen management application built with Python, Tkinter, and SQLite.

## Features

- Dashboard with order, revenue, and completion summaries
- Create customer orders with menu pricing and quantity validation
- Live order queue with order-status progression
- Inventory tracking and restocking
- Sales and item-demand insights
- Export orders to CSV

## Requirements

- Python 3.9 or newer
- Tkinter (usually included with standard Python installations)

The application uses only Python standard-library modules; no `pip install` step is required.

## Run locally

```bash
python campusflow.py
```

The app creates `campusflow.db` in the working directory on first run and initializes its tables and default inventory.

## Notes

- The SQLite database is intentionally not included in this repository. Running the application creates a fresh local database.
- This is a desktop Tkinter application, so it must be run in a graphical desktop environment.
