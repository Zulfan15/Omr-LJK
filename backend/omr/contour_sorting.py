"""
Contour Sorting Module
Implementasi deteksi dan sorting contour sesuai pipeline JATISI:
- findContours untuk mendapatkan semua bubble
- Sort dari atas-ke-bawah, kiri-ke-kanan
- Kelompokkan tiap 5 lingkaran = 1 soal (A-E)
"""

import cv2
import numpy as np
from typing import List, Dict, Tuple, Any

class ContourSorter:
    def __init__(self):
        self.min_bubble_area = 30        # Turunkan untuk bubble kecil
        self.max_bubble_area = 500       # Sesuaikan dengan ukuran bubble
        self.min_aspect_ratio = 0.4      # Lebih toleran
        self.max_aspect_ratio = 2.5      # Lebih toleran
        self.min_circularity = 0.3       # Lebih toleran untuk deteksi
        
    def find_and_sort_contours(self, binary_image: np.ndarray, 
                              roi_data: Dict[str, Any], 
                              total_questions: int) -> List[Dict[str, Any]]:
        """
        Main function: find contours dan sort sesuai posisi
        
        Args:
            binary_image: Binary image hasil threshold
            roi_data: ROI data dari template
            total_questions: Jumlah soal aktif
        
        Returns:
            List of sorted contours grouped by questions
        """
        try:
            # Try Hough Circle detection first (seperti notebook)
            print(f"[CONTOUR] Trying Hough Circle detection...")
            circles_result = self._detect_bubbles_with_hough(binary_image, total_questions)
            
            if circles_result and len(circles_result) >= total_questions * 0.5:
                # At least 50% of expected questions detected
                print(f"[CONTOUR] Hough Circles successful: {len(circles_result)} question groups found")
                return circles_result
            
            print(f"[CONTOUR] Hough Circles found {len(circles_result) if circles_result else 0} groups, ")
            print(f"[CONTOUR] expected at least {int(total_questions * 0.5)}. Falling back to contour detection...")
            
            # Fallback: Find all contours
            contours, _ = cv2.findContours(
                binary_image, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
            )
            
            print(f"[CONTOUR] Total contours found: {len(contours)}")
            
            # Filter contours yang kemungkinan bubble
            bubble_contours = self._filter_bubble_contours(contours)
            
            print(f"[CONTOUR] Filtered bubble contours: {len(bubble_contours)}")
            print(f"[CONTOUR] Expected bubbles: {total_questions * 5} (for {total_questions} questions)")
            
            # Sort contours berdasarkan posisi
            sorted_contours = self._sort_contours_by_position(bubble_contours)
            
            # Group into questions (setiap 5 bubble = 1 soal A-E)
            grouped_contours = self._group_contours_by_questions(
                sorted_contours, total_questions
            )
            
            print(f"[CONTOUR] Grouped into {len(grouped_contours)} question groups")
            
            return grouped_contours
            
        except Exception as e:
            raise Exception(f"Error in find and sort contours: {str(e)}")
    
    def _filter_bubble_contours(self, contours: List[np.ndarray]) -> List[Dict[str, Any]]:
        """
        Filter contours berdasarkan karakteristik bubble
        """
        bubble_contours = []
        
        for i, contour in enumerate(contours):
            try:
                # Calculate area
                area = cv2.contourArea(contour)
                
                # Filter by area
                if not (self.min_bubble_area <= area <= self.max_bubble_area):
                    continue
                
                # Get bounding rectangle
                x, y, w, h = cv2.boundingRect(contour)
                
                # Calculate aspect ratio
                aspect_ratio = float(w) / h if h > 0 else 0
                
                # Filter by aspect ratio (bubble should be roughly circular)
                if not (self.min_aspect_ratio <= aspect_ratio <= self.max_aspect_ratio):
                    continue
                
                # Calculate circularity
                perimeter = cv2.arcLength(contour, True)
                if perimeter == 0:
                    continue
                    
                circularity = 4 * np.pi * area / (perimeter * perimeter)
                
                # Filter by circularity (should be close to 1 for circles)
                if circularity < 0.3:
                    continue
                
                # Calculate centroid
                M = cv2.moments(contour)
                if M["m00"] != 0:
                    cx = int(M["m10"] / M["m00"])
                    cy = int(M["m01"] / M["m00"])
                else:
                    cx, cy = x + w//2, y + h//2
                
                bubble_info = {
                    "contour": contour,
                    "area": area,
                    "centroid": (cx, cy),
                    "bounding_rect": (x, y, w, h),
                    "aspect_ratio": aspect_ratio,
                    "circularity": circularity,
                    "confidence": self._calculate_bubble_confidence(
                        area, aspect_ratio, circularity
                    )
                }
                
                bubble_contours.append(bubble_info)
                
            except Exception as e:
                # Skip problematic contours
                continue
        
        return bubble_contours
    
    def _detect_bubbles_with_hough(self, binary_image: np.ndarray, 
                                   total_questions: int) -> List[Dict[str, Any]]:
        """
        Detect bubbles menggunakan Hough Circle Transform (seperti notebook)
        Binary image: white background, dark bubbles
        """
        try:
            # Invert untuk Hough (Hough expects white circles on black background)
            inverted = cv2.bitwise_not(binary_image)
            
            # Parameters dari notebook
            min_dist = max(10, inverted.shape[0] // 64)  # Minimum distance between circles
            
            print(f"[HOUGH] Detecting circles with minDist={min_dist}")
            
            # HoughCircles detection
            circles = cv2.HoughCircles(
                inverted,
                cv2.HOUGH_GRADIENT,
                dp=1,
                minDist=min_dist,
                param1=200,      # Canny edge threshold
                param2=11,       # Accumulator threshold (lower = more circles)
                minRadius=6,     # Minimum bubble radius
                maxRadius=15     # Maximum bubble radius
            )
            
            if circles is None:
                print(f"[HOUGH] No circles detected")
                return []
            
            circles = np.uint16(np.around(circles))
            bubble_list = []
            
            print(f"[HOUGH] Detected {len(circles[0])} circles")
            
            # Convert circles to bubble format
            for circle in circles[0]:
                cx, cy, radius = circle[0], circle[1], circle[2]
                
                # Bounding rect
                x = max(0, cx - radius)
                y = max(0, cy - radius)
                w = radius * 2
                h = radius * 2
                
                # Create circular contour
                contour = self._create_circle_contour(cx, cy, radius)
                
                bubble_info = {
                    "contour": contour,
                    "area": np.pi * radius * radius,
                    "centroid": (cx, cy),
                    "bounding_rect": (x, y, w, h),
                    "aspect_ratio": 1.0,  # Perfect circle
                    "circularity": 1.0,   # Perfect circle
                    "confidence": 0.9     # High confidence from Hough
                }
                
                bubble_list.append(bubble_info)
            
            # Sort and group
            sorted_bubbles = self._sort_contours_by_position(bubble_list)
            
            # Debug: print first 20 bubbles positions with row_y
            print(f"[HOUGH DEBUG] First 20 sorted bubbles (x, y, row_y):")
            for i, b in enumerate(sorted_bubbles[:20]):
                cx, cy = b["centroid"]
                row_y = b.get("row_y", cy)
                print(f"  Bubble {i+1}: ({cx}, {cy}) → row_y={row_y}")
            
            # Debug: Count bubbles per row_y for first few rows
            from collections import Counter
            row_counts = Counter([b.get("row_y", b["centroid"][1]) for b in sorted_bubbles[:50]])
            print(f"[HOUGH DEBUG] Bubbles per row (first 50 bubbles):")
            for row_y in sorted(row_counts.keys())[:5]:
                print(f"  row_y={row_y}: {row_counts[row_y]} bubbles")
            
            grouped = self._group_contours_by_questions(sorted_bubbles, total_questions)
            
            # Debug: print first question group
            if grouped:
                q1 = grouped[0]
                print(f"[HOUGH DEBUG] Q1 bubbles (should be A-E left to right):")
                for opt in ['A', 'B', 'C', 'D', 'E']:
                    bubble = q1["bubbles"].get(opt)
                    if bubble:
                        cx, cy = bubble["centroid"]
                        row_y = bubble.get("row_y", cy)
                        print(f"  Option {opt}: ({cx}, {cy}) row_y={row_y}")
                    else:
                        print(f"  Option {opt}: MISSING!")
            
            return grouped
            
        except Exception as e:
            print(f"[HOUGH ERROR] {str(e)}")
            return []
    
    def _create_circle_contour(self, cx: int, cy: int, radius: int) -> np.ndarray:
        """
        Create a circular contour for Hough-detected circle
        """
        # Create points around circle
        angles = np.linspace(0, 2*np.pi, 32)
        points = []
        
        for angle in angles:
            x = int(cx + radius * np.cos(angle))
            y = int(cy + radius * np.sin(angle))
            points.append([x, y])
        
        return np.array(points, dtype=np.int32)
    
    def _calculate_bubble_confidence(self, area: float, aspect_ratio: float, 
                                   circularity: float) -> float:
        """
        Calculate confidence score untuk bubble detection
        """
        try:
            # Ideal values
            ideal_area = 300  # Adjust based on scan resolution
            ideal_aspect_ratio = 1.0
            ideal_circularity = 1.0
            
            # Calculate scores (0-1)
            area_score = 1.0 - min(1.0, abs(area - ideal_area) / ideal_area)
            ratio_score = 1.0 - abs(aspect_ratio - ideal_aspect_ratio)
            circularity_score = circularity
            
            # Weighted average
            confidence = (area_score * 0.3 + ratio_score * 0.3 + circularity_score * 0.4)
            
            return max(0.0, min(1.0, confidence))
            
        except Exception as e:
            return 0.5  # Default confidence
    
    def _sort_contours_by_position(self, bubble_contours: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Sort contours dari atas-ke-bawah, kiri-ke-kanan
        PENTING: Round Y-coordinate ke nearest 15 pixels untuk grouping baris
        """
        try:
            # Round Y to nearest 15 pixels untuk grouping baris yang sama
            for bubble in bubble_contours:
                cy = bubble["centroid"][1]
                bubble["row_y"] = round(cy / 15) * 15
            
            # Sort by rounded Y first (rows), then by X (left to right within row)
            sorted_contours = sorted(
                bubble_contours, 
                key=lambda bubble: (bubble["row_y"], bubble["centroid"][0])
            )
            
            return sorted_contours
            
        except Exception as e:
            raise Exception(f"Error sorting contours: {str(e)}")
    
    def _group_contours_by_questions(self, sorted_contours: List[Dict[str, Any]], 
                                   total_questions: int) -> List[Dict[str, Any]]:
        """
        Group contours ke dalam questions
        Setiap 5 bubble berurutan = 1 soal (A, B, C, D, E)
        """
        try:
            grouped_questions = []
            
            # Group by rows first (bubbles in same horizontal line)
            rows = self._group_contours_by_rows(sorted_contours)
            
            question_number = 1
            for row in rows:
                if question_number > total_questions:
                    break
                
                # Sort bubbles in row by x-coordinate (left to right)
                row_bubbles = sorted(row, key=lambda b: b["centroid"][0])
                
                # Group setiap 5 bubble sebagai 1 soal
                for i in range(0, len(row_bubbles), 5):
                    if question_number > total_questions:
                        break
                    
                    question_bubbles = row_bubbles[i:i+5]
                    
                    # Ensure we have exactly 5 bubbles (A, B, C, D, E)
                    if len(question_bubbles) >= 3:  # Minimum 3 pilihan
                        # Pad with None if less than 5
                        while len(question_bubbles) < 5:
                            question_bubbles.append(None)
                        
                        question_info = {
                            "question_number": question_number,
                            "bubbles": {
                                "A": question_bubbles[0],
                                "B": question_bubbles[1],
                                "C": question_bubbles[2],
                                "D": question_bubbles[3] if len(question_bubbles) > 3 else None,
                                "E": question_bubbles[4] if len(question_bubbles) > 4 else None
                            },
                            "row_position": len(grouped_questions) // 10 + 1,  # Estimasi baris
                            "column_position": len(grouped_questions) % 10 + 1   # Estimasi kolom
                        }
                        
                        grouped_questions.append(question_info)
                        question_number += 1
            
            return grouped_questions
            
        except Exception as e:
            raise Exception(f"Error grouping contours by questions: {str(e)}")
    
    def _group_contours_by_rows(self, contours: List[Dict[str, Any]]) -> List[List[Dict[str, Any]]]:
        """
        Group contours berdasarkan baris (y-coordinate yang sama)
        Gunakan row_y yang sudah di-round untuk grouping
        """
        if not contours:
            return []
        
        rows = []
        current_row = [contours[0]]
        current_y = contours[0]["row_y"]  # Gunakan rounded Y
        
        for contour in contours[1:]:
            contour_y = contour["row_y"]  # Gunakan rounded Y
            
            if contour_y == current_y:  # Exact match karena sudah di-round
                # Masih dalam baris yang sama
                current_row.append(contour)
            else:
                # Baris baru
                if current_row:
                    rows.append(current_row)
                current_row = [contour]
                current_y = contour_y
        
        # Tambahkan baris terakhir
        if current_row:
            rows.append(current_row)
        
        return rows
    
    def validate_contour_groups(self, grouped_contours: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Validate hasil grouping contours
        """
        try:
            validation_result = {
                "total_questions_found": len(grouped_contours),
                "questions_with_complete_options": 0,
                "questions_with_missing_options": 0,
                "average_confidence": 0.0,
                "issues": []
            }
            
            total_confidence = 0.0
            confidence_count = 0
            
            for question in grouped_contours:
                complete_options = sum(1 for bubble in question["bubbles"].values() if bubble is not None)
                
                if complete_options == 5:
                    validation_result["questions_with_complete_options"] += 1
                else:
                    validation_result["questions_with_missing_options"] += 1
                    validation_result["issues"].append(
                        f"Question {question['question_number']}: only {complete_options}/5 options detected"
                    )
                
                # Calculate average confidence
                for bubble in question["bubbles"].values():
                    if bubble is not None:
                        total_confidence += bubble.get("confidence", 0.5)
                        confidence_count += 1
            
            if confidence_count > 0:
                validation_result["average_confidence"] = total_confidence / confidence_count
            
            return validation_result
            
        except Exception as e:
            raise Exception(f"Error validating contour groups: {str(e)}")
    
    def visualize_contours(self, image: np.ndarray, grouped_contours: List[Dict[str, Any]]) -> np.ndarray:
        """
        Visualize detected contours untuk debugging
        """
        try:
            # Convert to color image if grayscale
            if len(image.shape) == 2:
                vis_image = cv2.cvtColor(image, cv2.COLOR_GRAY2BGR)
            else:
                vis_image = image.copy()
            
            colors = {
                "A": (0, 0, 255),    # Red
                "B": (0, 255, 0),    # Green
                "C": (255, 0, 0),    # Blue
                "D": (0, 255, 255),  # Yellow
                "E": (255, 0, 255)   # Magenta
            }
            
            for question in grouped_contours:
                question_num = question["question_number"]
                
                for option, bubble in question["bubbles"].items():
                    if bubble is not None:
                        # Draw contour
                        cv2.drawContours(vis_image, [bubble["contour"]], -1, colors[option], 2)
                        
                        # Draw centroid
                        cx, cy = bubble["centroid"]
                        cv2.circle(vis_image, (cx, cy), 3, colors[option], -1)
                        
                        # Draw question number and option
                        cv2.putText(vis_image, f"{question_num}{option}", 
                                  (cx-10, cy-10), cv2.FONT_HERSHEY_SIMPLEX, 0.4, colors[option], 1)
            
            return vis_image
            
        except Exception as e:
            raise Exception(f"Error visualizing contours: {str(e)}")