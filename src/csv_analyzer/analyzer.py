"""Core CSV analysis functionality."""

import logging
from pathlib import Path
from typing import Any, Dict, List, Optional, Union

import pandas as pd
from .models import AnalysisResult, ColumnInfo

logger = logging.getLogger(__name__)


class CSVAnalyzer:
    """A production-ready CSV analyzer."""
    
    def __init__(self, encoding: str = "utf-8", delimiter: str = ","):
        """Initialize the CSV analyzer.
        
        Args:
            encoding: File encoding to use when reading CSV files
            delimiter: CSV delimiter character
        """
        self.encoding = encoding
        self.delimiter = delimiter
        self._data: Optional[pd.DataFrame] = None
        self._file_path: Optional[str] = None
    
    def load_csv(self, file_path: Union[str, Path]) -> pd.DataFrame:
        """Load a CSV file into memory.
        
        Args:
            file_path: Path to the CSV file
            
        Returns:
            Loaded DataFrame
            
        Raises:
            FileNotFoundError: If the file doesn't exist
            pd.errors.EmptyDataError: If the file is empty
            pd.errors.ParserError: If the file can't be parsed
        """
        file_path = Path(file_path)
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        logger.info(f"Loading CSV file: {file_path}")
        
        try:
            self._data = pd.read_csv(
                file_path,
                encoding=self.encoding,
                delimiter=self.delimiter
            )
            self._file_path = str(file_path)
            logger.info(f"Successfully loaded {len(self._data)} rows and {len(self._data.columns)} columns")
            return self._data
            
        except pd.errors.EmptyDataError:
            logger.error(f"File is empty: {file_path}")
            raise
        except pd.errors.ParserError as e:
            logger.error(f"Failed to parse CSV file: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error loading CSV: {e}")
            raise
    
    def analyze(self, file_path: Optional[Union[str, Path]] = None) -> AnalysisResult:
        """Perform comprehensive analysis of the CSV data.
        
        Args:
            file_path: Optional path to CSV file. If not provided, uses previously loaded data.
            
        Returns:
            Analysis results
            
        Raises:
            ValueError: If no data is loaded and no file path provided
        """
        if file_path:
            self.load_csv(file_path)
        
        if self._data is None:
            raise ValueError("No data loaded. Provide a file path or load data first.")
        
        logger.info("Starting CSV analysis")
        
        columns_info = []
        for column in self._data.columns:
            col_data = self._data[column]
            column_info = ColumnInfo(
                name=column,
                data_type=str(col_data.dtype),
                null_count=col_data.isnull().sum(),
                unique_count=col_data.nunique(),
                sample_values=col_data.dropna().head(5).tolist()
            )
            columns_info.append(column_info)
        
        # Calculate memory usage
        memory_usage = f"{self._data.memory_usage(deep=True).sum() / 1024**2:.2f} MB"
        
        # Generate summary statistics
        summary = {
            "numeric_columns": len(self._data.select_dtypes(include=['number']).columns),
            "text_columns": len(self._data.select_dtypes(include=['object']).columns),
            "datetime_columns": len(self._data.select_dtypes(include=['datetime']).columns),
            "missing_data_percentage": (self._data.isnull().sum().sum() / 
                                      (len(self._data) * len(self._data.columns)) * 100)
        }
        
        result = AnalysisResult(
            file_path=self._file_path or "unknown",
            total_rows=len(self._data),
            total_columns=len(self._data.columns),
            columns=columns_info,
            memory_usage=memory_usage,
            analysis_summary=summary
        )
        
        logger.info("Analysis completed successfully")
        return result
    
    def get_column_data(self, column_name: str) -> pd.Series:
        """Get data for a specific column.
        
        Args:
            column_name: Name of the column
            
        Returns:
            Column data as pandas Series
            
        Raises:
            ValueError: If no data is loaded or column doesn't exist
        """
        if self._data is None:
            raise ValueError("No data loaded")
        
        if column_name not in self._data.columns:
            raise ValueError(f"Column '{column_name}' not found")
        
        return self._data[column_name]
    
    def filter_data(self, **kwargs) -> pd.DataFrame:
        """Filter data based on column conditions.
        
        Args:
            **kwargs: Column conditions as key-value pairs
            
        Returns:
            Filtered DataFrame
            
        Raises:
            ValueError: If no data is loaded
        """
        if self._data is None:
            raise ValueError("No data loaded")
        
        filtered_data = self._data.copy()
        
        for column, value in kwargs.items():
            if column in filtered_data.columns:
                filtered_data = filtered_data[filtered_data[column] == value]
        
        return filtered_data
    
    def export_analysis(self, output_path: Union[str, Path], analysis: AnalysisResult) -> None:
        """Export analysis results to JSON file.
        
        Args:
            output_path: Path for output file
            analysis: Analysis results to export
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            f.write(analysis.model_dump_json(indent=2))
        
        logger.info(f"Analysis exported to: {output_path}")
    
    @property
    def data(self) -> Optional[pd.DataFrame]:
        """Get the currently loaded data."""
        return self._data
    
    @property
    def shape(self) -> Optional[tuple]:
        """Get the shape of the currently loaded data."""
        return self._data.shape if self._data is not None else None