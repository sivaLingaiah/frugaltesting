import asyncio
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

app = FastAPI()


# Product API
@app.get("/api/products")
async def get_products():
    return {
        "id": 1,
        "name": "Premium T-Shirt",
        "price": 999
    }


# Cart request validation
class CartRequest(BaseModel):
    quantity: int = Field(gt=0)


# Cart API
@app.post("/api/cart/quantity")
async def update_quantity(data: CartRequest):
    return {
        "quantity": data.quantity,
        "status": "success"
    }

@app.get("/api/slow")
async def slow_api():
    await asyncio.sleep(2)

    return {
        "message": "Slow API response received"
    }

# Serve frontend files
app.mount("/", StaticFiles(directory="src", html=True), name="store")
