from fastapi import FastAPI , Depends , HTTPException , BackgroundTasks
import psycopg2 
from psycopg2 import errors
from pydantic import BaseModel ,EmailStr
import bcrypt
from jose import jwt,JWTError
from fastapi.security import OAuth2PasswordBearer
import logging
import asyncio
import time
import random
import redis
import secrets
from datetime import datetime, timedelta, timezone
import os
    
app = FastAPI()

def redis_connection():
 return redis.Redis(
    host=os.getenv("REDIS_HOST"),
    port=int(os.getenv("REDIS_PORT")),
    db=0
)

logging.basicConfig(
     filename="logging.log",
     level=logging.INFO,
    format=" [%(levelname)s] %(message)s %(asctime)s"
)

async def run_with_retry(func, n):
    for i in range(1,n+1):
        try:
            await func()
            logging.info(f" {func.__name__} was completed in  {i} sattempt")
            await  asyncio.sleep(2)
            return 
        
        except Exception as e:
            logging.warning(f"Attempt {i} failed: {e}")
        if i == n:
             logging.error(f" {func.__name__} was not completed")
             
        
async def slowTask():
   if random.random() < 0.7 :
      start = time.perf_counter()
      logging.info(f"slow task  started at {start} ")
      await asyncio.sleep(10)
      end = time.perf_counter()
      logging.info(f"slow task  finished at {end} ")
   else :
          logging.error("slow task failed at runtime")  
          raise RuntimeError("slow task failed at runtime")
   

   return

SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")

class signupRequest(BaseModel):
     email: EmailStr
     password: str

class noterequest(BaseModel):
     title: str
     content: str

class email(BaseModel):
     mail: EmailStr

class verify_request(BaseModel):
     email: EmailStr
     new_password: str
     token:str

def get_connection():
     return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        port=int(os.getenv("DB_PORT"))        
       )

@app.post("/signup")
async def signup(data: signupRequest):
    conn = None
    curr = None

    try:
        # hash the password
        password = data.password
        password_bytes = password.encode("utf-8")
        hashed_password = bcrypt.hashpw(password_bytes, bcrypt.gensalt())

        email = data.email

        conn = get_connection()
        curr = conn.cursor()
        curr.execute(
            "INSERT INTO me (email, hashed_password) VALUES (%s, %s) RETURNING id;",
            (email, hashed_password)
        )
        user_id = curr.fetchone()[0]
        conn.commit()
        
    except psycopg2.IntegrityError:
        if conn:
            conn.rollback()
        raise HTTPException(status_code=409, detail="User already exists")
    
    except psycopg2.Error as e:
        if conn:
            conn.rollback()
        raise HTTPException(status_code=500, detail="Database error")
    
    except Exception as e:
        if conn:
            conn.rollback()
        raise HTTPException(status_code=500, detail="Internal server error")
    
    finally:
        if curr:
            curr.close()
        if conn:
            conn.close()
     
    return {"message": "User created successfully"}


@app.post("/login")
def login(data:signupRequest,background_tasks: BackgroundTasks,):
    loginemail=data.email
    loginpassword = data.password
    loginpassword_bytes = loginpassword.encode("utf-8")

    r=redis_connection()
    
    current_count=r.get(f"user_count:{loginemail}")

    
    
   
    if current_count is None or int(current_count)<5 :
       
       conn=None
       curr=None
       result = None

       try:

         conn=get_connection()
         curr=conn.cursor()
         curr.execute( "SELECT id, hashed_password FROM me WHERE email = %s;",(loginemail,))
         result = curr.fetchone()
         
      
    
       except psycopg2.Error:
           if conn:
              conn.rollback()
           raise HTTPException(status_code=500, detail="Database error")
    
       finally:
          if curr:
             curr.close()
          if conn:
           conn.close()  

       if result is None:
           if not r.exists(f"user_count:{loginemail}"):
              counter=1
              r.set(f"user_count:{loginemail}",counter)
              r.expire(f"user_count:{loginemail}",300)

           else:   
              r.incr(f"user_count:{loginemail}")

           r.close()
           raise HTTPException(status_code=401,detail="invalid credentials")
       stored_hash = result[1]
       stored_hash=bytes(stored_hash)
    
       if  bcrypt.checkpw(loginpassword_bytes, stored_hash):
            
            #create a token

            
            payload = {
               "user_id": result[0],
                "exp": datetime.now(timezone.utc) + timedelta(minutes=30),
                 } 
         
            token=jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

            background_tasks.add_task(run_with_retry,slowTask,5) 

            
            r.delete(f"user_count:{loginemail}")
            r.close()

            return {"access_token": token, "token_type": "bearer"}
       else:
            if not r.exists(f"user_count:{loginemail}"):
              counter=1
              r.set(f"user_count:{loginemail}",counter)
              r.expire(f"user_count:{loginemail}",300)

            else:   
              r.incr(f"user_count:{loginemail}")

            r.close()
            raise HTTPException(status_code=401, detail="Invalid credentials")
       

    else:
       r.close()
       raise HTTPException(status_code=429, detail="Too many login attempts")
    
       
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")    
         
def get_current_user(token: str= Depends(oauth2_scheme)):
  try:
      payload=jwt.decode(token,SECRET_KEY, algorithms=[ALGORITHM])
      user_id=payload["user_id"]
      return user_id
  except JWTError :
      raise HTTPException(status_code=401,detail="could not validate credentials")
      

@app.post("/request")
def request_reset(data:email):
   conn=None
   curr=None

   try:

      conn=get_connection()
      curr=conn.cursor()
      curr.execute( "SELECT id FROM me WHERE email = %s;",(data.mail,))
      id = curr.fetchone()

   except psycopg2.Error:
        if conn:
              conn.rollback()
        raise HTTPException(status_code=500, detail="Database error")
        

   finally:
      if curr:
          curr.close()
      if conn:
          conn.close()

   if id is None:
       raise HTTPException(status_code=401,detail="invalid credentials")
   

   token = secrets.token_urlsafe(32)

   r=redis_connection()

   r.set(f"reset_token:{id[0]}" , token)
   r.expire(f"reset_token:{id[0]}",300)

   r.close()


   return {"reset_token":token}


@app.post("/verify")
def verify_request(data:verify_request):

  conn=None
  curr=None

  try:
      

      conn=get_connection()
      curr=conn.cursor()
      curr.execute( "SELECT id FROM me WHERE email = %s;",(data.email,))
      id = curr.fetchone()

  except psycopg2.Error:
      if conn:
        conn.rollback()
      raise HTTPException(status_code=500, detail="Database error")
    

  finally:
      if curr:
         curr.close()
      if conn:
          conn.close()

  if id is None:
       raise HTTPException(status_code=401,detail="invalid credentials")        

  

  r=redis_connection()

  stored=r.get(f"reset_token:{id[0]}")
  
  
  


  if stored is None:
       raise HTTPException(status_code=401,detail="token not found")


  stored=stored.decode("utf-8")
  if stored==data.token:
     
     try:
      password = data.new_password
      password_bytes = password.encode("utf-8")
      hashed_password = bcrypt.hashpw(password_bytes, bcrypt.gensalt())

      conn=get_connection()
      curr=conn.cursor()
      curr.execute( "UPDATE me SET hashed_password = %s WHERE id = %s;",(hashed_password,id[0]))
      conn.commit()
      

     except psycopg2.Error:
        if conn:
           conn.rollback()
        raise HTTPException(status_code=500, detail="Database error")
    

     finally:
       if curr:
          curr.close()
       if conn:
          conn.close()
     r.delete(f"reset_token:{id[0]}")     
     r.close()
     return  {"message": "password updated successfully"}


  else:
        r.close()
        raise HTTPException(status_code=401, detail="invalid token")
        

@app.get("/me")
def endpoint(user_id=Depends(get_current_user),):
   
    r=redis_connection()
    user_email=r.hget(f"user:{user_id}","email")
    
    if user_email is None:
         conn=None
         curr=None
         try:
           conn=get_connection()
           curr=conn.cursor()
           curr.execute( "SELECT email FROM me WHERE id = %s;",(user_id,))
           email = curr.fetchone()
     
           if email is None:
             raise HTTPException(status_code=404,detail="user not found ") 
           
           if not r.exists(f"user:{user_id}"):
              
              r.hset(f"user:{user_id}",mapping={"id":user_id,"email":email[0]})
              r.expire(f"user:{user_id}",3600) 
      
            
         except psycopg2.Error as e :
             if conn: conn.rollback()
             raise HTTPException(status_code=500, detail="Database error")
           
         
         if curr:
               curr.close()
         if conn:
             conn.close()

         r.close()    
            
         return {"email": email[0]} 
         
    
    else:
       r.close()   
       logging.info("Email fetched from Redis cache")
       return{"email": user_email.decode("utf-8")}  
    
@app.post("/notes")
def create_note(note:noterequest,user_id=Depends(get_current_user)):
    conn=None
    curr=None
    try:
      conn=get_connection()
      curr=conn.cursor()
      curr.execute("INSERT INTO notes (user_id, title, content) VALUES (%s, %s, %s) RETURNING id, user_id, title, content, created_at;",(user_id,note.title,note.content))
      result=curr.fetchone()
      
      
      conn.commit() 

      

    except psycopg2.Error:
        if conn: conn.rollback()
        raise HTTPException(status_code=500, detail="Database error")
    finally:
       if curr:
          curr.close()
       if conn:
        conn.close()    
     
    return {"message": result}
          
@app.get("/notes")
def get_notes(user_id=Depends(get_current_user)):
    conn=None
    curr=None
    try:
      conn=get_connection()
      curr=conn.cursor()
      curr.execute("""SELECT id, title, content, created_at
                  FROM notes
                  WHERE user_id = %s;""",(user_id,))
      result=curr.fetchall()

      
         
    except psycopg2.Error:
        raise HTTPException(status_code=500, detail="Database error")
    finally:
       if curr:
          curr.close()
       if conn:
        conn.close() 
     
    return {
        "notes": result
        }


@app.put("/notes/{note_id}")
def update_note(note_id:int,note:noterequest,user_id=Depends(get_current_user)):
    conn=None
    curr=None
    try:
      conn=get_connection()
      curr=conn.cursor()
      curr.execute("""UPDATE notes
                     SET title = %s,
                     content = %s
                     WHERE id = %s
                     AND user_id = %s
                     RETURNING id, user_id, title, content, created_at;""",(note.title,note.content,note_id,user_id))
     
      result=curr.fetchone()
      if result is None:
        raise HTTPException(status_code=404,detail="user not found ")
      
      conn.commit()


    except psycopg2.Error:
        if conn: conn.rollback()
        raise HTTPException(status_code=500, detail="Database error")
    finally:
       if curr:
          curr.close()
       if conn:
        conn.close()  
     
    return {
        "message":'note updated successfuly',
        "id": result[0],
        "user_id": result[1],
        "title": result[2],
        "content": result[3],
        "created_at": result[4]
}


@app.delete("/notes/{note_id}")
def delete_note(note_id:int,user_id=Depends(get_current_user)):
    conn=None
    curr=None
    try:
      conn=get_connection()
      curr=conn.cursor()
      curr.execute("""DELETE FROM notes
                     WHERE id = %s
                     AND user_id = %s
                     RETURNING id;""",(note_id,user_id))
      
      result = curr.fetchone()
      if result is None:
       raise HTTPException(status_code=404,detail="Note not found ")
      conn.commit()


    except psycopg2.Error:
        if conn: conn.rollback()
        raise HTTPException(status_code=500, detail="Database error")
    finally:
       if curr:
          curr.close()
       if conn:
        conn.close() 
     
    return {
        "message":'note deleted successfuly',}