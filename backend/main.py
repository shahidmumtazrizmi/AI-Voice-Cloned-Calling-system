from fastapi import FastAPI
from routes import customers, calls, analytics
from middleware.cors import setup_production_cors
import os

app = FastAPI(
    title="Voice-Cloned Calling System API",
    description="API for managing voice-cloned calls and customer interactions",
    version="1.0.0"
)

# Setup CORS for production
allowed_origins = os.getenv("ALLOWED_ORIGINS", "").split(",")
setup_production_cors(app, allowed_origins)

# Include routers
app.include_router(customers.router, prefix="/api/customers", tags=["customers"])
app.include_router(calls.router, prefix="/api/calls", tags=["calls"])
app.include_router(analytics.router, prefix="/api/analytics", tags=["analytics"])

@app.get("/")
async def root():
    return {"message": "Voice-Cloned Calling System API is running"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)