"""
Test script untuk debugging OMR detection
"""
import cv2
import numpy as np
from omr.preprocess import ImagePreprocessor
from omr.threshold_detect import ThresholdDetector
from omr.contour_sorting import ContourSorter
from omr.detect_answer import AnswerDetector
import json
import os

# Initialize components
preprocessor = ImagePreprocessor()
threshold_detector = ThresholdDetector()
contour_sorter = ContourSorter()
answer_detector = AnswerDetector()

# Paths
DATA_DIR = os.path.join(os.path.dirname(__file__), "data", "exams", "demo")
template_path = os.path.join(DATA_DIR, "Ljk_contoh.jpg")
test_image_path = os.path.join(DATA_DIR, "test_scan.jpg")  # Your scanned answer sheet

print("=" * 60)
print("OMR DETECTION TEST")
print("=" * 60)

# Test 1: Load and preprocess
print("\n[1] Preprocessing...")
if os.path.exists(test_image_path):
    processed_img = preprocessor.preprocess_image(test_image_path)
    print(f"   ✓ Image shape: {processed_img.shape}")
    print(f"   ✓ Image type: {processed_img.dtype}")
    print(f"   ✓ Pixel range: {processed_img.min()} - {processed_img.max()}")
    
    # Save preprocessed image for inspection
    cv2.imwrite(os.path.join(DATA_DIR, "debug_1_preprocessed.jpg"), processed_img)
    print(f"   ✓ Saved to: debug_1_preprocessed.jpg")
else:
    print(f"   ✗ Test image not found: {test_image_path}")
    exit(1)

# Test 2: Apply threshold
print("\n[2] Threshold Detection...")
binary_img = threshold_detector.apply_threshold(processed_img, method="auto")
print(f"   ✓ Binary image shape: {binary_img.shape}")
print(f"   ✓ White pixels (filled): {np.sum(binary_img == 255)}")
print(f"   ✓ Black pixels (empty): {np.sum(binary_img == 0)}")
print(f"   ✓ White ratio: {np.sum(binary_img == 255) / (binary_img.shape[0] * binary_img.shape[1]):.2%}")

# Save binary image for inspection
cv2.imwrite(os.path.join(DATA_DIR, "debug_2_binary.jpg"), binary_img)
print(f"   ✓ Saved to: debug_2_binary.jpg")

# Test 3: Load ROI
print("\n[3] Loading ROI Template...")
roi_path = os.path.join(DATA_DIR, "roi_template.json")
if os.path.exists(roi_path):
    with open(roi_path, "r") as f:
        roi_data = json.load(f)
    print(f"   ✓ ROI loaded")
    print(f"   ✓ Total bubbles in template: {roi_data['total_detected_bubbles']}")
    print(f"   ✓ Answer area: {roi_data['answer_area']}")
else:
    print(f"   ✗ ROI template not found. Please upload template first!")
    exit(1)

# Test 4: Find contours
print("\n[4] Finding Contours...")
contours = contour_sorter.find_and_sort_contours(
    binary_img, 
    roi_data, 
    total_questions=40  # Test with 40 questions
)
print(f"   ✓ Found {len(contours)} question groups")

# Visualize first few questions
if contours:
    for i, q in enumerate(contours[:5]):
        print(f"   Q{q['question_number']}: {sum(1 for b in q['bubbles'].values() if b is not None)}/5 bubbles")

# Test 5: Detect answers
print("\n[5] Detecting Answers...")
detected_answers = answer_detector.detect_answers(
    binary_img, 
    contours, 
    total_questions=40
)
print(f"   ✓ Detected answers for {len(detected_answers)} questions")

# Show sample results
print("\n[6] Sample Detected Answers:")
for q_num in list(detected_answers.keys())[:10]:
    ans_data = detected_answers[q_num]
    answer = ans_data.get('selected_answer', 'None')
    status = ans_data.get('status', 'unknown')
    fill_ratios = ans_data.get('fill_ratios', {})
    
    # Format fill ratios
    ratios_str = ", ".join([f"{opt}:{ratio:.2f}" for opt, ratio in fill_ratios.items()])
    
    print(f"   Q{q_num}: {answer} ({status}) - [{ratios_str}]")

print("\n" + "=" * 60)
print("TEST COMPLETE - Check debug images in data/exams/demo/")
print("=" * 60)
