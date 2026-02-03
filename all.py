from fastapi import FastAPI,HTTPException
import mysql.connector.cursor
from pydantic import BaseModel
import mysql.connector
from mysql.connector import Error
from passlib.context import CryptContext
from jose import JWTError,jwt
from datetime import timedelta,datetime
from sqlalchemy import create_engine,Column,Integer,String
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker,session

app=FastAPI()

context=CryptContext(schemes=['bcrypt'],deprecated=['auto'])

SECRET_KEY="myname"
ALGORITHM='HS256'
EXPIRE_TIME=30

# db connection
try:
    db=mysql.connector.connect(
        host='localhost',
        user='root',
        password='',
        database='exe-auth'
    )
   
except Error as err:
    print("database connection error",err)
    raise err

cursor=db.cursor(dictionary=True)

# db_url='postgres://postgres@localhost:5432/auth'

# engine=create_engine(db_url)
# sessionlocal=sessionmaker(autocommit=False,autoflush=False,bind=engine)

# base=declarative_base()


# class create_table(base):
#     __tablename__='users'
#     id=Column(Integer,primary_key=True,index=True)
#     name=Column(String,index=True)
#     age=Column(Integer,index=True)
#     email=Column(String,unique=True)
#     password=Column(String,index=True)
#     city=Column(String,index=True)

# def get_db():
#     db=sessionmaker()
#     try:
#         yield db
#     finally:
#         db.close()

# @app.get('/checkdb')
# def read_db():
#     return {"message":"database connected sucessfully"}

class registerSchema(BaseModel):
    name:str
    age:int
    email:str
    password:str
    city:str

class loginSchema(BaseModel):
    email:str
    password:str

def hashPass(password)->str:
    return context.hash(password)

async def checkUser(db,email:str):
    cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
    return cursor.fetchone()

def tokenCreate(userData:dict,expire_time:timedelta = None):
    encodeData=userData.copy()
    expire=datetime.utcnow()+(expire_time or timedelta(minutes=EXPIRE_TIME))
    encodeData.update({"exp":expire})
    finalToken=jwt.encode(encodeData,SECRET_KEY,algorithm=ALGORITHM)
    return finalToken

def verifyUser(email:str,password:str):
    cursor.execute("SELECT * FROM users WHERE email = %s",(email,))
    data=cursor.fetchone()
    if data:
        get_hashed=user_pass=data["password"]
        pass_res=context.verify(password,get_hashed)
        print(pass_res)
        if pass_res:
            dataCopy=data.copy()
            dataCopy.pop("password",None)
            gettoken=tokenCreate(dataCopy)
            return {"access_token": gettoken, "token_type": "bearer"}
        else:
            return {"message":"password incorrect"}
    else:
        return {"message":"user does't exist"}


@app.post('/register')
async def register(data:registerSchema):
    exist= await checkUser(db,email=data.email)
    if not exist:
        try:
            hash_pwd=hashPass(data.password)
            cursor.execute(f"INSERT INTO users (name,age,email,password,city) VALUES (%s,%s,%s,%s,%s)",(data.name,data.age,data.email,hash_pwd,data.city))
            db.commit()
            return {"message":"sucessfully register"}
        except Error as e:
            raise HTTPException(status_code=500, detail=str(e))
    else:
        return {"message":"user already exist"}
    
@app.post('/login')
def login(data:loginSchema):
    token=verifyUser(data.email,data.password)
    return token

@app.get('/user')
def giveUserData(data):
    print(data)
    
@app.get('/testing')
def giveUserData(data):
    print(data)