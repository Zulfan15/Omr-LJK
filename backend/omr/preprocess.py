"""
Image Preprocessing Module
Implementasi preprocessing sesuai pipeline JATISI:
1. Konversi ke grayscale
2. Gaussian Blur
3. Canny Edge Detection
4. ROI Detection untuk template
"""

import cv2
import numpy as np
from typing import Dict, List, Tuple, Any
import json

class ImagePreprocessor:
    def __init__(self):
        self.blur_kernel_size = (5, 5)
        self.canny_lower = 50
        self.canny_upper = 150
        
    def preprocess_image(self, image_path: str) -> np.ndarray:
        """
        Preprocessing utama: grayscale → blur
        Return grayscale image untuk threshold detection
        """
        try:
            # Load image
            image = cv2.imread(image_path)
            if image is None:
                raise ValueError(f"Cannot load image from {image_path}")
            
            # Convert to grayscale
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Apply Gaussian blur untuk reduce noise
            blurred = cv2.GaussianBlur(gray, self.blur_kernel_size, 0)
            
            return blurred
            
        except Exception as e:
            raise Exception(f"Error in preprocessing: {str(e)}")
    
    def find_sheet_contours(self, image: np.ndarray) -> List[np.ndarray]:
        """
        Mencari kontur lembar jawaban utama
        """
        try:
            # Find contours
            contours, _ = cv2.findContours(
                image, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
            )
            
            # Sort by area (largest first)
            contours = sorted(contours, key=cv2.contourArea, reverse=True)
            
            # Filter contours by area
            min_area = 50000  # Minimum area for sheet
            sheet_contours = [c for c in contours if cv2.contourArea(c) > min_area]
            
            return sheet_contours
            
        except Exception as e:
            raise Exception(f"Error finding sheet contours: {str(e)}")
    
    def detect_anchor_points(self, image: np.ndarray) -> List[Tuple[int, int]]:
        """
        Deteksi titik anchor hitam pada lembar jawaban
        Mencari kotak/lingkaran kecil hitam sebagai reference points
        """
        try:
            # Apply threshold to find dark regions
            _, thresh = cv2.threshold(image, 50, 255, cv2.THRESH_BINARY_INV)
            
            # Find contours of small dark regions (anchors)
            contours, _ = cv2.findContours(
                thresh, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
            )
            
            anchor_points = []
            for contour in contours:
                area = cv2.contourArea(contour)
                # Filter by area (small dark squares/circles)
                if 100 < area < 2000:
                    # Get bounding box
                    x, y, w, h = cv2.boundingRect(contour)
                    
                    # Check if it's roughly square/circular
                    aspect_ratio = float(w) / h
                    if 0.7 < aspect_ratio < 1.3:
                        center_x = x + w // 2
                        center_y = y + h // 2
                        anchor_points.append((center_x, center_y))
            
            # Sort anchor points by position (top-left to bottom-right)
            anchor_points.sort(key=lambda p: (p[1], p[0]))
            
            return anchor_points
            
        except Exception as e:
            raise Exception(f"Error detecting anchor points: {str(e)}")
    
    def generate_template_roi(self, template_path: str) -> Dict[str, Any]:
        """
        Generate ROI (Region of Interest) dari template LJK
        Mendeteksi area jawaban berdasarkan template Ljk_contoh.jpg
        """
        try:
            # Load and preprocess template
            template = cv2.imread(template_path)
            if template is None:
                raise ValueError(f"Cannot load template from {template_path}")
            
            gray = cv2.cvtColor(template, cv2.COLOR_BGR2GRAY)
            
            # Detect answer bubbles in template
            roi_data = self._analyze_template_structure(gray)
            
            return roi_data
            
        except Exception as e:
            raise Exception(f"Error generating template ROI: {str(e)}")
    
    def _analyze_template_structure(self, gray_template: np.ndarray) -> Dict[str, Any]:
        """
        Analisis struktur template untuk menentukan ROI bubble jawaban
        Disesuaikan untuk LJK dengan format 180 soal (6 kolom x 30 baris)
        """
        try:
            height, width = gray_template.shape
            
            # Untuk LJK standar dengan area jawaban di bagian bawah
            # Area jawaban biasanya dimulai setelah header (50% dari atas)
            answer_area_top = int(height * 0.50)  # 50% dari atas
            answer_area_bottom = int(height * 0.98)  # 98% dari atas
            answer_area_left = int(width * 0.05)  # 5% dari kiri
            answer_area_right = int(width * 0.95)  # 95% dari kiri
            
            # Detect circles/bubbles in answer area
            answer_roi = gray_template[
                answer_area_top:answer_area_bottom,
                answer_area_left:answer_area_right
            ]
            
            # Apply threshold untuk membantu deteksi
            _, thresh = cv2.threshold(answer_roi, 200, 255, cv2.THRESH_BINARY)
            
            # Invert untuk deteksi bubble (bubble = dark circle)
            thresh_inv = cv2.bitwise_not(thresh)
            
            # Use HoughCircles to detect bubble patterns dengan parameter yang disesuaikan
            circles = cv2.HoughCircles(
                thresh_inv,
                cv2.HOUGH_GRADIENT,
                dp=1,
                minDist=15,  # Jarak minimum antar bubble
                param1=50,
                param2=15,   # Threshold untuk deteksi circle (lebih rendah = lebih sensitif)
                minRadius=5,  # Radius minimum bubble
                maxRadius=20  # Radius maximum bubble
            )
            
            bubble_positions = []
            if circles is not None:
                circles = np.round(circles[0, :]).astype("int")
                for (x, y, r) in circles:
                    # Convert back to full image coordinates
                    actual_x = x + answer_area_left
                    actual_y = y + answer_area_top
                    bubble_positions.append({
                        "x": int(actual_x),
                        "y": int(actual_y),
                        "radius": int(r)
                    })
            
            # Sort bubbles by position (top to bottom, left to right)
            bubble_positions.sort(key=lambda b: (b["y"], b["x"]))
            
            # Group bubbles into rows (questions)
            grouped_bubbles = self._group_bubbles_by_rows(bubble_positions)
            
            roi_data = {
                "template_size": {"width": width, "height": height},
                "answer_area": {
                    "top": answer_area_top,
                    "bottom": answer_area_bottom,
                    "left": answer_area_left,
                    "right": answer_area_right
                },
                "bubble_positions": bubble_positions,
                "grouped_bubbles": grouped_bubbles,
                "total_detected_bubbles": len(bubble_positions),
                "estimated_questions": len(grouped_bubbles)
            }
            
            return roi_data
            
        except Exception as e:
            raise Exception(f"Error analyzing template structure: {str(e)}")
    
    def _group_bubbles_by_rows(self, bubbles: List[Dict]) -> List[List[Dict]]:
        """
        Kelompokkan bubble berdasarkan baris (untuk setiap soal)
        """
        if not bubbles:
            return []
        
        grouped = []
        current_row = [bubbles[0]]
        current_y = bubbles[0]["y"]
        row_tolerance = 15  # Toleransi untuk menganggap bubble dalam satu baris
        
        for bubble in bubbles[1:]:
            if abs(bubble["y"] - current_y) <= row_tolerance:
                # Bubble masih dalam baris yang sama
                current_row.append(bubble)
            else:
                # Bubble di baris baru
                if len(current_row) >= 3:  # Minimal 3 pilihan (A, B, C)
                    # Sort bubble dalam baris berdasarkan posisi x
                    current_row.sort(key=lambda b: b["x"])
                    grouped.append(current_row)
                
                current_row = [bubble]
                current_y = bubble["y"]
        
        # Tambahkan baris terakhir
        if len(current_row) >= 3:
            current_row.sort(key=lambda b: b["x"])
            grouped.append(current_row)
        
        return grouped
    
    def crop_answer_area(self, image: np.ndarray, roi_data: Dict[str, Any]) -> np.ndarray:
        """
        Crop area jawaban berdasarkan ROI data
        """
        try:
            answer_area = roi_data["answer_area"]
            cropped = image[
                answer_area["top"]:answer_area["bottom"],
                answer_area["left"]:answer_area["right"]
            ]
            return cropped
            
        except Exception as e:
            raise Exception(f"Error cropping answer area: {str(e)}")
    
    def resize_image(self, image: np.ndarray, target_width: int = 800) -> np.ndarray:
        """
        Resize image dengan mempertahankan aspect ratio
        """
        try:
            height, width = image.shape[:2]
            aspect_ratio = width / height
            target_height = int(target_width / aspect_ratio)
            
            resized = cv2.resize(image, (target_width, target_height), 
                               interpolation=cv2.INTER_AREA)
            return resized
            
        except Exception as e:
            raise Exception(f"Error resizing image: {str(e)}")