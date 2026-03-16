import dotenv
dotenv.load_dotenv()

import os
from datetime import datetime
from fastapi import FastAPI, HTTPException, Response, Cookie, Header
from typing import Optional, Annotated
import uuid
import time
from itsdangerous import URLSafeSerializer, BadSignature

from app.models import UserCreate, LoginRequest


app = FastAPI()

SECRET_KEY = os.getenv("AUTH_SECRET_KEY")
serializer = URLSafeSerializer(SECRET_KEY)

SESSION_TIMEOUT = 300
RENEWAL_THRESHOLD = 180

sessions = {}

users_db = {
    "user123": {
        "user_id": str(uuid.uuid4()),
        "username": "user123",
        "password": "password123",
        "email": "user@example.com",
    }
}

sample_products = [
    {
        "product_id": 123,
        "name": "Smartphone",
        "category": "Electronics",
        "price": 599.99,
    },
    {
        "product_id": 456,
        "name": "Phone Case",
        "category": "Accessories",
        "price": 19.99,
    },
    {
        "product_id": 789,
        "name": "Iphone",
        "category": "Electronics",
        "price": 1299.99,
    },
    {
        "product_id": 101,
        "name": "Headphones",
        "category": "Accessories",
        "price": 99.99,
    },
    {
        "product_id": 202,
        "name": "Smartwatch",
        "category": "Electronics",
        "price": 299.99,
    },
]


@app.post("/create_user")
async def create_user(user: UserCreate):
    return user.model_dump()


@app.get("/product/{product_id}")
async def get_product(product_id: int):
    for product in sample_products:
        if product["product_id"] == product_id:
            return product
    raise HTTPException(status_code=404, detail="Product not found")


@app.get("/products/search")
async def search_products(
    keyword: str, category: Optional[str] = None, limit: int = 10
):
    results = []

    for product in sample_products:
        keyword_match = keyword.lower() in product["name"].lower()

        category_match = True
        if category is not None:
            category_match = category.lower() == product["category"].lower()

        if keyword_match and category_match:
            results.append(product)

    return results[:limit]


@app.post("/login")
async def login(credentials: LoginRequest, response: Response):
    user = users_db.get(credentials.username)
    
    if not user or user["password"] != credentials.password:
        raise HTTPException(status_code=401, detail="Invalid credentials")
    
    user_id = user["user_id"]
    current_time = int(time.time())
    
    session_data = {"user_id": user_id, "timestamp": current_time}
    signed_value = serializer.dumps(session_data)
    
    response.set_cookie(
        key="session_token",
        value=signed_value,
        httponly=True,
        secure=False,
        max_age=SESSION_TIMEOUT
    )
    
    return {"message": "Login successful"}


@app.get("/user")
async def get_user(session_token: Optional[str] = Cookie(None)):
    if not session_token or session_token not in sessions:
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    username = sessions[session_token]
    user = users_db.get(username)
    
    if not user:
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    return {
        "username": user["username"],
        "email": user["email"]
    }


@app.get("/profile")
async def get_profile(session_token: Optional[str] = Cookie(None), response: Response = None):
    if not session_token:
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    try:
        session_data = serializer.loads(session_token)
    except BadSignature:
        raise HTTPException(status_code=401, detail="Invalid session")
    
    user_id = session_data.get("user_id")
    last_activity = session_data.get("timestamp")
    
    if not user_id or not last_activity:
        raise HTTPException(status_code=401, detail="Invalid session")
    
    current_time = int(time.time())
    time_elapsed = current_time - last_activity
    
    if time_elapsed >= SESSION_TIMEOUT:
        raise HTTPException(status_code=401, detail="Session expired")
    
    user = None
    for username, user_data in users_db.items():
        if user_data["user_id"] == user_id:
            user = user_data
            break
    
    if not user:
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    if time_elapsed >= RENEWAL_THRESHOLD:
        new_session_data = {"user_id": user_id, "timestamp": current_time}
        new_signed_value = serializer.dumps(new_session_data)
        
        response.set_cookie(
            key="session_token",
            value=new_signed_value,
            httponly=True,
            secure=False,
            max_age=SESSION_TIMEOUT
        )
    
    return {
        "user_id": user["user_id"],
        "username": user["username"],
        "email": user["email"]
    }


@app.get("/headers")
async def get_headers(
    user_agent: Annotated[str, Header(alias="user-agent")],
    accept_language: Annotated[str, Header(alias="accept-language")]
):
    return {
        "User-Agent": user_agent,
        "Accept-Language": accept_language
    }


@app.get("/info")
async def get_info(
    response: Response,
    user_agent: Annotated[str, Header(alias="user-agent")],
    accept_language: Annotated[str, Header(alias="accept-language")]
):
    server_time = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%S")
    response.headers["X-Server-Time"] = server_time
    
    return {
        "message": "Добро пожаловать! Ваши заголовки успешно обработаны.",
        "headers": {
            "User-Agent": user_agent,
            "Accept-Language": accept_language
        }
    }
