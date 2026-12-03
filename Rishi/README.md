# 🎓 CampusSphere — College Event Management System

**Assignment #2 — Responsive College Event Management Website**

This project is ready to upload directly to GitHub and deploy on Streamlit Community Cloud.

## Features

- Modern college event management interface
- Home dashboard and statistics
- Event search and category filtering
- Student registration
- Duplicate registration prevention
- Event creation through Admin Dashboard
- Registration table
- CSV export
- Registration analytics chart
- SQLite database
- Streamlit cloud deployment support

## Files

```text
College_Event_Management_Assignment_2/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── Procfile
└── .streamlit/
    └── config.toml
```

## Deploy directly from GitHub

1. Create a GitHub repository, e.g. `college-event-management`.
2. Upload **all files and folders in this project** to the repository.
3. Open https://share.streamlit.io/
4. Sign in with GitHub.
5. Select **Create app**.
6. Select your repository.
7. Select branch `main`.
8. Set **Main file path** to `app.py`.
9. Click **Deploy**.

No code changes are required before deployment.

## Run on your computer

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Academic project title

**Responsive College Event Management Website using Python, Streamlit and SQLite**

## Note about cloud database

SQLite is included to keep this mini-project simple and self-contained. Streamlit Community Cloud does not provide permanent local storage for a production database. For a production application, use a hosted database such as PostgreSQL or MySQL.
