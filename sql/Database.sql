USE student_task_manager;


CREATE TABLE students (
    student_id INT PRIMARY KEY AUTO_INCREMENT,
    first_name VARCHAR(100),
    last_name VARCHAR(100),
    gender VARCHAR(20),
    mobile_number VARCHAR(50),
    email VARCHAR(50),
    course_name VARCHAR(100),
    admission_date DATE
) AUTO_ID_CACHE = 1;

INSERT INTO students (first_name, last_name, gender, mobile_number, email, course_name, admission_date)
VALUES 
("koustubh", "kuwalekar", "male", "7666086856", "koustubh@gmail.com", "Python", CURDATE()),
("Vighnesh", "chandreker", "male", "9877687567", "vighnesh@gmail.com", "Python", CURDATE()),
("sanskar", "parit", "male", "7676687567", "sanskar@gmail.com", "SE", CURDATE()),
("shivraj", "throewade", "male", "7645678327", "shivrajr@gmail.com", "java", CURDATE()),
("sidhi", "raut", "female", "7645253556", "sidhi@gmail.com", "java", CURDATE()),
("apurva", "lokhande", "female", "8947735356", "apurva@gmail.com", "java", CURDATE());

CREATE TABLE attendance (
    attendance_id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT,
    attendance_date DATE,
    attendance_status VARCHAR(20),
    remark TEXT,
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE
) AUTO_ID_CACHE = 1;

CREATE TABLE tasks (
    task_id INT PRIMARY KEY AUTO_INCREMENT,
    task_name VARCHAR(100) NOT NULL,
    due_date DATE,
    maximum_marks INT NOT NULL DEFAULT 100,
    task_description TEXT
) AUTO_ID_CACHE = 1;

CREATE TABLE student_tasks (
    student_task_id INT PRIMARY KEY AUTO_INCREMENT,
    student_id INT,
    task_id INT,
    marks_obtained INT,
    submission_date DATE,
    submission_status VARCHAR(50),
    remarks TEXT,
    FOREIGN KEY (student_id) REFERENCES students(student_id) ON DELETE CASCADE,
    FOREIGN KEY (task_id) REFERENCES tasks(task_id) ON DELETE CASCADE
) AUTO_ID_CACHE = 1;

CREATE TABLE users (
    user_id INT PRIMARY KEY AUTO_INCREMENT,
    username VARCHAR(100),
    password VARCHAR(100),
    full_name VARCHAR(200)
) AUTO_ID_CACHE = 1;

INSERT INTO users (username, password, full_name)
VALUES ('admin', 'admin123', 'System Administrator');
use student_task_manager;
show tables;

use student_task_manager;
SELECT * FROM students;