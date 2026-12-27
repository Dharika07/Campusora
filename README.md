# Campusora: Smart Campus Management System

Campusora is a full-stack web application that helps students manage their academic activities from a single platform. It brings attendance, assignments, timetables and progress analytics together in one dashboard.

## Features

- **User Authentication:** Secure registration and login with hashed passwords
- **Attendance Management:** Add subjects, mark attendance and track percentages
- **Assignment Tracker:** Add assignments with due dates and update their status
- **Weekly Timetable:** Organize classes by day, time and room
- **Analytics Dashboard:** Visualize attendance and assignment progress
- **Study Assistant:** Get predefined explanations for common academic topics

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, Flask |
| Database | SQLite |
| Visualization | Chart.js |

## Project Structure

```
campusora/
├── app.py
├── requirements.txt
├── templates/        # HTML pages
└── static/
    ├── css/          # Stylesheet
    └── js/           # Client-side logic
```

## Getting Started

### Prerequisites

- Python 3
- An internet connection (for installing dependencies and loading Chart.js)

### Installation

1. Clone the repository
   ```bash
   git clone https://github.com/yourusername/campusora.git
   cd campusora
   ```

2. Create and activate a virtual environment
   ```bash
   python -m venv venv
   venv\Scripts\activate        # Windows
   source venv/bin/activate     # macOS/Linux
   ```

3. Install dependencies
   ```bash
   pip install -r requirements.txt
   ```

4. Run the application
   ```bash
   python app.py
   ```

5. Open `http://127.0.0.1:5000/register` in your browser

## Future Enhancements

- Edit option for saved records
- Assignment deadline reminders
- More topics in the Study Assistant
- Online deployment

## Author

**DHARIKA**