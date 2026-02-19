"""
FastAPI application initialization and configuration.
Entry point for the backend server.
"""
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.middleware.cors import CORSMiddleware
from app.database.connection import init_db
import os


# Create FastAPI application instance
app = FastAPI(
    title="Inventory Management System",
    description="A production-ready inventory management platform",
    version="1.0.0"
)

# Add CORS middleware for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
async def startup_event():
    """
    Application startup event handler.
    Initializes database tables on application start.
    """
    print("🚀 Starting Inventory Management System...")
    init_db()
    print("✓ Application startup complete")


@app.on_event("shutdown")
async def shutdown_event():
    """Application shutdown event handler."""
    print("⛔ Shutting down Inventory Management System")


# Health check endpoint
@app.get("/health")
async def health_check():
    """
    Health check endpoint to verify API is running.
    Returns: JSON with status information
    """
    return {
        "status": "healthy",
        "service": "Inventory Management API",
        "version": "1.0.0"
    }


# Serve static files (CSS, JS)
frontend_path = os.path.join(os.pa
@app.get("/", response_class=FileResponse)
async def root():
    """Serve the main application page."""
    index_path = os.path.join(frontend_path, "index.html")
    if os.path.exists(index_path):
        return index_path
    return FileResponse(index_path) if os.path.exists(index_path) else {"message": "Frontend not configured"}


# Serve login page
@app.get("/login", response_class=FileResponse)
async def login_page():
    """Serve the login page."""
    login_path = os.path.join(templates_path, "login.html")
    if os.path.exists(login_path):
        return login_path
    return {"error": "Login page not found"}


# Serve registration page
@app.get("/register", response_class=FileResponse)
async def register_page():
    """Serve the registration page."""
    register_path = os.path.join(templates_path, "register.html")
    if os.path.exists(register_path):
        return register_path
    return {"error": "Register page not found"}


# Serve dashboard (placeholder, will be updated in Module 3)
@app.get("/dashboard", response_class=FileResponse)
async def dashboard_page():
    """Serve the dashboard page."""
    dashboard_path = os.path.join(templates_path, "dashboard.html")
    if os.path.exists(dashboard_path):
        return dashboard_path
    # For now, return a simple HTML with a message
    return {"message": "Dashboard coming in Module 3

# Serve products page
@app.get("/products", response_class=FileResponse)
async def products_page():
    """Serve the products management page."""
    products_path = os.path.join(templates_path, "products.html")
    if os.path.exists(products_path):
        return products_path
    return {"error": "Products page not found"}
# Root endpoint - serve index.html (will be created in Module 2)
@app.get("/")
async def root():
    """Serve the main application page."""
    index_path = os.path.join(frontend_path, "index.html")
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "Welcome to Inventory Management System. Setup index.html in frontend/"}


# API root
@app.get("/api")
async def api_root():
    """API root endpoint."""
    return {
        "service": "Inventory Management API",
        "version": "1.0.0",
        "endpoints": {
            "health": "/health",
            "auth": "/api/auth",
            "inventory": "/api/inventory",
            "stock": "/api/stock"
        }
    }


# Import auth routes (Module 2)
from app.modules.auth import routes as auth_routes
app.include_router(auth_routes.router, prefix="/api", tags=["Authentication"])

# Import inventory routes (Module 3)
from app.modules.inventory import routes as inventory_routes
app.include_router(inventory_routes.router, prefix="/api", tags=["Inventory"])
# from app.modules.inventory import routes as inventory_routes
# app.include_router(inventory_routes.router, prefix="/api/inventory", tags=["Inventory"])

# Placeholder for stock routes (will be imported in Module 4)
# from app.modules.stock import routes as stock_routes
# app.include_router(stock_routes.router, prefix="/api/stock", tags=["Stock"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
