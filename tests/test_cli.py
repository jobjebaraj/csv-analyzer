"""Tests for the CLI module."""

import json
import pytest
from click.testing import CliRunner
from pathlib import Path

from csv_analyzer.cli import main


class TestCLI:
    """Test cases for CLI functionality."""
    
    def test_main_help(self):
        """Test main command help."""
        runner = CliRunner()
        result = runner.invoke(main, ["--help"])
        
        assert result.exit_code == 0
        assert "CSV Analyzer" in result.output
        assert "production-ready CSV data analysis tool" in result.output
    
    def test_analyze_command_help(self):
        """Test analyze command help."""
        runner = CliRunner()
        result = runner.invoke(main, ["analyze", "--help"])
        
        assert result.exit_code == 0
        assert "Analyze a CSV file" in result.output
    
    def test_analyze_command_success(self, sample_csv_file):
        """Test successful analyze command."""
        runner = CliRunner()
        result = runner.invoke(main, ["analyze", str(sample_csv_file)])
        
        assert result.exit_code == 0
        assert "CSV Analysis Results" in result.output
        assert "Rows: 5" in result.output
        assert "Columns: 6" in result.output
    
    def test_analyze_command_with_output(self, sample_csv_file, tmp_path):
        """Test analyze command with output file."""
        output_file = tmp_path / "results.json"
        runner = CliRunner()
        result = runner.invoke(main, [
            "analyze", 
            str(sample_csv_file),
            "--output", str(output_file)
        ])
        
        assert result.exit_code == 0
        assert output_file.exists()
        
        # Verify output file content
        with open(output_file) as f:
            data = json.load(f)
        
        assert data["total_rows"] == 5
        assert data["total_columns"] == 6
    
    def test_analyze_command_file_not_found(self):
        """Test analyze command with non-existent file."""
        runner = CliRunner()
        result = runner.invoke(main, ["analyze", "nonexistent.csv"])
        
        assert result.exit_code == 1
        assert "Error:" in result.output
    
    def test_analyze_command_custom_encoding(self, sample_csv_file):
        """Test analyze command with custom encoding."""
        runner = CliRunner()
        result = runner.invoke(main, [
            "analyze", 
            str(sample_csv_file),
            "--encoding", "utf-8",
            "--delimiter", ","
        ])
        
        assert result.exit_code == 0
        assert "CSV Analysis Results" in result.output
    
    def test_column_command_success(self, sample_csv_file):
        """Test successful column command."""
        runner = CliRunner()
        result = runner.invoke(main, [
            "column", 
            str(sample_csv_file), 
            "first_name"
        ])
        
        assert result.exit_code == 0
        assert "Column: first_name" in result.output
        assert "Total values: 5" in result.output
        assert "Unique values: 5" in result.output
        assert "John" in result.output
    
    def test_column_command_with_limit(self, sample_csv_file):
        """Test column command with custom limit."""
        runner = CliRunner()
        result = runner.invoke(main, [
            "column", 
            str(sample_csv_file), 
            "first_name",
            "--limit", "3"
        ])
        
        assert result.exit_code == 0
        assert "First 3 values:" in result.output
    
    def test_column_command_invalid_column(self, sample_csv_file):
        """Test column command with invalid column name."""
        runner = CliRunner()
        result = runner.invoke(main, [
            "column", 
            str(sample_csv_file), 
            "nonexistent_column"
        ])
        
        assert result.exit_code == 1
        assert "Error:" in result.output
    
    def test_info_command_success(self, sample_csv_file):
        """Test successful info command."""
        runner = CliRunner()
        result = runner.invoke(main, ["info", str(sample_csv_file)])
        
        assert result.exit_code == 0
        assert "File Information" in result.output
        assert "Shape: 5 rows × 6 columns" in result.output
        assert "Memory Usage:" in result.output
    
    def test_info_command_file_not_found(self):
        """Test info command with non-existent file."""
        runner = CliRunner()
        result = runner.invoke(main, ["info", "nonexistent.csv"])
        
        assert result.exit_code == 1
        assert "Error:" in result.output
    
    def test_verbose_mode(self, sample_csv_file):
        """Test verbose mode flag."""
        runner = CliRunner()
        result = runner.invoke(main, [
            "--verbose", 
            "analyze", 
            str(sample_csv_file)
        ])
        
        assert result.exit_code == 0
        # Verbose mode should still work, just with more logging
        assert "CSV Analysis Results" in result.output
    
    def test_analyze_command_empty_file(self, empty_csv_file):
        """Test analyze command with empty file."""
        runner = CliRunner()
        result = runner.invoke(main, ["analyze", str(empty_csv_file)])
        
        assert result.exit_code == 1
        assert "Error:" in result.output
    
    def test_large_file_analysis(self, large_csv_file):
        """Test analyzing a larger file."""
        runner = CliRunner()
        result = runner.invoke(main, ["analyze", str(large_csv_file)])
        
        assert result.exit_code == 0
        assert "Rows: 1,000" in result.output
        assert "Columns: 4" in result.output