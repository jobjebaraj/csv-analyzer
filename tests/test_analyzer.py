"""Tests for the CSVAnalyzer class."""

import pytest
import pandas as pd
from pathlib import Path

from csv_analyzer.analyzer import CSVAnalyzer
from csv_analyzer.models import AnalysisResult, ColumnInfo


class TestCSVAnalyzer:
    """Test cases for CSVAnalyzer class."""
    
    def test_init_default_params(self):
        """Test analyzer initialization with default parameters."""
        analyzer = CSVAnalyzer()
        assert analyzer.encoding == "utf-8"
        assert analyzer.delimiter == ","
        assert analyzer.data is None
        assert analyzer.shape is None
    
    def test_init_custom_params(self):
        """Test analyzer initialization with custom parameters."""
        analyzer = CSVAnalyzer(encoding="latin-1", delimiter=";")
        assert analyzer.encoding == "latin-1"
        assert analyzer.delimiter == ";"
    
    def test_load_csv_success(self, sample_csv_file):
        """Test successful CSV loading."""
        analyzer = CSVAnalyzer()
        df = analyzer.load_csv(sample_csv_file)
        
        assert isinstance(df, pd.DataFrame)
        assert len(df) == 5
        assert len(df.columns) == 6
        assert analyzer.data is not None
        assert analyzer.shape == (5, 6)
    
    def test_load_csv_file_not_found(self):
        """Test loading non-existent file."""
        analyzer = CSVAnalyzer()
        
        with pytest.raises(FileNotFoundError):
            analyzer.load_csv("nonexistent_file.csv")
    
    def test_load_csv_empty_file(self, empty_csv_file):
        """Test loading empty CSV file."""
        analyzer = CSVAnalyzer()
        
        with pytest.raises(pd.errors.EmptyDataError):
            analyzer.load_csv(empty_csv_file)
    
    def test_analyze_without_loading(self):
        """Test analysis without loading data first."""
        analyzer = CSVAnalyzer()
        
        with pytest.raises(ValueError, match="No data loaded"):
            analyzer.analyze()
    
    def test_analyze_with_file_path(self, sample_csv_file):
        """Test analysis by providing file path."""
        analyzer = CSVAnalyzer()
        result = analyzer.analyze(sample_csv_file)
        
        assert isinstance(result, AnalysisResult)
        assert result.total_rows == 5
        assert result.total_columns == 6
        assert len(result.columns) == 6
        assert result.memory_usage is not None
    
    def test_analyze_loaded_data(self, sample_csv_file):
        """Test analysis of pre-loaded data."""
        analyzer = CSVAnalyzer()
        analyzer.load_csv(sample_csv_file)
        result = analyzer.analyze()
        
        assert isinstance(result, AnalysisResult)
        assert result.total_rows == 5
        assert result.total_columns == 6
        
        # Check column information
        first_name_col = next(col for col in result.columns if col.name == "first_name")
        assert first_name_col.data_type == "object"
        assert first_name_col.null_count == 0
        assert first_name_col.unique_count == 5
        assert len(first_name_col.sample_values) <= 5
    
    def test_get_column_data_success(self, sample_csv_file):
        """Test getting column data successfully."""
        analyzer = CSVAnalyzer()
        analyzer.load_csv(sample_csv_file)
        
        first_names = analyzer.get_column_data("first_name")
        assert isinstance(first_names, pd.Series)
        assert len(first_names) == 5
        assert "John" in first_names.values
    
    def test_get_column_data_no_data_loaded(self):
        """Test getting column data without loading data."""
        analyzer = CSVAnalyzer()
        
        with pytest.raises(ValueError, match="No data loaded"):
            analyzer.get_column_data("first_name")
    
    def test_get_column_data_column_not_found(self, sample_csv_file):
        """Test getting data for non-existent column."""
        analyzer = CSVAnalyzer()
        analyzer.load_csv(sample_csv_file)
        
        with pytest.raises(ValueError, match="Column 'nonexistent' not found"):
            analyzer.get_column_data("nonexistent")
    
    def test_filter_data_success(self, sample_csv_file):
        """Test data filtering successfully."""
        analyzer = CSVAnalyzer()
        analyzer.load_csv(sample_csv_file)
        
        filtered = analyzer.filter_data(gender="Male")
        assert len(filtered) == 3
        assert all(filtered["gender"] == "Male")
    
    def test_filter_data_no_data_loaded(self):
        """Test filtering without loading data."""
        analyzer = CSVAnalyzer()
        
        with pytest.raises(ValueError, match="No data loaded"):
            analyzer.filter_data(gender="Male")
    
    def test_filter_data_multiple_conditions(self, sample_csv_file):
        """Test filtering with multiple conditions."""
        analyzer = CSVAnalyzer()
        analyzer.load_csv(sample_csv_file)
        
        filtered = analyzer.filter_data(gender="Male", first_name="John")
        assert len(filtered) == 1
        assert filtered.iloc[0]["first_name"] == "John"
    
    def test_export_analysis(self, sample_csv_file, tmp_path):
        """Test exporting analysis results."""
        analyzer = CSVAnalyzer()
        result = analyzer.analyze(sample_csv_file)
        
        output_file = tmp_path / "analysis_result.json"
        analyzer.export_analysis(output_file, result)
        
        assert output_file.exists()
        
        # Verify the exported content is valid JSON
        import json
        with open(output_file) as f:
            exported_data = json.load(f)
        
        assert exported_data["total_rows"] == 5
        assert exported_data["total_columns"] == 6
    
    def test_analysis_result_validation(self, sample_csv_file):
        """Test that analysis results contain expected data types and values."""
        analyzer = CSVAnalyzer()
        result = analyzer.analyze(sample_csv_file)
        
        # Check summary statistics
        assert "numeric_columns" in result.analysis_summary
        assert "text_columns" in result.analysis_summary
        assert "missing_data_percentage" in result.analysis_summary
        
        # Check that missing data percentage is calculated correctly
        assert result.analysis_summary["missing_data_percentage"] == 0.0
    
    def test_performance_large_file(self, large_csv_file):
        """Test performance with larger CSV files."""
        analyzer = CSVAnalyzer()
        result = analyzer.analyze(large_csv_file)
        
        assert result.total_rows == 1000
        assert result.total_columns == 4
        assert result.memory_usage is not None
        
        # Ensure all columns are analyzed
        assert len(result.columns) == 4
        
        # Check that sample values are limited
        for col in result.columns:
            assert len(col.sample_values) <= 5