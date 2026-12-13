from db import get_connection

conn = get_connection()

if conn:
    print("DATABASE CONNECTED SUCCESSFULLY")
    conn.close()
else:
    print("DATABASE CONNECTION FAILED")
    