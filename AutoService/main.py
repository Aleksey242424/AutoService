from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from database import engine, Base
from routers import clients, cars, mechanics, services, parts, orders

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="AutoService API", description="ПО для автосервиса")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["*"],
)

# Explicit OPTIONS handler
@app.options("/{full_path:path}")
async def options_handler(request: Request):
    return Response(
        status_code=200,
        headers={
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS",
            "Access-Control-Allow-Headers": "Content-Type, Authorization",
            "Access-Control-Allow-Credentials": "true",
        }
    )

# Include routers
app.include_router(clients.router)
app.include_router(cars.router)
app.include_router(mechanics.router)
app.include_router(services.router)
app.include_router(parts.router)
app.include_router(orders.router)

@app.get("/")
def root():
    return {"message": "AutoService API is running", "docs": "/docs"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)