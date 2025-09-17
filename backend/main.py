from fastapi import FastAPI
from database import Base, engine
import models
from routers import invoices 
from fastapi.middleware.cors import CORSMiddleware
app = FastAPI(title="TechTink Invoice API")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or ["http://127.0.0.1:5500"] if you're serving frontend via Live Server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
# Create tables
Base.metadata.create_all(bind=engine)

# Routers
app.include_router(invoices.router)
