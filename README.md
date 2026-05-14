# SHS SF10 Encoding System

A modernized desktop application for encoding Senior High School (SHS) Student Permanent Records (SF10).

## Features
- **Modern UI**: Built with CustomTkinter for a sleek, dark-themed dashboard.
- **Student Management**: Encode, search, and update student information.
- **Database Integration**: Uses PyMySQL for persistent storage with a normalized schema.
- **Excel Export**: Export student records directly into the official SF10 Excel format.

## Prerequisites
- Python 3.10+
- MySQL Server

## Installation
1. Clone the repository.
2. Install dependencies:
   ```bash
   pip install customtkinter pymysql pandas openpyxl pillow
   ```
3. Configure your database settings in `database/db_manager.py` or set environment variables:
   - `DB_HOST`
   - `DB_USER`
   - `DB_PASSWORD`

## Usage
Run the application:
```bash
python main.py
```

## Project Structure
- `main.py`: Entry point of the application.
- `ui/`: Contains the UI components (Sidebar, Dashboard, Forms).
- `database/`: Database management and schema.
- `models/`: Data models for students and records.
- `utils/`: Utility functions like Excel exporting.
- `assets/`: Icons and images.
