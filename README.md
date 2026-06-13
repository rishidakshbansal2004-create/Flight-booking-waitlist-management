# Flight Reservation System

## Overview
This project is a Flight Reservation System built using Python on Visual Studio Code (VS Code). It enables users to search for flights, book tickets, manage cancellations, and handle waitlists automatically. All ticket and waitlist data is saved in CSV files so that even after restarting the program, all information remains intact.

## Project Files

| File Name | Description |
|------------|--------------|
| `main code.py` | Core program that handles booking, search, cancellation, and waitlist logic. |
| `flightcsvgenerator.py` | Script that generates sample flight data in `flights.csv`. |
| `flights.csv` | Contains available flight details (source, destination, price, duration, seats). |
| `tickets.csv` | Stores all confirmed ticket details (structure provided in ZIP). |
| `waitlists.csv` | Stores waitlisted passengers for each route (structure provided in ZIP). |

## Setup Instructions (in VS Code)

### 1. Install Required Software
- Install Python 3.x
- Install Visual Studio Code (VS Code)
- Inside VS Code, install the following extensions:
  - Python (by Microsoft)
  - Pylance (for IntelliSense & debugging)

### 2. Install Required Libraries
Open VS Code terminal and run:
```bash
pip install pandas
pip install tk
```
*(Tkinter is usually preinstalled with Python, but this ensures it’s available.)*

### 3. Run the Project

1. Extract the provided ZIP file — it contains all the necessary project files:
   - `main code.py`
   - `flightcsvgenerator.py`
   - `flights.csv`
   - `tickets.csv`
   - `waitlists.csv`

2. Run the Flight Generator Script:
   - The `flightcsvgenerator.py` code (already included in the ZIP) creates flight data automatically.
   - This will generate or refresh the `flights.csv` file with available routes and seats.

3. Setup `tickets.csv` and `waitlists.csv`:
   - Both files have predefined structures provided in the ZIP.
   - Simply copy-paste the given structure from the ZIP into your working directory to ensure proper data storage.

4. Run the Main Program:
   - The `main code.py` file (included in the ZIP) is the main application for booking and managing tickets.
   - A console or GUI interface will appear to handle booking, cancellation, and waitlists.


## How to Use
1. Run `main.py` in VS Code terminal.
2. Search for available flights by source and destination.
3. Enter passenger details and confirm the booking.
4. If seats are full, passengers are automatically added to the waitlist.
5. Cancel tickets or search them later by ticket number.

