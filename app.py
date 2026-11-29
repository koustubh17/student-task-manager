from flask import Flask, render_template, request, redirect,url_for,session
from db_config import get_database_connection

app = Flask(__name__)

app.secret_key='student_task_manager'

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        # Create database connection
        connection = get_database_connection()
        cursor = connection.cursor(dictionary=True)

        # Fixed SQL query (removed invalid 'ELSE')
        query = "SELECT * FROM users WHERE username = %s AND password = %s"
        cursor.execute(query, (username, password))
        user = cursor.fetchone()

        cursor.close()
        connection.close()

        # Check if user is authenticated
        if user:
            session["user_id"] = user["user_id"]
            session["full_name"] = user["full_name"]
            return redirect("/")
        else:
            return render_template("login.html", error="Invalid Username or Password")

    # Runs when request.method == "GET"
    return render_template("login.html", error=None)


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")     



@app.route("/")
def home():

    # check user login
    if 'user_id' not in session:
        return redirect('/login')
    
    # create a connection to the database
    connection = get_database_connection()

    # create a cursor to execute SQL queries
    cursor = connection.cursor()

    # SQL query to count the number of students in the database
    query = """select count(*) from students"""

    # execute the query and fetch the result
    cursor.execute(query)

    # fetch the count of students from the result
    total_students = cursor.fetchone()[0]

    # fetch the count of courses
    cursor.execute("SELECT COUNT(*) FROM student_tasks")
    total_assigned_tasks = cursor.fetchone()[0]

    # fetch the count of tasks
    cursor.execute("SELECT COUNT(*) FROM tasks")
    total_tasks = cursor.fetchone()[0]

    # fetch the count of attendance records
    cursor.execute("SELECT COUNT(*) FROM attendance")
    total_attendance_records = cursor.fetchone()[0]

    cursor.close()
    connection.close()

    return render_template(
        "index.html",
        total_students=total_students,
        total_assigned_tasks=total_assigned_tasks,
        total_tasks=total_tasks,
        total_attendance_records=total_attendance_records,
    )

#add student
@app.route('/add_student', methods=['GET', 'POST'])
def add_student():

    # check user login
    if 'user_id' not in session:
        return redirect('/login')
    
    if request.method == 'POST':
        # Get the form data
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        gender = request.form['gender']
        mobile_number = request.form['mobile_number']
        course_name = request.form['course_name']
        email = request.form['email']

        #create a database connection
        connection = get_database_connection()
        
        #create a cursor object to execute SQL queries
        cursor = connection.cursor(dictionary=True)
        
        #define the SQL query to insert a new student record into the database
        query = """INSERT INTO students (first_name, last_name, gender, mobile_number, course_name, email, admission_date) VALUES (%s, %s, %s, %s, %s, %s, CURDATE())"""


        #execute the query with the form data
        cursor.execute(query, (first_name, last_name, gender, mobile_number, course_name, email))
        
        #commit the changes to the database
        connection.commit()

        #close the cursor and connection
        cursor.close()
        connection.close()

        return redirect('/students')  # Redirect to the students page after adding a student
    return render_template('add_student.html')


@app.route('/students')
def students():

    # check user login
    if 'user_id' not in session:
        return redirect('/login')
    #creating a database connection
    connection = get_database_connection()

    #create a cursor object to execute SQL queries
    cursor = connection.cursor(dictionary=True)
    
    #define the SQL query to retrieve all student records from the database, ordered by student_id in descending order
    query = "SELECT * FROM students ORDER BY student_id DESC"
    
    #execute the query to retrieve all student records
    cursor.execute(query)

    #fetch all results
    student_list = cursor.fetchall()

    #close the cursor and connection
    cursor.close()
    connection.close()

    return render_template('student.html', students=student_list)




@app.route('/edit_student/<int:student_id>', methods=['GET', 'POST'])
def edit_student(student_id):

    # check user login
    if 'user_id' not in session:
        return redirect('/login')
    
    #creating a database connection
    connection = get_database_connection()

    #create a cursor object to execute SQL queries
    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':
        # Get the form data
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        gender = request.form['gender']
        mobile_number = request.form['mobile_number']
        course_name = request.form['course_name']
        email = request.form['email']

        #define the SQL query to update the student record in the database
        query = """UPDATE students SET first_name=%s, last_name=%s, gender=%s, mobile_number=%s, course_name=%s, email=%s WHERE student_id=%s"""

        #execute the query with the form data and student_id
        cursor.execute(query, (first_name, last_name, gender, mobile_number, course_name, email, student_id))
        
        #commit the changes to the database
        connection.commit()

        #close the cursor and connection
        cursor.close()
        connection.close()

        return redirect('/students')  # Redirect to the students page after updating a student

    
    #define the SQL query to retrieve the student record from the database based on student_id
    query = """SELECT * FROM students WHERE student_id=%s"""
        
    #execute the query with the student_id
    cursor.execute(query, (student_id,))
        
    #fetch the result
    student = cursor.fetchone()

    #close the cursor and connection
    cursor.close()
    connection.close()

    return render_template('edit_student.html', student=student)

# Delete student route
@app.route('/delete_student/<int:student_id>')
def delete_student(student_id):

    # check user login
    if 'user_id' not in session:
        return redirect('/login')
    
    # create database connection
    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    # 1. Aadhi attendance madhla data delete kara
    cursor.execute("DELETE FROM attendance WHERE student_id = %s", (student_id,))

    # 2. Student_tasks madhla data delete kara
    cursor.execute("DELETE FROM student_tasks WHERE student_id = %s", (student_id,))

    # 3. Shevti main students table madhun delete kara
    cursor.execute("DELETE FROM students WHERE student_id = %s", (student_id,))

    # save changes
    connection.commit()

    cursor.close()
    connection.close()

    return redirect('/students')

# Mark attendance route
@app.route("/attendance", methods=["GET", "POST"])
def attendance():

    # check user login
    if 'user_id' not in session:
        return redirect('/login')
    
    # Create a database connection
    connection = get_database_connection()
    
    # Create a cursor object to execute SQL queries
    cursor = connection.cursor(dictionary=True)

    if request.method == "POST":
        # Get the form data
        student_id = request.form["student_id"]
        attendance_date = request.form["attendance_date"]
        attendance_status = request.form["attendance_status"]
        remark = request.form["remark"]

        # SQL query to insert attendance record into the database
        query = """INSERT INTO attendance (student_id, attendance_status, attendance_date, remark) VALUES (%s, %s, %s, %s)"""

        # Execute the query with the form data
        cursor.execute(query, (student_id, attendance_status, attendance_date, remark))
        
        # Commit the changes to the database
        connection.commit()

        # Close the cursor and connection
        cursor.close()
        connection.close()

        # Redirect to the attendance report page after saving
        return redirect(url_for("attendance"))

    # Fetch the list of students for the dropdown
    cursor.execute("SELECT student_id, first_name, last_name FROM students")
    students = cursor.fetchall()

    # Close the cursor and connection
    cursor.close()
    connection.close()

    # Render the mark attendance page with the students list
    return render_template("attendance.html", students=students)


# Attendance report route
@app.route("/attendance_report")
def attendance_report():

    # check user login
    if 'user_id' not in session:
        return redirect('/login')
    
    # Create a database connection
    connection = get_database_connection()
    
    # Create a cursor object to execute SQL queries
    cursor = connection.cursor(dictionary=True)

    # SQL query to fetch attendance report with student details using JOIN
    query = """
        SELECT
            attendance.attendance_id,
            attendance.attendance_date,
            attendance.attendance_status,
            attendance.remark,

            students.first_name,
            students.last_name,
            students.course_name
        
        FROM attendance

        INNER JOIN students
            ON attendance.student_id = students.student_id

        ORDER BY attendance.attendance_id DESC
        """

    # Execute the query to retrieve all attendance records
    cursor.execute(query)
    
    # Fetch all results
    attendance_records = cursor.fetchall()

    # Close the cursor and connection
    cursor.close()
    connection.close()

    # Render the attendance report page with the fetched records
    return render_template("attendance_report.html", attendance_records=attendance_records)

# Add task page
@app.route('/add_task', methods = ['GET','POST'])
def add_task():

    # check user login
    if 'user_id' not in session:
        return redirect('/login')
    
    if request.method == "POST":
            
        # Get the form data
        task_name = request.form["task_name"]
        task_description = request.form["task_description"]
        due_date = request.form["due_date"]
        maximum_marks = request.form["maximum_marks"]

        # create databases connection
        connection = get_database_connection()

        # create cursor object
        cursor = connection.cursor()

        # SQL query to insert attendance record into the database
        query = """INSERT INTO tasks (task_name,task_description,due_date,maximum_marks) VALUES (%s, %s, %s, %s)"""
            
        # Execute the query with the form data
        cursor.execute(query, (task_name,task_description,due_date,maximum_marks))
                    
        # Commit the changes to the database
        connection.commit()
    
        # Close the cursor and connection
        cursor.close()
        connection.close()
    
        # Redirect to the attendance report page after saving
        return redirect(url_for("tasks"))

    # Render the mark attendance page with the students list
    return render_template("add_task.html")

# Task list page
@app.route('/tasks')
def tasks():

    # check user login
    if 'user_id' not in session:
        return redirect('/login')

    #create databases connection
    connection = get_database_connection()

    # Create a cursor object to execute SQL queries
    cursor = connection.cursor(dictionary=True)
    
    # SQL query to fetch attendance report with student details using JOIN
    query = """
            SELECT * FROM tasks
            ORDER BY task_id DESC
            """
    
    # Execute the query to retrieve all attendance records
    cursor.execute(query)
        
    # Fetch all results
    task_list = cursor.fetchall()
    
    # Close the cursor and connection
    cursor.close()
    connection.close()
    
    # Render the attendance report page with the fetched records
    return render_template("tasks.html", tasks=task_list)



@app.route('/assign_task', methods=['GET', 'POST'])
def assign_task():

    # check user login
    if 'user_id' not in session:
        return redirect('/login')
    
    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':
        student_id = request.form['student_id']
        task_id = request.form['task_id']
        submission_status = request.form['submission_status']
        marks_obtained = request.form['marks_obtained']
        remarks = request.form['remarks']
        

        # SQL query to insert the assigned task into the database
        query = """INSERT INTO student_tasks (student_id, task_id, submission_status, marks_obtained, remarks, submission_date) VALUES (%s, %s, %s, %s, %s,CURDATE())"""
        cursor.execute(query, (student_id, task_id, submission_status, marks_obtained, remarks))
        
        # commit the changes to the database
        connection.commit()

        # close the cursor and connection before redirecting
        cursor.close()
        connection.close()

        # redirect to the student_tasks page after submitting the form
        return redirect('/student_tasks')

    # Fetch the list of students and tasks for the dropdowns
    cursor.execute("SELECT * FROM students ORDER BY first_name ASC")
    student_list = cursor.fetchall()

    cursor.execute("SELECT * FROM tasks ORDER BY task_name ASC")
    task_list = cursor.fetchall()

    # close the cursor and connection
    cursor.close()
    connection.close()

    return render_template('assign_task.html', students=student_list, tasks=task_list)

# Student task report page
@app.route("/student_tasks")
def student_tasks():

    # check user login
    if 'user_id' not in session:
        return redirect('/login')
        

    #create a databases connection
    connection = get_database_connection()

    # cursor object
    cursor = connection.cursor(dictionary=True)

    # SQL query to fetch assignment records along with student and task details
    query = """ SELECT student_tasks.student_task_id, student_tasks.submission_status, student_tasks.marks_obtained, student_tasks.submission_date, student_tasks.remarks, students.first_name, students.last_name, tasks.task_name, tasks.maximum_marks FROM student_tasks INNER JOIN students ON student_tasks.student_id=students.student_id INNER JOIN tasks ON student_tasks.task_id=tasks.task_id ORDER BY student_tasks.student_task_id DESC """
    

    cursor.execute(query)

    #fetch record
    task_records=cursor.fetchall()

    #close connection
    cursor.close()
    connection.close()

    #load page
    return render_template("student_tasks.html", task_records=task_records)

#Attendance summary
@app.route('/attendance_summary')
def attendance_summary():

    # check user login
    if 'user_id' not in session:
        return redirect('/login')
    
    #create a databases connection
    connection = get_database_connection()
        
    # create cursor object
    cursor = connection.cursor(dictionary=True)
        
    # SQL query to fetch attendance summary grouped by date
    query = """ SELECT attendance_date, COUNT(attendance_id) AS total_records, SUM(CASE WHEN attendance_status = 'Present' THEN 1 ELSE 0 END) AS total_present, SUM(CASE WHEN attendance_status = 'Absent' THEN 1 ELSE 0 END) AS total_absent, SUM(CASE WHEN attendance_status = 'Leave' THEN 1 ELSE 0 END) AS total_leave FROM attendance GROUP BY attendance_date ORDER BY attendance_date DESC """
            
        
    cursor.execute(query)
        
    #fetch record
    attendance_summary_records = cursor.fetchall()
        
    #close connection
    cursor.close()

    connection.close()
        
        #load page
    return render_template("attendance_summary.html", attendance_summary_records=attendance_summary_records)

@app.route('/performance_report')
def performance_report():

    # check user login
    if 'user_id' not in session:
        return redirect('/login')
    
    #creating a database connection
    connection = get_database_connection()

    #create a cursor object to execute SQL queries
    cursor = connection.cursor(dictionary=True)

    #SQL query to retrieve the performance report of students based on their task submissions and marks obtained
    query = """SELECT students.student_id,
                  students.first_name,
                  students.last_name,
                  students.course_name,
                  COUNT(student_tasks.task_id) AS total_tasks,
                  SUM(tasks.maximum_marks) AS total_marks,
                  SUM(student_tasks.marks_obtained) AS obtained_marks,
                  AVG(student_tasks.marks_obtained) AS average_marks,
                  SUM(CASE WHEN LOWER(student_tasks.submission_status) = 'submission' THEN 1 ELSE 0 END) AS submitted_tasks
           FROM students
           LEFT JOIN student_tasks ON students.student_id = student_tasks.student_id
           LEFT JOIN tasks ON student_tasks.task_id = tasks.task_id
           GROUP BY students.student_id, students.first_name, students.last_name, students.course_name
           ORDER BY obtained_marks DESC"""
    

    #execute the query to retrieve the performance report
    cursor.execute(query)

    #fetch all results
    performance_records = cursor.fetchall()

    #close the cursor and connection
    cursor.close() 
    connection.close()

    return render_template('performance_report.html', performance_records=performance_records)

if __name__ == '__main__':
    app.run(debug=True)

