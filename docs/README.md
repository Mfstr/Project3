# Pomodoro Task Manager

## Project Description
The Pomodoro Task Manager is a web app designed for students to track tasks and manage time using the Pomodoro Technique.
It's built with Python, FastAPI and MySQL with Bootstrap 5 frontend. The app supports task creation, focus timers, and a dashboard summary

The Pomodoro Task Manager is a full-stack web application designed for students and professionals to track tasks and manage their time using the Pomodoro technique. Built with a FastAPI Python backend, a fully normalized MySQL relational database, and a responsive Bootstrap 5 frontend, it allows users to create tasks, run live focus timers, and monitor their productivity through a real-time dashboard.

## Installation Instructions
To run this project locally, you will need Python 3.13+ and MySQL installed. 

1. **Clone the repository and navigate to the backend folder:**

2. **Create and activate a virtual environment:**
```
python3 -m venv venv
source venv/bin/activate
```
3. **Install the required dependencies:**
```
pip install "fastapi[all]" sqlalchemy pymysql python-dotenv jinja2
```

4. **Configure Environment Variables:**
```
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_HOST=localhost
DB_PORT=3306
DB_NAME=project_two
```

## DB Setup
Once your database is running and your virtual environment is active, you can launch the application server.
Start the application and then run: 
```SOURCE schema.sql; ```

Start the server 
```uvicorn main:app --reload```

Access the dashboard
```http://127.0.0.1:8000/```

Access the swagger docs page
```http://127.0.0.1:8000/docs```

