from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from passlib.context import CryptContext
from auth.jwt_handler import create_token
from pymongo import MongoClient
from config import settings

router = APIRouter()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Direct connection here to avoid circular import issues
client = MongoClient(settings.mongo_uri)
db = client[settings.mongo_db_name]
users_collection = db["users"]

class LoginRequest(BaseModel):
    username: str
    password: str

class RegisterRequest(BaseModel):
    username: str
    password: str
    role: str

@router.post("/register")
def register(req: RegisterRequest):
    if req.role not in ["employee", "hr", "admin"]:
        raise HTTPException(status_code=400, detail="Invalid role")

    existing = users_collection.find_one({"username": req.username})
    if existing:
        raise HTTPException(status_code=400, detail="Username already exists")

    hashed = pwd_context.hash(req.password)
    users_collection.insert_one({
        "username": req.username,
        "password": hashed,
        "role": req.role
    })
    return {"message": "User registered successfully"}

@router.post("/login")
def login(req: LoginRequest):
    user = users_collection.find_one({"username": req.username})
    if not user or not pwd_context.verify(req.password, user["password"]):
        raise HTTPException(status_code=401, detail="Invalid username or password")

    token = create_token({
        "username": user["username"],
        "role": user["role"]
    })
    return {
        "access_token": token,
        "token_type": "bearer",
        "role": user["role"],
        "username": user["username"]
    }