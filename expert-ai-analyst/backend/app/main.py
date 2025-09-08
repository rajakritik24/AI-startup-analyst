from fastapi import Depends, FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from typing import List
import fitz  # PyMuPDF

from . import crud, models, schemas, analysis
from .database import SessionLocal, engine

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # Allow Vite and old CRA ports
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.post("/upload/", response_model=List[schemas.Startup])
async def upload_and_analyze_file(file: UploadFile = File(...), db: Session = Depends(get_db)):
    
    contents = await file.read()
    text_content = ""

    # Check file type and extract text accordingly
    if file.content_type == 'application/pdf':
        try:
            with fitz.open(stream=contents, filetype="pdf") as doc:
                for page in doc:
                    text_content += page.get_text()
        except Exception as e:
            raise HTTPException(status_code=400, detail=f"Failed to process PDF file: {e}")
    elif file.content_type == 'text/plain':
        try:
            text_content = contents.decode('utf-8')
        except UnicodeDecodeError:
            raise HTTPException(status_code=400, detail="Failed to decode text file. Ensure it is UTF-8 encoded.")
    else:
        raise HTTPException(status_code=415, detail=f"Unsupported file type: {file.content_type}. Please upload a PDF or a plain text file.")

    if not text_content.strip():
        raise HTTPException(status_code=400, detail="Could not extract any text from the uploaded file.")

    # Analyze with Gemini - this now returns a list of insights
    insights_list = analysis.extract_insights_from_text(text_content)
    
    if not insights_list or ("error" in insights_list[0]):
        raise HTTPException(status_code=500, detail=insights_list[0].get("error", "Failed to analyze text"))

    created_startups = []
    for insights in insights_list:
        startup_name = insights.get("startup_name", "Unknown Startup")
        unique_filename = f"{file.filename}_{startup_name}"

        db_startup = crud.get_startup_by_filename(db, filename=unique_filename)
        if db_startup:
            print(f"Skipping duplicate: {unique_filename}")
            created_startups.append(db_startup) # Still return it to the frontend
            continue

        startup_to_create = schemas.StartupCreate(filename=unique_filename, analysis=insights)
        created_startup = crud.create_startup(db=db, startup=startup_to_create)
        created_startups.append(created_startup)
    
    if not created_startups:
        raise HTTPException(status_code=400, detail="All startups in this file have already been analyzed.")

    return created_startups

@app.get("/startups/", response_model=List[schemas.Startup])
def read_startups(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    startups = crud.get_startups(db, skip=skip, limit=limit)
    return startups

@app.get("/startups/{startup_id}", response_model=schemas.Startup)
def read_startup(startup_id: int, db: Session = Depends(get_db)):
    db_startup = crud.get_startup(db, startup_id=startup_id)
    if db_startup is None:
        raise HTTPException(status_code=404, detail="Startup not found")
    return db_startup
