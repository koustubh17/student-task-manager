import mysql.connector

# function for database connection
def get_database_connection():
    #database connection Deatails
    connection = mysql.connector.connect(
        host = "gateway01.ap-southeast-1.prod.aws.tidbcloud.com",
        user = "3LdQQaxVvMaknpr.root",
        password = "nIfwhXToMgdf5t1W",
        database = "student_task_manager",
        port=4000
    )
    return connection

