import os
from dotenv import load_dotenv

from fastapi import FastAPI, Depends, HTTPException, status, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

from sqlalchemy import create_engine, Column, Integer, String, DateTime, ForeignKey, Date, TIMESTAMP, text,func 
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session

from datetime import datetime, date

#setup frontend stuff
templates = Jinja2Templates(directory="../frontend")

# Setup env stuffs
load_dotenv()
db_user = os.getenv("DB_USER")
db_password = os.getenv("DB_PASSWORD")
db_host = os.getenv("DB_HOST")
db_port = os.getenv("DB_PORT")
db_name = os.getenv("DB_NAME")

# setup db 
# Assemble the connection string dynamically
DATABASE_URL = f"mysql+pymysql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"

engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Deifne users tables
class User(Base):
    __tablename__ = "users"
    user_id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(30), unique=True, nullable=False)
    email = Column(String(100), unique=True, nullable=False)
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))

class Task(Base):
    __tablename__ = "tasks"
    task_id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.user_id", ondelete="CASCADE"))
    title = Column(String(20), nullable=False)
    description = Column(String(50), nullable=False)
    due_date = Column(Date)
    modified_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP"))

class PomodoroSession(Base):
    __tablename__ = "pomodoro_session"
    session_id = Column(Integer, primary_key=True, autoincrement=True)
    task_id = Column(Integer, ForeignKey("tasks.task_id", ondelete="CASCADE"))
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=True) # Confirmed Nullable from our MySQL alter step
    log_session = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))

app = FastAPI(title="Project3")

# dashboard for the frontend
@app.get("/", response_class=HTMLResponse)
def render_dashboard_view(request: Request, db: Session = Depends(get_db)):
    total_users = db.query(func.count(User.user_id)).scalar() or 0
    total_tasks = db.query(func.count(Task.task_id)).scalar() or 0
    total_sessions = db.query(func.count(PomodoroSession.session_id)).scalar() or 0
    
    metrics_summary = {
        "registered_users_count": total_users,
        "tracked_tasks_count": total_tasks,
        "completed_pomodoro_sessions_count": total_sessions
    }
    
    target_user_id = 1
    user = db.query(User).filter(User.user_id == target_user_id).first()
    
    username_display = user.username if user else "Guest User"
    user_tasks = db.query(Task).filter(Task.user_id == target_user_id).all() if user else []

    return templates.TemplateResponse(
        request=request, 
        name="dashboard.html", 
        context={
            "username": username_display,
            "metrics": metrics_summary,
            "total_tasks": len(user_tasks),
            "tasks": user_tasks
        }
    )

@app.get("/dashboard/summary/")
def get_dashboard_summary(db: Session = Depends(get_db)):
    total_users = db.query(func.count(User.user_id)).scalar()
    total_tasks = db.query(func.count(Task.task_id)).scalar()
    total_sessions = db.query(func.count(PomodoroSession.session_id)).scalar()
    
    return {
        "metrics_summary": {
            "registered_users_count": total_users or 0,
            "tracked_tasks_count": total_tasks or 0,
            "completed_pomodoro_sessions_count": total_sessions or 0
        },
        "system_status": "Healthy"
    }

@app.post("/users/", status_code=status.HTTP_201_CREATED)
def create_user(username: str, email: str, db: Session = Depends(get_db)):
    # Check if username or email already exists, if it does then throw exception
    existing_user = db.query(User).filter((User.username == username) | (User.email == email)).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username or Email already registered")
        
    db_user = User(username=username, email=email)
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return {"message": "User created successfully", "user_id": db_user.user_id}

# Returns a list of a users tasks
@app.get("/users/{user_id}/tasks/")
def get_user_tasks(user_id: int, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.user_id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
        
    tasks = db.query(Task).filter(Task.user_id == user_id).all()
    return {
        "username": user.username,
        "total_tasks": len(tasks),
        "tasks": tasks  
    }

# Allows modification of a tasks title & description
@app.put("/tasks/{task_id}")
def update_task(task_id: int, title: str, description: str, db: Session = Depends(get_db)):
    if not title.strip():
        raise HTTPException(status_code=400, detail="Title cannot be modified to an empty string.")

    db_task = db.query(Task).filter(Task.task_id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")
        
    db_task.title = title
    db_task.description = description
    db.commit()
    return {"message": "Task updated successfully", "task_id": task_id}

@app.post("/tasks/", status_code=status.HTTP_201_CREATED)
def add_task(user_id: int, title: str, description: str, due_date: date = None, db: Session = Depends(get_db)):
    # double check users exissts
    user_exists = db.query(User).filter(User.user_id == user_id).first()
    if not user_exists:
        raise HTTPException(status_code=404, detail=f"Cannot create task: User ID {user_id} does not exist.")

    db_task = Task(user_id=user_id, title=title, description=description, due_date=due_date)
    db.add(db_task)
    db.commit()
    db.refresh(db_task)
    return {"message": "Task added successfully", "task_id": db_task.task_id}

# ends timer if the task that is associated with the timer is marked as completed.
@app.delete("/tasks/{task_id}/complete/")
def complete_and_clean_task(task_id: int, db: Session = Depends(get_db)):
    db_task = db.query(Task).filter(Task.task_id == task_id).first()
    if not db_task:
        raise HTTPException(status_code=404, detail="Task not found")

    try:
        # Find a timer associated with the task and end it
        active_timer = db.query(PomodoroSession).filter(
            PomodoroSession.task_id == task_id, 
            PomodoroSession.end_time == None
        ).first()
        
        if active_timer:
            active_timer.end_time = datetime.now()
            db.add(active_timer)

        # Remove the completed task
        db.delete(db_task)
        
        db.commit()
        return {"message": f"Transaction successful. Task {task_id} closed out and deleted safely."}
        
    #rollback on failure for atomicity
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Database transaction aborted: {str(e)}")

@app.post("/pomodoro/start/", status_code=status.HTTP_201_CREATED)
def start_timer(task_id: int, db: Session = Depends(get_db)):
    task_exists = db.query(Task).filter(Task.task_id == task_id).first()
    if not task_exists:
        raise HTTPException(status_code=404, detail=f"Cannot start timer: Task ID {task_id} does not exist.")

    current_now = datetime.now()
    db_session = PomodoroSession(task_id=task_id, start_time=current_now)
    
    db.add(db_session)
    db.commit()
    db.refresh(db_session)
    return {"message": "Timer started successfully", "session_id": db_session.session_id, "start_time": db_session.start_time}

@app.put("/pomodoro/stop/{session_id}")
def stop_timer(session_id: int, db: Session = Depends(get_db)):
    db_session = db.query(PomodoroSession).filter(PomodoroSession.session_id == session_id).first()
    if not db_session:
        raise HTTPException(status_code=404, detail="Pomodoro session record not found.")
    
    if db_session.end_time is not None:
        raise HTTPException(status_code=400, detail="This session has already been completed and stopped.")

    db_session.end_time = datetime.now()
    db.commit()
    
    time_difference = db_session.end_time - db_session.start_time
    duration_minutes = round(time_difference.total_seconds() / 60, 2)
    
    return {
        "message": "Timer stopped successfully",
        "session_id": session_id,
        "duration_minutes": duration_minutes,
        "start_time": db_session.start_time,
        "end_time": db_session.end_time
    }

@app.get("/pomodoro/status/")
def get_timer_status(db: Session = Depends(get_db)):
    active_session = db.query(PomodoroSession).filter(PomodoroSession.end_time == None).first()
    
    if not active_session:
        return {
            "is_active": False,
            "session_id": None,
            "task_id": None,
            "start_time": None,
            "elapsed_seconds": 0
        }
    
    current_now = datetime.now()
    elapsed_time = current_now - active_session.start_time
    elapsed_seconds = int(elapsed_time.total_seconds())
    
    return {
        "is_active": True,
        "session_id": active_session.session_id,
        "task_id": active_session.task_id,
        "start_time": active_session.start_time,
        "elapsed_seconds": elapsed_seconds
    }