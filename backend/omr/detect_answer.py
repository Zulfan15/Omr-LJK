"""
Answer Detection Module
Implementasi deteksi jawaban berdasarkan fill-ratio bubble:
- Hitung fill-ratio (piksel gelap / total)
- Pilih opsi dengan nilai ≥ 0.6
- Tandai ambigu bila ≥ 2 bubble > 0.6
- Kosong jika semua < 0.45
"""

import cv2
import numpy as np
from typing import List, Dict, Any, Optional, Tuple

class AnswerDetector:
    def __init__(self):
        # Turunkan threshold karena fill ratios terlalu tinggi (0.7-1.0)
        self.filled_threshold = 0.50     # BLACK ratio >= 50% = filled (turunkan dari 0.30)
        self.empty_threshold = 0.25      # BLACK ratio < 25% = empty  
        self.ambiguous_threshold = 0.50  # Threshold untuk deteksi ambigu
        
    def detect_answers(self, binary_image: np.ndarray, 
                      grouped_contours: List[Dict[str, Any]], 
                      total_questions: int,
                      grayscale_img: Optional[np.ndarray] = None) -> Dict[int, Dict[str, Any]]:
        """
        Main function: deteksi jawaban dari grouped contours
        
        Args:
            binary_image: Binary image hasil threshold
            grouped_contours: Grouped contours hasil sorting
            total_questions: Total soal aktif
            grayscale_img: Optional grayscale image untuk fill ratio calculation yang lebih akurat
        
        Returns:
            Dict of detected answers per question
        """
        try:
            detected_answers = {}
            
            # Use grayscale if available, otherwise use binary
            img_for_analysis = grayscale_img if grayscale_img is not None else binary_image
            
            for question_data in grouped_contours:
                question_num = question_data["question_number"]
                
                if question_num > total_questions:
                    break
                
                # Analyze setiap bubble dalam question
                bubble_analysis = self._analyze_question_bubbles(
                    img_for_analysis, question_data["bubbles"]
                )
                
                # Determine answer berdasarkan fill ratios
                answer_result = self._determine_answer(
                    bubble_analysis, question_num
                )
                
                detected_answers[question_num] = answer_result
            
            return detected_answers
            
        except Exception as e:
            raise Exception(f"Error detecting answers: {str(e)}")
    
    def _analyze_question_bubbles(self, binary_image: np.ndarray, 
                                 bubbles: Dict[str, Any]) -> Dict[str, Dict[str, Any]]:
        """
        Analyze fill ratio untuk setiap bubble dalam satu question
        """
        bubble_analysis = {}
        
        for option, bubble_data in bubbles.items():
            if bubble_data is None:
                bubble_analysis[option] = {
                    "fill_ratio": 0.0,
                    "pixel_count": 0,
                    "total_pixels": 0,
                    "confidence": 0.0,
                    "is_valid": False
                }
                continue
            
            try:
                # Extract bubble region
                fill_ratio, pixel_count, total_pixels = self._calculate_fill_ratio(
                    binary_image, bubble_data
                )
                
                # Calculate confidence berdasarkan fill ratio dan contour quality
                confidence = self._calculate_detection_confidence(
                    fill_ratio, bubble_data.get("confidence", 0.5)
                )
                
                bubble_analysis[option] = {
                    "fill_ratio": fill_ratio,
                    "pixel_count": pixel_count,
                    "total_pixels": total_pixels,
                    "confidence": confidence,
                    "is_valid": True,
                    "contour_data": bubble_data
                }
                
            except Exception as e:
                # Handle problematic bubbles
                bubble_analysis[option] = {
                    "fill_ratio": 0.0,
                    "pixel_count": 0,
                    "total_pixels": 0,
                    "confidence": 0.0,
                    "is_valid": False,
                    "error": str(e)
                }
        
        return bubble_analysis
    
    def _calculate_fill_ratio(self, image: np.ndarray, 
                             bubble_data: Dict[str, Any]) -> Tuple[float, int, int]:
        """
        Calculate fill ratio untuk satu bubble
        
        Notebook approach:
        1. Use GRAYSCALE image (not binary) for better discrimination
        2. Apply adaptive threshold per bubble
        3. Count dark pixels (pencil marks)
        """
        try:
            import cv2
            
            # Create mask dari contour
            contour = bubble_data["contour"]
            x, y, w, h = bubble_data["bounding_rect"]
            
            # Extract region of interest
            roi = image[y:y+h, x:x+w]
            
            if roi.size == 0:
                return 0.0, 0, 0
            
            # Check if image is grayscale or binary
            if len(roi.shape) == 2:
                # Grayscale or binary
                if np.max(roi) > 1:
                    # Grayscale - use threshold that can differentiate pencil marks (150-200) from white paper (240-255)
                    # For image with mean=233, use threshold 210-220
                    _, roi_binary = cv2.threshold(roi, 210, 255, cv2.THRESH_BINARY)
                else:
                    # Already binary
                    roi_binary = roi
            else:
                # Color image - convert to grayscale first
                roi_gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
                _, roi_binary = cv2.threshold(roi_gray, 210, 255, cv2.THRESH_BINARY)
            
            # Create mask untuk bubble area
            mask = np.zeros(roi_binary.shape, dtype=np.uint8)
            
            # Adjust contour coordinates relative to ROI
            adjusted_contour = contour - [x, y]
            cv2.fillPoly(mask, [adjusted_contour], 255)
            
            # Apply mask
            masked_roi = cv2.bitwise_and(roi_binary, mask)
            
            # Count pixels
            total_pixels = np.sum(mask == 255)
            
            if total_pixels == 0:
                return 0.0, 0, 0
            
            # Count BLACK pixels (dark = pencil marks)
            # In binary: 0 = black (filled), 255 = white (empty)
            black_pixels = np.sum(masked_roi == 0)
            white_pixels = np.sum(masked_roi == 255)
            
            # Fill ratio = proportion of BLACK pixels
            # High black ratio = FILLED
            # Low black ratio = EMPTY
            black_ratio = black_pixels / total_pixels
            
            return black_ratio, black_pixels, total_pixels
            
        except Exception as e:
            raise Exception(f"Error calculating fill ratio: {str(e)}")
    
    def _calculate_detection_confidence(self, fill_ratio: float, 
                                      contour_confidence: float) -> float:
        """
        Calculate overall confidence untuk detection
        """
        try:
            # Confidence berdasarkan fill ratio
            if fill_ratio >= self.filled_threshold:
                ratio_confidence = 1.0
            elif fill_ratio <= self.empty_threshold:
                ratio_confidence = 1.0 - fill_ratio  # Higher confidence for clearly empty
            else:
                # Ambiguous range
                ratio_confidence = 0.5
            
            # Combine dengan contour confidence
            overall_confidence = (ratio_confidence * 0.7 + contour_confidence * 0.3)
            
            return max(0.0, min(1.0, overall_confidence))
            
        except Exception as e:
            return 0.5  # Default confidence
    
    def _determine_answer(self, bubble_analysis: Dict[str, Dict[str, Any]], 
                         question_num: int) -> Dict[str, Any]:
        """
        Determine final answer berdasarkan bubble analysis
        """
        try:
            # Get valid bubbles dengan fill ratios
            valid_bubbles = {
                option: data for option, data in bubble_analysis.items()
                if data["is_valid"] and data["fill_ratio"] > 0
            }
            
            if not valid_bubbles:
                return {
                    "question_number": question_num,
                    "selected_answer": None,
                    "status": "no_valid_bubbles",
                    "confidence": 0.0,
                    "fill_ratios": {opt: data["fill_ratio"] for opt, data in bubble_analysis.items()},
                    "notes": "No valid bubbles detected"
                }
            
            # Find bubbles ABOVE filled threshold (HIGH black = filled)
            filled_bubbles = {
                option: data for option, data in valid_bubbles.items()
                if data["fill_ratio"] >= self.filled_threshold
            }
            
            # Determine answer berdasarkan filled bubbles
            if len(filled_bubbles) == 0:
                # Semua bubble kosong (low black ratio)
                return {
                    "question_number": question_num,
                    "selected_answer": None,
                    "status": "empty",
                    "confidence": 1.0,
                    "fill_ratios": {opt: data["fill_ratio"] for opt, data in bubble_analysis.items()},
                    "notes": "All bubbles empty"
                }
            
            elif len(filled_bubbles) == 1:
                # Satu bubble terisi - jawaban clear
                selected_option = list(filled_bubbles.keys())[0]
                confidence = filled_bubbles[selected_option]["confidence"]
                
                return {
                    "question_number": question_num,
                    "selected_answer": selected_option,
                    "status": "clear",
                    "confidence": confidence,
                    "fill_ratios": {opt: data["fill_ratio"] for opt, data in bubble_analysis.items()},
                    "notes": f"Clear answer: {selected_option}"
                }
            
            else:
                # Multiple bubbles terisi - ambiguous
                # Pilih yang fill ratio TERTINGGI (paling banyak black)
                best_option = max(filled_bubbles.keys(), 
                                key=lambda opt: filled_bubbles[opt]["fill_ratio"])
                
                return {
                    "question_number": question_num,
                    "selected_answer": best_option,
                    "status": "ambiguous",
                    "confidence": 0.5,
                    "fill_ratios": {opt: data["fill_ratio"] for opt, data in bubble_analysis.items()},
                    "notes": f"Multiple filled bubbles, selected: {best_option}",
                    "filled_options": list(filled_bubbles.keys())
                }
                
        except Exception as e:
            return {
                "question_number": question_num,
                "selected_answer": None,
                "status": "error",
                "confidence": 0.0,
                "fill_ratios": {},
                "notes": f"Error determining answer: {str(e)}"
            }
    
    def validate_answer_detection(self, detected_answers: Dict[int, Dict[str, Any]]) -> Dict[str, Any]:
        """
        Validate hasil answer detection
        """
        try:
            validation_result = {
                "total_questions": len(detected_answers),
                "answered_questions": 0,
                "empty_questions": 0,
                "ambiguous_questions": 0,
                "error_questions": 0,
                "average_confidence": 0.0,
                "status_breakdown": {},
                "quality_score": 0.0
            }
            
            total_confidence = 0.0
            status_counts = {}
            
            for question_num, answer_data in detected_answers.items():
                status = answer_data["status"]
                confidence = answer_data["confidence"]
                
                # Count by status
                status_counts[status] = status_counts.get(status, 0) + 1
                total_confidence += confidence
                
                if answer_data["selected_answer"] is not None:
                    validation_result["answered_questions"] += 1
                
                if status == "empty":
                    validation_result["empty_questions"] += 1
                elif status == "ambiguous":
                    validation_result["ambiguous_questions"] += 1
                elif status == "error":
                    validation_result["error_questions"] += 1
            
            # Calculate averages
            if len(detected_answers) > 0:
                validation_result["average_confidence"] = total_confidence / len(detected_answers)
            
            validation_result["status_breakdown"] = status_counts
            
            # Calculate quality score
            validation_result["quality_score"] = self._calculate_detection_quality_score(
                validation_result
            )
            
            return validation_result
            
        except Exception as e:
            raise Exception(f"Error validating answer detection: {str(e)}")
    
    def _calculate_detection_quality_score(self, validation_result: Dict[str, Any]) -> float:
        """
        Calculate quality score untuk answer detection (0-100)
        """
        try:
            total_questions = validation_result["total_questions"]
            if total_questions == 0:
                return 0.0
            
            # Scoring factors
            clear_ratio = validation_result["status_breakdown"].get("clear", 0) / total_questions
            error_ratio = validation_result["status_breakdown"].get("error", 0) / total_questions
            ambiguous_ratio = validation_result["status_breakdown"].get("ambiguous", 0) / total_questions
            avg_confidence = validation_result["average_confidence"]
            
            # Calculate score
            quality_score = (
                clear_ratio * 50 +           # Clear answers worth 50 points
                (1 - error_ratio) * 30 +     # No errors worth 30 points
                (1 - ambiguous_ratio) * 10 + # No ambiguity worth 10 points
                avg_confidence * 10          # High confidence worth 10 points
            )
            
            return max(0.0, min(100.0, quality_score))
            
        except Exception as e:
            return 50.0  # Default score
    
    def generate_detection_report(self, detected_answers: Dict[int, Dict[str, Any]]) -> str:
        """
        Generate human-readable detection report
        """
        try:
            validation = self.validate_answer_detection(detected_answers)
            
            report = f"""
ANSWER DETECTION REPORT
======================

Total Questions Processed: {validation['total_questions']}
Answered Questions: {validation['answered_questions']}
Empty Questions: {validation['empty_questions']}
Ambiguous Questions: {validation['ambiguous_questions']}
Error Questions: {validation['error_questions']}

Average Confidence: {validation['average_confidence']:.2f}
Quality Score: {validation['quality_score']:.1f}/100

Status Breakdown:
"""
            
            for status, count in validation['status_breakdown'].items():
                percentage = (count / validation['total_questions']) * 100
                report += f"- {status.title()}: {count} ({percentage:.1f}%)\n"
            
            # Add problematic questions
            problematic = []
            for q_num, answer in detected_answers.items():
                if answer['status'] in ['ambiguous', 'error']:
                    problematic.append(f"Q{q_num}: {answer['status']} - {answer['notes']}")
            
            if problematic:
                report += f"\nProblematic Questions:\n"
                for issue in problematic[:10]:  # Show first 10
                    report += f"- {issue}\n"
                
                if len(problematic) > 10:
                    report += f"... and {len(problematic) - 10} more\n"
            
            return report
            
        except Exception as e:
            return f"Error generating report: {str(e)}"