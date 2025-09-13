"""Tests for data models."""

import pytest
from pydantic import ValidationError

from csv_analyzer.models import ColumnInfo, AnalysisResult


class TestColumnInfo:
    """Test cases for ColumnInfo model."""
    
    def test_column_info_valid_data(self):
        """Test ColumnInfo with valid data."""
        col_info = ColumnInfo(
            name="test_column",
            data_type="object",
            null_count=5,
            unique_count=10,
            sample_values=["value1", "value2", "value3"]
        )
        
        assert col_info.name == "test_column"
        assert col_info.data_type == "object"
        assert col_info.null_count == 5
        assert col_info.unique_count == 10
        assert col_info.sample_values == ["value1", "value2", "value3"]
    
    def test_column_info_empty_sample_values(self):
        """Test ColumnInfo with empty sample values."""
        col_info = ColumnInfo(
            name="test_column",
            data_type="int64",
            null_count=0,
            unique_count=100
        )
        
        assert col_info.sample_values == []
    
    def test_column_info_missing_required_fields(self):
        """Test ColumnInfo validation with missing required fields."""
        with pytest.raises(ValidationError):
            ColumnInfo(data_type="object", null_count=5)
    
    def test_column_info_invalid_types(self):
        """Test ColumnInfo validation with invalid types."""
        with pytest.raises(ValidationError):
            ColumnInfo(
                name="test",
                data_type="object",
                null_count="five",  # Should be int
                unique_count=10
            )


class TestAnalysisResult:
    """Test cases for AnalysisResult model."""
    
    def test_analysis_result_valid_data(self):
        """Test AnalysisResult with valid data."""
        columns = [
            ColumnInfo(name="col1", data_type="object", null_count=0, unique_count=5),
            ColumnInfo(name="col2", data_type="int64", null_count=1, unique_count=4)
        ]
        
        result = AnalysisResult(
            file_path="/path/to/file.csv",
            total_rows=100,
            total_columns=2,
            columns=columns,
            memory_usage="1.5 MB",
            analysis_summary={"numeric_columns": 1, "text_columns": 1}
        )
        
        assert result.file_path == "/path/to/file.csv"
        assert result.total_rows == 100
        assert result.total_columns == 2
        assert len(result.columns) == 2
        assert result.memory_usage == "1.5 MB"
        assert result.analysis_summary["numeric_columns"] == 1
    
    def test_analysis_result_default_values(self):
        """Test AnalysisResult with default values."""
        columns = [
            ColumnInfo(name="col1", data_type="object", null_count=0, unique_count=5)
        ]
        
        result = AnalysisResult(
            file_path="/path/to/file.csv",
            total_rows=50,
            total_columns=1,
            columns=columns
        )
        
        assert result.memory_usage is None
        assert result.analysis_summary == {}
    
    def test_analysis_result_missing_required_fields(self):
        """Test AnalysisResult validation with missing required fields."""
        with pytest.raises(ValidationError):
            AnalysisResult(
                file_path="/path/to/file.csv",
                total_rows=100
                # Missing total_columns and columns
            )
    
    def test_analysis_result_invalid_column_type(self):
        """Test AnalysisResult with invalid column type."""
        with pytest.raises(ValidationError):
            AnalysisResult(
                file_path="/path/to/file.csv",
                total_rows=100,
                total_columns=1,
                columns=["not_a_column_info_object"]  # Should be list of ColumnInfo
            )
    
    def test_analysis_result_json_serialization(self):
        """Test JSON serialization of AnalysisResult."""
        columns = [
            ColumnInfo(
                name="test_col",
                data_type="object",
                null_count=0,
                unique_count=3,
                sample_values=["a", "b", "c"]
            )
        ]
        
        result = AnalysisResult(
            file_path="/test/file.csv",
            total_rows=10,
            total_columns=1,
            columns=columns,
            memory_usage="0.1 MB",
            analysis_summary={"test": "value"}
        )
        
        json_str = result.model_dump_json()
        assert isinstance(json_str, str)
        assert "test_col" in json_str
        assert "/test/file.csv" in json_str
    
    def test_analysis_result_dict_conversion(self):
        """Test dictionary conversion of AnalysisResult."""
        columns = [
            ColumnInfo(name="col1", data_type="int64", null_count=0, unique_count=5)
        ]
        
        result = AnalysisResult(
            file_path="/test.csv",
            total_rows=5,
            total_columns=1,
            columns=columns
        )
        
        result_dict = result.model_dump()
        assert isinstance(result_dict, dict)
        assert result_dict["file_path"] == "/test.csv"
        assert result_dict["total_rows"] == 5
        assert len(result_dict["columns"]) == 1
        assert result_dict["columns"][0]["name"] == "col1"