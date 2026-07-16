# AI-Powered FAQ Chatbot using NLP

A desktop FAQ chatbot built with Python, CustomTkinter, SQLite, TF-IDF, and cosine similarity. It includes authentication, FAQ management, chat history, analytics, reporting, a profile area, settings, and an admin panel.

## Features

- User login, registration, and password management
- Dashboard with usage metrics and recent activity
- NLP-based FAQ matching using TF-IDF and cosine similarity
- Chat history with search and export options
- FAQ management with add, edit, delete, search, and CSV import
- Analytics and reporting for daily and monthly usage
- Profile, settings, and admin management screens
- SQLite-backed persistence

## Project Structure

- `main.py` starts the application
- `splash.py` shows the loading splash screen
- `login.py` and `register.py` handle authentication
- `dashboard.py` hosts the main navigation
- `chatbot.py`, `faq_manager.py`, `history.py`, `analytics.py`, `reports.py`, `profile.py`, `settings.py`, and `admin.py` implement the main modules
- `database/db.py` manages SQLite tables and queries
- `models/faq_model.py` wraps FAQ retrieval and NLP matching
- `utils/nlp.py` implements text preprocessing and similarity scoring
- `utils/export.py` exports reports to PDF, Excel, and Word

## Setup

1. Create and activate a Python virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Run the app:

```bash
python main.py
```

## Default Admin

The application creates a default admin account on first launch:

- Email: `admin@example.com`
- Password: `admin123`

Change this password after the first sign-in.

## Data Files

- FAQ seed data is in `dataset/faqs.csv`
- The SQLite database is created automatically at `database/chatbot.db`

## Notes

The project is designed as a polished coursework-grade desktop application scaffold with enough real behavior to demonstrate the requested workflow. Add more FAQs and real data to improve matching quality and reporting depth.
