"""
Threshold Detection Module
Implementasi deteksi threshold untuk mendapatkan binary image
yang optimal untuk deteksi bubble jawaban
"""

import cv2
import numpy as np
from typing import Tuple

class ThresholdDetector:
    def __init__(self):
        self.threshold_value = 127
        self.max_value = 255
        self.adaptive_block_size = 11
        self.adaptive_c = 2
    
    def apply_threshold(self, image: np.ndarray, method: str = "adaptive") -> np.ndarray:
        """
        Apply threshold untuk mendapatkan binary image
        
        Args:
            image: Input grayscale image
            method: "simple", "adaptive", "otsu", "auto"
        
        Returns:
            Binary image (white = filled bubble, black = background)
        """
        try:
            if method == "simple":
                return self._simple_threshold(image)
            elif method == "adaptive":
                return self._adaptive_threshold(image)
            elif method == "otsu":
                return self._otsu_threshold(image)
            elif method == "auto":
                binary, _ = self.auto_threshold(image)
                return binary
            else:
                # Default: try auto threshold
                binary, _ = self.auto_threshold(image)
                return binary
                
        except Exception as e:
            raise Exception(f"Error applying threshold: {str(e)}")
    
    def _simple_threshold(self, image: np.ndarray) -> np.ndarray:
        """
        Simple binary threshold
        THRESH_BINARY_INV: Dark areas in original (filled bubbles) → White in binary
                          Light areas in original (background) → Black in binary
        """
        _, binary = cv2.threshold(
            image, self.threshold_value, self.max_value, cv2.THRESH_BINARY_INV
        )
        return binary
    
    def _adaptive_threshold(self, image: np.ndarray) -> np.ndarray:
        """
        Adaptive threshold - lebih baik untuk kondisi pencahayaan tidak merata
        THRESH_BINARY_INV: Dark areas (filled bubbles) → White in binary
        """
        binary = cv2.adaptiveThreshold(
            image,
            self.max_value,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY_INV,
            self.adaptive_block_size,
            self.adaptive_c
        )
        return binary
    
    def _otsu_threshold(self, image: np.ndarray) -> np.ndarray:
        """
        Otsu's automatic threshold selection
        THRESH_BINARY_INV: Dark areas (filled bubbles) → White in binary
        """
        _, binary = cv2.threshold(
            image, 0, self.max_value, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU
        )
        return binary
    
    def _simple_threshold_normal(self, image: np.ndarray) -> np.ndarray:
        """
        Simple binary threshold WITHOUT inversion
        For cases where background is already dark
        """
        _, binary = cv2.threshold(
            image, self.threshold_value, self.max_value, cv2.THRESH_BINARY
        )
        return binary
    
    def auto_threshold(self, image: np.ndarray) -> Tuple[np.ndarray, str]:
        """
        Automatically select best threshold method
        Mengikuti pendekatan dari notebook yang berhasil:
        1. Gunakan THRESH_BINARY biasa (bukan inverted)
        2. Hasil: white background, dark bubbles
        3. Morphology untuk Hough Circle detection
        """
        try:
            # Calculate image statistics
            mean_intensity = np.mean(image)
            std_intensity = np.std(image)
            
            print(f"[THRESHOLD] Image stats: mean={mean_intensity:.2f}, std={std_intensity:.2f}")
            
            # Gunakan pendekatan notebook: THRESH_BINARY dengan threshold 220
            # Ini menghasilkan: white background, dark filled bubbles
            print(f"[THRESHOLD] Using notebook approach: THRESH_BINARY at 220")
            _, binary = cv2.threshold(image, 220, 255, cv2.THRESH_BINARY)
            
            # Hitung black pixel ratio (filled bubbles should be black/dark)
            black_pixels = np.sum(binary == 0)
            white_pixels = np.sum(binary == 255)
            black_ratio = black_pixels / binary.size
            white_ratio = white_pixels / binary.size
            
            print(f"[THRESHOLD] Black ratio: {black_ratio:.2%} (bubbles + text)")
            print(f"[THRESHOLD] White ratio: {white_ratio:.2%} (background)")
            
            # Untuk Hough Circles, kita perlu image yang cleaner
            # Tapi TIDAK terlalu agresif seperti sebelumnya
            print(f"[THRESHOLD] Preparing for Hough Circle detection...")
            
            # Invert untuk morphology (bubble = white, bg = black)
            binary_inv = cv2.bitwise_not(binary)
            
            # Light cleanup untuk remove small noise
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2, 2))
            morph = cv2.morphologyEx(binary_inv, cv2.MORPH_OPEN, kernel, iterations=1)
            
            # Invert kembali: white bg, dark bubbles
            binary_clean = cv2.bitwise_not(morph)
            
            # Hitung ratio setelah cleanup
            black_clean = np.sum(binary_clean == 0)
            black_ratio_clean = black_clean / binary_clean.size
            print(f"[THRESHOLD] After cleanup - Black ratio: {black_ratio_clean:.2%}")
            
            return binary_clean, "notebook_hough"
            
        except Exception as e:
            print(f"[THRESHOLD ERROR] {str(e)}")
            # Fallback: simple threshold
            _, binary = cv2.threshold(image, 220, 255, cv2.THRESH_BINARY)
            return binary, "simple_fallback"
    
    def enhance_bubbles(self, binary_image: np.ndarray) -> np.ndarray:
        """
        Enhance bubble detection dengan morphological operations
        """
        try:
            # Morphological operations untuk clean up noise
            kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
            
            # Opening untuk remove noise
            opened = cv2.morphologyEx(binary_image, cv2.MORPH_OPEN, kernel)
            
            # Closing untuk fill gaps
            kernel_close = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
            closed = cv2.morphologyEx(opened, cv2.MORPH_CLOSE, kernel_close)
            
            return closed
            
        except Exception as e:
            raise Exception(f"Error enhancing bubbles: {str(e)}")
    
    def validate_binary_quality(self, binary_image: np.ndarray) -> dict:
        """
        Validate kualitas binary image untuk deteksi bubble
        """
        try:
            # Calculate metrics
            total_pixels = binary_image.shape[0] * binary_image.shape[1]
            white_pixels = np.sum(binary_image == 255)
            black_pixels = np.sum(binary_image == 0)
            
            white_ratio = white_pixels / total_pixels
            black_ratio = black_pixels / total_pixels
            
            # Find contours untuk estimasi bubble count
            contours, _ = cv2.findContours(
                binary_image, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
            )
            
            # Filter contours yang mungkin bubble
            potential_bubbles = 0
            for contour in contours:
                area = cv2.contourArea(contour)
                if 50 < area < 2000:  # Range area bubble
                    potential_bubbles += 1
            
            quality_metrics = {
                "white_ratio": white_ratio,
                "black_ratio": black_ratio,
                "total_contours": len(contours),
                "potential_bubbles": potential_bubbles,
                "quality_score": self._calculate_quality_score(
                    white_ratio, black_ratio, potential_bubbles
                )
            }
            
            return quality_metrics
            
        except Exception as e:
            raise Exception(f"Error validating binary quality: {str(e)}")
    
    def _calculate_quality_score(self, white_ratio: float, black_ratio: float, 
                                bubble_count: int) -> float:
        """
        Calculate quality score (0-100) untuk binary image
        """
        try:
            # Ideal ratios
            ideal_white_ratio = 0.85  # Sebagian besar area putih
            ideal_black_ratio = 0.15  # Sebagian kecil area hitam (bubbles, text)
            
            # Score berdasarkan ratio deviation
            white_score = max(0, 100 - abs(white_ratio - ideal_white_ratio) * 200)
            black_score = max(0, 100 - abs(black_ratio - ideal_black_ratio) * 200)
            
            # Score berdasarkan bubble count
            # Estimasi 180 soal x 5 pilihan = 900 bubbles maximum
            if 200 <= bubble_count <= 1000:
                bubble_score = 100
            elif 100 <= bubble_count <= 1500:
                bubble_score = 80
            else:
                bubble_score = 50
            
            # Weighted average
            quality_score = (white_score * 0.3 + black_score * 0.3 + bubble_score * 0.4)
            
            return min(100, max(0, quality_score))
            
        except Exception as e:
            return 50.0  # Default score if calculation fails