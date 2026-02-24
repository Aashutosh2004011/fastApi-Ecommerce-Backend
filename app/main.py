from fastapi import FastAPI,Request
from .database.database import init_models
from .router.user import router
from fastapi.middleware.cors import CORSMiddleware
from .authentication import login
from .router import role
from .router import userrole
from .router import category
from .router import inventory
from .router import order
from .router import payment
from .router import review
from .router import wishlist
from .router import coupondiscount
from .router import recommandation
from .router import cart
from .router import userAddress
from .router import productDiscount
from .router import userSearchquery
from .router import nav_data
from .router import timer
from fastapi.staticfiles import StaticFiles
import os
from .router import product
from fastapi.responses import JSONResponse
from jose import JWTError, ExpiredSignatureError

app = FastAPI(
    title="FastAPI E-commerce Backend",
    description="A comprehensive e-commerce backend API",
    version="1.0.0"
)

# Get allowed origins from environment variable, fallback to localhost
ALLOWED_ORIGINS = os.getenv(
    "ALLOWED_ORIGINS",
    "http://localhost:5173,http://localhost:3000"
).split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"]
)

# Modify your auth middleware to handle errors properly
@app.middleware("http")
async def auth_middleware(request: Request, call_next):
    try:
        response = await call_next(request)
        return response
    except ExpiredSignatureError:
        origin = request.headers.get("origin", ALLOWED_ORIGINS[0])
        return JSONResponse(
            status_code=401,
            content={"detail": "Signature has expired"},
            headers={
                "Access-Control-Allow-Origin": origin,
                "Access-Control-Allow-Credentials": "true",
            }
        )
    except JWTError:
        origin = request.headers.get("origin", ALLOWED_ORIGINS[0])
        return JSONResponse(
            status_code=401,
            content={"detail": "Invalid token"},
            headers={
                "Access-Control-Allow-Origin": origin,
                "Access-Control-Allow-Credentials": "true",
            }
        )

upload_directory = "uploaded_images"
os.makedirs(upload_directory, exist_ok=True)


output_directory =  "output"
os.makedirs(output_directory, exist_ok=True)

# Mount static directories
app.mount("/uploads", StaticFiles(directory=upload_directory), name="uploads")
app.mount("/static", StaticFiles(directory=output_directory), name="static")
app.include_router(router)
app.include_router(login.router)
app.include_router(role.router)
app.include_router(userrole.router)
app.include_router(category.router)
app.include_router(product.router)
app.include_router(inventory.router)
app.include_router(order.router)
app.include_router(payment.router)
app.include_router(review.router)
app.include_router(wishlist.router)
app.include_router(coupondiscount.router)
app.include_router(recommandation.router)
app.include_router(cart.router)
app.include_router(userAddress.router)
app.include_router(productDiscount.router)
app.include_router(nav_data.router)
app.include_router(userSearchquery.router)
app.include_router(timer.router)

@app.get("/")
async def root():
    """Root endpoint - API health check"""
    return {
        "message": "FastAPI E-commerce Backend API",
        "status": "running",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint for monitoring"""
    return {
        "status": "healthy",
        "service": "fastapi-ecommerce-backend"
    }

@app.on_event("startup")
async def startup_event():
    await init_models()