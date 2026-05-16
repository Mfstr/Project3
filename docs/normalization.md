Functional Dependencices: 
users Table
- user_id -> username,email,created_at

- username -> user_id,email,created_at 

- email -> user_id,username,created_at

tasks Table
- task_id -> user_id,title,description,due_date,modified_at 

pomodoro_session Table
- session_i -> task_id,start_time,end_time,duration,log_session

- start_time & end_time -> duration

Anomaly Identification
- Insert Anomalies: None
- Delete Anomalies: Deleting a user won't delete tasks
- Update Anomalies: If end_time is updated but duration isn't, then the end_time could be way off compared to the duration.

Decomp:
- Remove duration, it depends on start and end time but it's not really necessary to include it and if it is needed, it can be calculated in the backend.

- Add "DELETE ON CASCADE" to foreign keys to make sure users data, such as tasks, are deleted and not left orphaned.

Final DB looks like: 
```
CREATE TABLE IF NOT EXISTS users
(
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(30) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS tasks
(
    task_id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT,
    title VARCHAR(20) NOT NULL,
    description VARCHAR(50) NOT NULL,
    due_date DATE,
    modified_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS pomodoro_session
(
    session_id INT PRIMARY KEY AUTO_INCREMENT,
    task_id INT,
    start_time DATETIME NOT NULL,
    end_time DATETIME NOT NULL,
    log_session TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (task_id) REFERENCES tasks(task_id) ON DELETE CASCADE
);
```