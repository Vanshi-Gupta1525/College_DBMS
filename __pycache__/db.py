import mysql.connector
from tkinter import messagebox


def get_connection():

    try:
        conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="1234@567",
            database="college_db"
        )

        return conn

    except mysql.connector.Error as e:
        messagebox.showerror(
            "Database Error",
            "MySQL Connection Failed!\n\n" + str(e)
        )
        return None