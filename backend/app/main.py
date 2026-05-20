from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.routers import auth, users, categories, products, orders, debts

app = FastAPI(
    title="BinOro API",
    description="Backend REST API para BinOroApp - Gestión de tienda de barrio",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(categories.router)
app.include_router(products.router)
app.include_router(orders.router)
app.include_router(debts.router)


@app.get("/")
def root():
    return {
        "app": "BinOro API",
        "version": "1.0.0",
        "docs": "/docs",
    }
