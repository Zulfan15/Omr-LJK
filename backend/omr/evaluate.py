"""
Evaluation Module
Implementasi evaluasi dan scoring:
- Bandingkan dengan kunci jawaban
- Hitung skor: (jawaban benar / total) × 100
- Generate detailed results dengan status per soal
"""

import json
from datetime import datetime
from typing import Dict, List, Any, Optional

class Evaluator:
    def __init__(self):
        self.default_correct_score = 1.0
        self.default_wrong_score = 0.0
        
    def evaluate_answers(self, detected_answers: Dict[int, Dict[str, Any]], 
                        answer_key: Dict[str, str], 
                        exam_config: Dict[str, Any],
                        student_id: str) -> Dict[str, Any]:
        """
        Main evaluation function
        
        Args:
            detected_answers: Hasil deteksi jawaban siswa
            answer_key: Kunci jawaban yang benar
            exam_config: Konfigurasi ujian
            student_id: ID siswa
            
        Returns:
            Hasil evaluasi lengkap
        """
        try:
            # Convert answer_key keys to integers if they're strings
            answer_key_int = {}
            for k, v in answer_key.items():
                try:
                    answer_key_int[int(k)] = v.upper()
                except (ValueError, AttributeError):
                    continue
            
            total_questions = exam_config.get("total_questions", len(answer_key_int))
            correct_score = exam_config.get("correct_score", self.default_correct_score)
            wrong_score = exam_config.get("wrong_score", self.default_wrong_score)
            
            # Evaluate setiap question
            evaluation_items = []
            total_score = 0.0
            correct_count = 0
            
            for question_num in range(1, total_questions + 1):
                item_result = self._evaluate_single_question(
                    question_num,
                    detected_answers.get(question_num),
                    answer_key_int.get(question_num),
                    correct_score,
                    wrong_score
                )
                
                # Ensure is_correct field exists for frontend
                item_result["is_correct"] = item_result.get("correct", False)
                
                evaluation_items.append(item_result)
                total_score += item_result["score"]
                
                if item_result["correct"]:
                    correct_count += 1
            
            # Calculate percentage
            max_possible_score = total_questions * correct_score
            percentage = (total_score / max_possible_score * 100) if max_possible_score > 0 else 0
            
            # Create final result
            final_result = {
                "student_id": student_id,
                "exam_title": exam_config.get("title", "Unknown Exam"),
                "score": round(total_score, 2),
                "percentage": round(percentage, 2),
                "total_questions": total_questions,
                "correct_answers": correct_count,
                "wrong_answers": len([item for item in evaluation_items if not item["correct"] and item["student_answer"] is not None]),
                "empty_answers": len([item for item in evaluation_items if item["student_answer"] is None]),
                "ambiguous_answers": len([item for item in evaluation_items if item.get("status") == "ambiguous"]),
                "items": evaluation_items,
                "created_at": datetime.now().isoformat(),
                "exam_config": exam_config
            }
            
            return final_result
            
        except Exception as e:
            raise Exception(f"Error in evaluation: {str(e)}")
    
    def _evaluate_single_question(self, question_num: int, 
                                 detected_answer: Optional[Dict[str, Any]], 
                                 correct_answer: Optional[str],
                                 correct_score: float,
                                 wrong_score: float) -> Dict[str, Any]:
        """
        Evaluate satu question
        """
        try:
            # Handle missing detected answer
            if detected_answer is None:
                return {
                    "question_number": question_num,
                    "student_answer": None,
                    "correct_answer": correct_answer,
                    "correct": False,
                    "score": wrong_score,
                    "status": "not_detected",
                    "confidence": 0.0,
                    "notes": "Question not detected in scan"
                }
            
            student_answer = detected_answer.get("selected_answer")
            detection_status = detected_answer.get("status", "unknown")
            confidence = detected_answer.get("confidence", 0.0)
            notes = detected_answer.get("notes", "")
            
            # Handle missing correct answer in key
            if correct_answer is None:
                return {
                    "question_number": question_num,
                    "student_answer": student_answer,
                    "correct_answer": None,
                    "correct": False,
                    "score": 0.0,
                    "status": "no_answer_key",
                    "confidence": confidence,
                    "notes": "No answer key provided for this question"
                }
            
            # Evaluate answer
            if student_answer is None:
                # Empty answer
                is_correct = False
                score = wrong_score
                status = "empty"
                eval_notes = "No answer selected"
                
            elif student_answer.upper() == correct_answer.upper():
                # Correct answer
                is_correct = True
                score = correct_score
                status = "correct"
                eval_notes = "Correct answer"
                
            else:
                # Wrong answer
                is_correct = False
                score = wrong_score
                status = "wrong"
                eval_notes = f"Wrong answer (selected: {student_answer}, correct: {correct_answer})"
            
            # Adjust status berdasarkan detection quality
            if detection_status == "ambiguous":
                status += "_ambiguous"
                eval_notes += " (ambiguous detection)"
            elif detection_status == "error":
                status = "detection_error"
                eval_notes += " (detection error)"
            
            return {
                "question_number": question_num,
                "student_answer": student_answer,
                "correct_answer": correct_answer,
                "correct": is_correct,
                "score": score,
                "status": status,
                "confidence": confidence,
                "notes": eval_notes,
                "detection_data": {
                    "fill_ratios": detected_answer.get("fill_ratios", {}),
                    "detection_status": detection_status,
                    "original_notes": notes
                }
            }
            
        except Exception as e:
            return {
                "question_number": question_num,
                "student_answer": None,
                "correct_answer": correct_answer,
                "correct": False,
                "score": wrong_score,
                "status": "evaluation_error",
                "confidence": 0.0,
                "notes": f"Error evaluating question: {str(e)}"
            }
    
    def generate_score_breakdown(self, evaluation_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate detailed score breakdown
        """
        try:
            items = evaluation_result["items"]
            
            breakdown = {
                "total_score": evaluation_result["score"],
                "percentage": evaluation_result["percentage"],
                "question_breakdown": {
                    "correct": len([item for item in items if item["correct"]]),
                    "wrong": len([item for item in items if not item["correct"] and item["student_answer"] is not None]),
                    "empty": len([item for item in items if item["student_answer"] is None]),
                    "ambiguous": len([item for item in items if "ambiguous" in item["status"]]),
                    "errors": len([item for item in items if "error" in item["status"]])
                },
                "score_distribution": {},
                "confidence_stats": self._calculate_confidence_stats(items),
                "problem_areas": self._identify_problem_areas(items)
            }
            
            # Score distribution
            score_counts = {}
            for item in items:
                score = item["score"]
                score_counts[score] = score_counts.get(score, 0) + 1
            breakdown["score_distribution"] = score_counts
            
            return breakdown
            
        except Exception as e:
            raise Exception(f"Error generating score breakdown: {str(e)}")
    
    def _calculate_confidence_stats(self, items: List[Dict[str, Any]]) -> Dict[str, float]:
        """
        Calculate confidence statistics
        """
        try:
            confidences = [item["confidence"] for item in items if item["confidence"] > 0]
            
            if not confidences:
                return {
                    "average": 0.0,
                    "minimum": 0.0,
                    "maximum": 0.0,
                    "low_confidence_count": 0
                }
            
            return {
                "average": sum(confidences) / len(confidences),
                "minimum": min(confidences),
                "maximum": max(confidences),
                "low_confidence_count": len([c for c in confidences if c < 0.7])
            }
            
        except Exception as e:
            return {"error": str(e)}
    
    def _identify_problem_areas(self, items: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Identify questions dengan potential problems
        """
        try:
            problems = []
            
            for item in items:
                issues = []
                
                # Low confidence
                if item["confidence"] < 0.7:
                    issues.append("low_confidence")
                
                # Ambiguous detection
                if "ambiguous" in item["status"]:
                    issues.append("ambiguous_detection")
                
                # Detection error
                if "error" in item["status"]:
                    issues.append("detection_error")
                
                # Multiple filled bubbles
                if item.get("detection_data", {}).get("detection_status") == "ambiguous":
                    issues.append("multiple_filled_bubbles")
                
                if issues:
                    problems.append({
                        "question_number": item["question_number"],
                        "issues": issues,
                        "confidence": item["confidence"],
                        "notes": item["notes"]
                    })
            
            # Sort by severity (more issues first, then by confidence)
            problems.sort(key=lambda p: (len(p["issues"]), -p["confidence"]), reverse=True)
            
            return problems
            
        except Exception as e:
            return [{"error": str(e)}]
    
    def export_detailed_results(self, evaluation_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Export detailed results untuk analysis
        """
        try:
            breakdown = self.generate_score_breakdown(evaluation_result)
            
            detailed_export = {
                "summary": {
                    "student_id": evaluation_result["student_id"],
                    "exam_title": evaluation_result["exam_title"],
                    "score": evaluation_result["score"],
                    "percentage": evaluation_result["percentage"],
                    "total_questions": evaluation_result["total_questions"],
                    "created_at": evaluation_result["created_at"]
                },
                "performance": {
                    "correct_answers": evaluation_result["correct_answers"],
                    "wrong_answers": evaluation_result["wrong_answers"],
                    "empty_answers": evaluation_result["empty_answers"],
                    "ambiguous_answers": evaluation_result["ambiguous_answers"]
                },
                "quality_metrics": breakdown["confidence_stats"],
                "problem_areas": breakdown["problem_areas"],
                "question_details": evaluation_result["items"],
                "score_breakdown": breakdown
            }
            
            return detailed_export
            
        except Exception as e:
            raise Exception(f"Error exporting detailed results: {str(e)}")
    
    def compare_with_class_average(self, evaluation_result: Dict[str, Any], 
                                 class_results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Compare student result dengan class average
        """
        try:
            if not class_results:
                return {"error": "No class results available for comparison"}
            
            # Calculate class statistics
            class_scores = [result["score"] for result in class_results]
            class_percentages = [result["percentage"] for result in class_results]
            
            class_stats = {
                "average_score": sum(class_scores) / len(class_scores),
                "average_percentage": sum(class_percentages) / len(class_percentages),
                "highest_score": max(class_scores),
                "lowest_score": min(class_scores),
                "total_students": len(class_results)
            }
            
            # Student's position
            student_score = evaluation_result["score"]
            student_percentage = evaluation_result["percentage"]
            
            better_than = len([s for s in class_scores if s < student_score])
            percentile = (better_than / len(class_scores)) * 100
            
            comparison = {
                "student_score": student_score,
                "student_percentage": student_percentage,
                "class_average_score": class_stats["average_score"],
                "class_average_percentage": class_stats["average_percentage"],
                "score_difference": student_score - class_stats["average_score"],
                "percentage_difference": student_percentage - class_stats["average_percentage"],
                "percentile_rank": percentile,
                "better_than_students": better_than,
                "class_statistics": class_stats
            }
            
            return comparison
            
        except Exception as e:
            raise Exception(f"Error comparing with class average: {str(e)}")