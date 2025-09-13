# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Structure

This is a simple Python data analysis project focused on CSV data processing. The project contains:

- **MOCK_DATA.csv**: A sample dataset with 1000 records containing personal information (id, first_name, last_name, email, gender, ip_address)
- **read_csv.py**: CSV reader using pandas library
- **read_csv_builtin.py**: CSV reader using Python's built-in csv module
- **venv/**: Python virtual environment directory

## Development Environment

The project uses a Python virtual environment located in the `venv/` directory. To activate the environment:

```bash
source venv/bin/activate  # On macOS/Linux
```

## Running the Code

There are two CSV reading implementations:

1. **Using pandas** (requires pandas installation):
   ```bash
   python read_csv.py
   ```

2. **Using built-in csv module** (no external dependencies):
   ```bash
   python read_csv_builtin.py
   ```

Both scripts read MOCK_DATA.csv and display all first names from the dataset.

## Data Structure

The CSV file contains the following columns:
- `id`: Unique identifier
- `first_name`: Person's first name
- `last_name`: Person's last name  
- `email`: Email address
- `gender`: Gender information
- `ip_address`: IP address

## Dependencies

- **pandas**: Required only for read_csv.py
- **csv**: Built-in Python module used by read_csv_builtin.py

The project demonstrates two approaches to CSV processing: one with external dependencies (pandas) and one using only Python standard library.