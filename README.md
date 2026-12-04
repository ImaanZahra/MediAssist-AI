# MediAssist AI

An AI-assisted medical support platform with patient and doctor portals. This is a final-year project, built in Lahore, Pakistan. Any AI output is preliminary and must be reviewed by a licensed doctor.

## Features (Sprint 1)

- Custom user model with roles: patient, doctor, clinic staff, clinic admin, super admin
- Email login and approval checks
- Patient signup with required consent
- Doctor registration with admin approval
- Role-based patient and doctor dashboards
- Profile management
- Patient allergies and medications (add, list, delete)

## Planned

- Case submission and X-ray upload
- Doctor review queue
- Medical record vault
- FastAPI AI service
- Flutter mobile app

## Tech stack

- Python 3.12
- Django 6.1.4
- PostgreSQL

## Setup

1. Clone the repository:

```
git clone https://github.com/ImaanZahra/MediAssist-AI.git
cd MediAssist-AI
```

2. Create and activate a virtual environment (Windows):

```
python -m venv venv
.\venv\Scripts\Activate.ps1
```

3. Install the packages:

```
pip install -r requirements.txt
```

4. Create a PostgreSQL database named `mediassist`.

5. Create a `.env` file in the project root with these values:

```
DB_NAME=mediassist
DB_USER=your_user
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432
SECRET_KEY=your_secret_key
```

6. Run the migrations and start the server:

```
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Project structure

- `accounts/` users, signup, login, profiles
- `dashboard/` role-based dashboards
- `records/` allergies and medications
- `cases/` patient cases (in progress)
- `config/` project settings
- `templates/` HTML templates

## Team

Team Members: Ismail Rafique, Imaan Zahra, Zainab Mobeen, Nabeezullah

- Supervisor: Kinza Sardar
- Co-Supervisor: Osama Tariq
- University: University of Management and Technology
