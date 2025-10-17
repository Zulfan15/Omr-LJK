"""
OMR Module Package
Smart OMR System - Computer Vision based OMR processing
"""

from .preprocess import ImagePreprocessor
from .threshold_detect import ThresholdDetector
from .contour_sorting import ContourSorter
from .detect_answer import AnswerDetector
from .evaluate import Evaluator

__version__ = "1.0.0"
__author__ = "Smart OMR System"

__all__ = [
    "ImagePreprocessor",
    "ThresholdDetector", 
    "ContourSorter",
    "AnswerDetector",
    "Evaluator"
]