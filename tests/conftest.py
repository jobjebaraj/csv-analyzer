"""Pytest configuration and fixtures."""

import pytest
import pandas as pd
from pathlib import Path
import tempfile
import csv


@pytest.fixture
def sample_csv_data():
    """Sample CSV data for testing."""
    return [
        ["id", "first_name", "last_name", "email", "gender", "ip_address"],
        [1, "John", "Doe", "john.doe@example.com", "Male", "192.168.1.1"],
        [2, "Jane", "Smith", "jane.smith@example.com", "Female", "192.168.1.2"],
        [3, "Bob", "Johnson", "bob.johnson@example.com", "Male", "192.168.1.3"],
        [4, "Alice", "Williams", "alice.williams@example.com", "Female", "192.168.1.4"],
        [5, "Charlie", "Brown", "charlie.brown@example.com", "Male", "192.168.1.5"],
    ]


@pytest.fixture
def sample_csv_file(sample_csv_data, tmp_path):
    """Create a temporary CSV file with sample data."""
    csv_file = tmp_path / "test_data.csv"
    
    with open(csv_file, 'w', newline='') as f:
        writer = csv.writer(f)
        writer.writerows(sample_csv_data)
    
    return csv_file


@pytest.fixture
def empty_csv_file(tmp_path):
    """Create an empty CSV file for testing."""
    csv_file = tmp_path / "empty.csv"
    csv_file.touch()
    return csv_file


@pytest.fixture
def malformed_csv_file(tmp_path):
    """Create a malformed CSV file for testing."""
    csv_file = tmp_path / "malformed.csv"
    
    with open(csv_file, 'w') as f:
        f.write("id,name,email\n")
        f.write("1,John,john@example.com\n")
        f.write("2,Jane,jane@example.com,extra_field\n")  # Extra field
        f.write("3,Bob\n")  # Missing field
    
    return csv_file


@pytest.fixture
def large_csv_file(tmp_path):
    """Create a larger CSV file for performance testing."""
    csv_file = tmp_path / "large_data.csv"
    
    data = {
        'id': range(1, 1001),
        'name': [f'Person_{i}' for i in range(1, 1001)],
        'score': [i * 0.1 for i in range(1, 1001)],
        'category': ['A' if i % 2 == 0 else 'B' for i in range(1, 1001)]
    }
    
    df = pd.DataFrame(data)
    df.to_csv(csv_file, index=False)
    
    return csv_file