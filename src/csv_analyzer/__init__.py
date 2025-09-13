"""CSV Analyzer - A production-ready CSV data analysis tool."""

__version__ = "1.0.0"
__author__ = "AI-PRO Team"
__email__ = "team@ai-pro.com"

from .analyzer import CSVAnalyzer
from .models import AnalysisResult, ColumnInfo

__all__ = ["CSVAnalyzer", "AnalysisResult", "ColumnInfo"]