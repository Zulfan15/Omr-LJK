"""
Smart OMR System - Main FastAPI Application
Implementasi sistem OMR berbasis penelitian JATISI 2021
Pipeline: Canny Edge → Threshold → Contour Sorting
"""

from fastapi import FastAPI, File, UploadFile, HTTPException, Form
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import json
import os
import uuid
import shutil
from datetime import datetime
import pandas as pd
import numpy as np
import cv2

from omr.preprocess import ImagePreprocessor
from omr.threshold_detect import ThresholdDetector
from omr.contour_sorting import ContourSorter
from omr.detect_answer import AnswerDetector
from omr.evaluate import Evaluator

app = FastAPI(
    title="Smart OMR System",
    description="Sistem OMR berbasis Canny-Threshold-ContourSorting untuk LJK",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Data directory
DATA_DIR = os.path.join(os.path.dirname(__file__), "data", "exams", "demo")
os.makedirs(DATA_DIR, exist_ok=True)

# Pydantic models
class ExamConfig(BaseModel):
    title: str
    total_questions: int
    correct_score: float = 1.0
    wrong_score: float = 0.0
    created_at: str = None

class AnswerKey(BaseModel):
    answers: Dict[int, str]  # {question_number: answer_option}
    created_at: str = None

class GradingResult(BaseModel):
    student_id: str
    score: float
    percentage: float
    total_questions: int
    correct_answers: int
    items: List[Dict[str, Any]]
    created_at: str

# Initialize OMR components
preprocessor = ImagePreprocessor()
threshold_detector = ThresholdDetector()
contour_sorter = ContourSorter()
answer_detector = AnswerDetector()
evaluator = Evaluator()

@app.get("/api/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "message": "Smart OMR System is running"}

@app.post("/api/exams")
async def create_exam_config(config: ExamConfig):
    """Simpan konfigurasi ujian"""
    try:
        config.created_at = datetime.now().isoformat()
        
        config_path = os.path.join(DATA_DIR, "exam_config.json")
        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(config.model_dump(), f, indent=2, ensure_ascii=False)
        
        return {"message": "Exam configuration saved successfully", "config": config}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving exam config: {str(e)}")

@app.get("/api/exams")
async def get_exam_config():
    """Ambil konfigurasi ujian"""
    try:
        config_path = os.path.join(DATA_DIR, "exam_config.json")
        if not os.path.exists(config_path):
            raise HTTPException(status_code=404, detail="Exam configuration not found")
        
        with open(config_path, "r", encoding="utf-8") as f:
            config = json.load(f)
        
        return config
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading exam config: {str(e)}")

@app.post("/api/answer-key")
async def save_answer_key(answer_key: AnswerKey):
    """Simpan kunci jawaban"""
    try:
        answer_key.created_at = datetime.now().isoformat()
        
        key_path = os.path.join(DATA_DIR, "answer_key.json")
        with open(key_path, "w", encoding="utf-8") as f:
            json.dump(answer_key.model_dump(), f, indent=2, ensure_ascii=False)
        
        return {"message": "Answer key saved successfully", "answer_key": answer_key}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error saving answer key: {str(e)}")

@app.get("/api/answer-key")
async def get_answer_key():
    """Ambil kunci jawaban"""
    try:
        key_path = os.path.join(DATA_DIR, "answer_key.json")
        if not os.path.exists(key_path):
            raise HTTPException(status_code=404, detail="Answer key not found")
        
        with open(key_path, "r", encoding="utf-8") as f:
            answer_key = json.load(f)
        
        return answer_key
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading answer key: {str(e)}")

@app.post("/api/template")
async def upload_template(file: UploadFile = File(...)):
    """Upload template LJK dan generate ROI"""
    try:
        if not file.filename.lower().endswith(('.jpg', '.jpeg', '.png')):
            raise HTTPException(status_code=400, detail="File must be JPG or PNG image")
        
        # Save template file
        template_path = os.path.join(DATA_DIR, "Ljk_contoh.jpg")
        with open(template_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        print(f"[TEMPLATE] Template saved to: {template_path}")
        
        # Process template to generate ROI
        roi_data = preprocessor.generate_template_roi(template_path)
        
        print(f"[TEMPLATE] ROI generated:")
        print(f"  - Template size: {roi_data['template_size']}")
        print(f"  - Answer area: {roi_data['answer_area']}")
        print(f"  - Total bubbles detected: {roi_data['total_detected_bubbles']}")
        print(f"  - Estimated questions: {roi_data.get('estimated_questions', 'N/A')}")
        
        # Save ROI data
        roi_path = os.path.join(DATA_DIR, "roi_template.json")
        with open(roi_path, "w", encoding="utf-8") as f:
            json.dump(roi_data, f, indent=2)
        
        return {
            "message": "Template uploaded and processed successfully",
            "template_path": template_path,
            "roi_data": roi_data
        }
    except Exception as e:
        print(f"[TEMPLATE ERROR] {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error processing template: {str(e)}")

@app.post("/api/grade")
async def grade_student_sheet(
    file: UploadFile = File(...),
    student_id: str = Form(...)
):
    """Process dan grade lembar jawaban siswa"""
    try:
        # Validate file
        if not file.filename.lower().endswith(('.jpg', '.jpeg', '.png')):
            raise HTTPException(status_code=400, detail="File must be JPG or PNG image")
        
        # Load configurations
        config_path = os.path.join(DATA_DIR, "exam_config.json")
        key_path = os.path.join(DATA_DIR, "answer_key.json")
        roi_path = os.path.join(DATA_DIR, "roi_template.json")
        
        if not all(os.path.exists(p) for p in [config_path, key_path, roi_path]):
            raise HTTPException(status_code=400, detail="Missing configuration files")
        
        # Load config and answer key
        with open(config_path, "r", encoding="utf-8") as f:
            exam_config = json.load(f)
        
        with open(key_path, "r", encoding="utf-8") as f:
            answer_key = json.load(f)
        
        with open(roi_path, "r", encoding="utf-8") as f:
            roi_data = json.load(f)
        
        # Save uploaded file temporarily
        temp_path = os.path.join(DATA_DIR, f"temp_{uuid.uuid4().hex}.jpg")
        with open(temp_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
        
        try:
            # OMR Processing Pipeline
            # 1. Preprocessing (grayscale + blur)
            processed_img = preprocessor.preprocess_image(temp_path)
            print(f"[DEBUG] Preprocessed image shape: {processed_img.shape}")
            
            # Save debug image
            debug_dir = os.path.join(DATA_DIR, "debug")
            os.makedirs(debug_dir, exist_ok=True)
            cv2.imwrite(os.path.join(debug_dir, f"{student_id}_1_preprocessed.jpg"), processed_img)
            
            # 2. Threshold Detection (grayscale → binary)
            binary_img = threshold_detector.apply_threshold(processed_img, method="auto")
            print(f"[DEBUG] Binary image shape: {binary_img.shape}")
            
            # Save binary debug image
            cv2.imwrite(os.path.join(debug_dir, f"{student_id}_2_binary.jpg"), binary_img)
            
            # Calculate and log white/black pixel ratio
            total_pixels = binary_img.shape[0] * binary_img.shape[1]
            white_pixels = np.sum(binary_img == 255)
            black_pixels = np.sum(binary_img == 0)
            white_ratio = white_pixels / total_pixels
            
            print(f"[DEBUG] Binary pixels - White: {white_pixels} ({white_ratio:.1%}), Black: {black_pixels} ({(1-white_ratio):.1%})")
            
            # Sanity check: if white ratio > 30%, something is wrong
            if white_ratio > 0.30:
                print(f"[WARNING] White pixel ratio too high ({white_ratio:.1%})! This may cause false detections.")
                print(f"[WARNING] Expected: <20% white (filled bubbles), >80% black (background)")
                print(f"[INFO] Debug images saved to: {debug_dir}")
            
            # 3. Contour Sorting
            contours = contour_sorter.find_and_sort_contours(
                binary_img, 
                roi_data, 
                exam_config["total_questions"]
            )
            print(f"[DEBUG] Found {len(contours)} question groups")
            
            # Validate contours
            if len(contours) < exam_config["total_questions"] * 0.5:
                print(f"[WARNING] Only found {len(contours)} groups for {exam_config['total_questions']} questions!")
                print(f"[WARNING] This might indicate detection problems. Check image quality or parameters.")
            
            # 4. Answer Detection
            detected_answers = answer_detector.detect_answers(
                binary_img,
                contours, 
                exam_config["total_questions"],
                grayscale_img=processed_img  # Pass grayscale for better fill ratio calculation
            )
            print(f"[DEBUG] Detected answers for {len(detected_answers)} questions")
            
            # Print sample detected answers
            for q_num in list(detected_answers.keys())[:3]:
                ans_data = detected_answers[q_num]
                print(f"[DEBUG] Q{q_num}: answer={ans_data.get('selected_answer')}, status={ans_data.get('status')}, fill_ratios={ans_data.get('fill_ratios')}")
            
            # 5. Evaluation
            result = evaluator.evaluate_answers(
                detected_answers,
                answer_key["answers"],
                exam_config,
                student_id
            )
            
            # Save result
            results_path = os.path.join(DATA_DIR, "results.jsonl")
            with open(results_path, "a", encoding="utf-8") as f:
                json.dump(result, f, ensure_ascii=False)
                f.write("\n")
            
            return result
            
        finally:
            # Clean up temp file
            if os.path.exists(temp_path):
                os.remove(temp_path)
                
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error grading sheet: {str(e)}")

@app.get("/api/results")
async def get_all_results():
    """Ambil semua hasil penilaian"""
    try:
        results_path = os.path.join(DATA_DIR, "results.jsonl")
        if not os.path.exists(results_path):
            return {"results": []}
        
        results = []
        with open(results_path, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    results.append(json.loads(line))
        
        return {"results": results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error loading results: {str(e)}")

@app.get("/api/export")
async def export_results():
    """Export hasil ke Excel"""
    try:
        results_path = os.path.join(DATA_DIR, "results.jsonl")
        if not os.path.exists(results_path):
            raise HTTPException(status_code=404, detail="No results found")
        
        # Load results
        results = []
        with open(results_path, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    results.append(json.loads(line))
        
        if not results:
            raise HTTPException(status_code=404, detail="No results found")
        
        # Create DataFrame
        df_data = []
        for result in results:
            df_data.append({
                "Student ID": result["student_id"],
                "Score": result["score"],
                "Percentage": result["percentage"],
                "Total Questions": result["total_questions"],
                "Correct Answers": result["correct_answers"],
                "Created At": result["created_at"]
            })
        
        df = pd.DataFrame(df_data)
        
        # Export to Excel
        export_path = os.path.join(DATA_DIR, "results_export.xlsx")
        df.to_excel(export_path, index=False, sheet_name="Results")
        
        return FileResponse(
            export_path,
            filename="omr_results.xlsx",
            media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error exporting results: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)