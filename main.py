# main.py - FastAPI Backend - FIXED VERSION

from fastapi import FastAPI, File, UploadFile, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import os
import json
import asyncio
from pathlib import Path

from utils.file_handler import FileHandler
from utils.nlp_processor import NLPProcessor

# ===== CREATE FASTAPI APP =====
app = FastAPI(title="Plagiarism Checker", version="2.0")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Setup templates
templates = Jinja2Templates(directory="templates")

# Create uploads directory
UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# Initialize handlers
file_handler = FileHandler(upload_dir=UPLOAD_DIR)
nlp_processor = NLPProcessor()

# Global file storage
file_storage = {
    "file1": None,
    "file2": None
}


# ===== ROUTES =====

@app.get("/", response_class=HTMLResponse)
async def homepage(request: Request):
    """Render homepage"""
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/upload")
async def upload_files(
    file1: UploadFile = File(None),
    file2: UploadFile = File(None)
):
    """Handle file uploads"""
    try:
        response_data = {"status": "success"}
        
        if file1:
            file1_path = await file_handler.save_file(file1)
            file_storage["file1"] = str(file1_path)
            response_data["file1"] = str(file1_path)
            response_data["file1_name"] = file1.filename
            print(f"✅ File 1 uploaded: {file1.filename}")
        
        if file2:
            file2_path = await file_handler.save_file(file2)
            file_storage["file2"] = str(file2_path)
            response_data["file2"] = str(file2_path)
            response_data["file2_name"] = file2.filename
            print(f"✅ File 2 uploaded: {file2.filename}")
        
        if not file1 and not file2:
            raise HTTPException(status_code=400, detail="No files provided")
        
        return JSONResponse(response_data)
    
    except Exception as e:
        print(f"❌ Upload error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


@app.post("/analyze")
async def analyze_similarity(
    file1_path: str = Form(None),
    file2_path: str = Form(None)
):
    """Complete plagiarism analysis"""
    try:
        file1 = file1_path or file_storage.get("file1")
        file2 = file2_path or file_storage.get("file2")
        
        if not file1 or not file2:
            raise HTTPException(status_code=400, detail="Both files required")
        
        print("\n" + "="*60)
        print("📊 ANALYSIS STARTED")
        print("="*60)
        
        # Extract text
        print("📄 Extracting text...")
        text1 = await file_handler.extract_text(file1)
        text2 = await file_handler.extract_text(file2)
        
        if not text1 or not text2:
            raise HTTPException(status_code=400, detail="Could not extract text")
        
        # Detect languages
        print("🌐 Detecting languages...")
        lang1 = nlp_processor.detect_language(text1)
        lang2 = nlp_processor.detect_language(text2)
        
        # Translate if needed
        print("🔄 Translating...")
        if lang1 != 'en':
            text1 = nlp_processor.translate_to_english(text1, lang1)
        if lang2 != 'en':
            text2 = nlp_processor.translate_to_english(text2, lang2)
        
        # Similarity
        print("🧮 Calculating similarity...")
        similarity_score = nlp_processor.calculate_similarity(text1, text2)
        
        # Entities
        print("🏷️  Extracting entities...")
        entities1 = nlp_processor.extract_entities(text1)
        entities2 = nlp_processor.extract_entities(text2)
        
        # Sentiment Analysis
        print("😊 Analyzing sentiment...")
        sentiment1 = nlp_processor.analyze_sentiment(text1)
        sentiment2 = nlp_processor.analyze_sentiment(text2)
        
        # Summarization
        print("📝 Summarizing documents...")
        summary1 = nlp_processor.summarize_text(text1)
        summary2 = nlp_processor.summarize_text(text2)
        
        # Histogram
        print("📊 Generating histogram...")
        histogram_path = nlp_processor.generate_histogram(similarity_score)
        
        result = {
            "status": "success",
            "similarity_score": round(similarity_score, 2),
            "lang1": lang1,
            "lang2": lang2,
            "entities1": entities1,
            "entities2": entities2,
            "sentiment1": sentiment1,
            "sentiment2": sentiment2,
            "summary1": summary1,
            "summary2": summary2,
            "histogram": f"/static/charts/{os.path.basename(histogram_path)}",
        }
        
        print("="*60)
        print("✅ ANALYSIS COMPLETE")
        print("="*60 + "\n")
        
        return JSONResponse(result)
    
    except Exception as e:
        print(f"❌ Analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")


@app.post("/improve")
async def improve_text(text: str = Form(...)):
    """AI Writing Assistant"""
    try:
        print("✨ Improving text...")
        improved_text = nlp_processor.improve_writing(text)
        
        return JSONResponse({
            "status": "success",
            "original": text,
            "improved": improved_text
        })
    
    except Exception as e:
        print(f"❌ Improvement error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Improvement failed: {str(e)}")


@app.post("/rewrite")
async def rewrite_text(text: str = Form(...)):
    """AI Rewriter"""
    try:
        print("✨ Rewriting text...")
        rewritten_text = nlp_processor.rewrite_text(text)
        
        return JSONResponse({
            "status": "success",
            "original": text,
            "rewritten": rewritten_text
        })
    
    except Exception as e:
        print(f"❌ Rewrite error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Rewrite failed: {str(e)}")


@app.get("/progress")
async def get_progress():
    """Return progress"""
    progress = nlp_processor.get_progress()
    return JSONResponse({"progress": progress})


# ===== STARTUP EVENT =====

@app.on_event("startup")
async def startup_event():
    """Startup"""
    print("\n" + "="*60)
    print("🚀 PLAGIARISM CHECKER v2.0 - STARTING UP")
    print("="*60)
    await nlp_processor.initialize()
    print("="*60)
    print("✅ SERVER READY - Access at http://localhost:5000")
    print("="*60 + "\n")


# ===== RUN WITH: uvicorn main:app --reload --host 0.0.0.0 --port 5000 =====
