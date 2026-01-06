from fastapi import FastAPI
from app.orders.routes import router as orders_router
from app.auth.routes import router as auth_router

app = FastAPI(title="Order Service API", version="1.0.0")

app.include_router(auth_router, prefix="/auth", tags=["Authentication"])
app.include_router(orders_router, prefix="/orders", tags=["Orders"])

@app.get("/health")
def health_check():
    return {"status": "healthy"}
