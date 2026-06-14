import psycopg2
import time
global_start = time.perf_counter()
print(f"start: {global_start}")
try:
   # connecting to db 
 connection_start= time.perf_counter()
 print(f"connecting: {connection_start}")
 conn = psycopg2.connect(
        host="localhost",
        dbname="test_db",
        user="vipinaggarwal",
        password="",
        port=5432
    )
 connection_end= time.perf_counter()
 print(f"connnected: {connection_end}")

 connection_time = connection_end-connection_start
 print(f"time taken : {connection_time}")

 print("Connection successful!")
 

   #cursor creation 
 curr= conn.cursor()

 curr.execute("""DROP TABLE users;
 """)
 print("Table 'users' created successfully")
 

 conn.commit()
 curr.close()
 conn.close()



except Exception as e:
    print("Table 'User' WAS NOT CREATED")
    print(e)














