from fastapi import FastAPI, HTTPException
from typing import Optional

from app.models import UserCreate


app = FastAPI()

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
    return HTTPException(status_code=404, detail="Product not found")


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
