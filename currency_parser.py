# Author  Andrew James Miller
# Email   andrewmiller.professional+git@gmail.com
# Website https://www.andrewjamesmiller.org/
#
# (c) Copyright 2025 Andrew J. Miller. All rights reserved.

import pandas as pd
import re
import argparse
import sys


def is_currency_value(value):
    """
    Check if a value looks like a currency amount.

    Args:
        value: Any value to check

    Returns:
        bool: True if value appears to be currency
    """
    if not isinstance(value, str) or not value.strip():
        return False

    # Check for Euro symbol
    if '€' in value:
        return True

    # Check for German decimal format (numbers with comma as decimal separator)
    # Pattern: optional digits, optional thousand separators (.), comma, 2 digits
    german_decimal_pattern = r'^\d{1,3}(?:\.\d{3})*,\d{2}$'
    if re.match(german_decimal_pattern, value.strip()):
        return True

    # Check for simpler decimal with comma (like "0,58")
    simple_decimal_pattern = r'^\d+,\d{2}$'
    if re.match(simple_decimal_pattern, value.strip()):
        return True

    return False


def parse_currency_value(value):
    """
    Convert currency string to decimal float.

    Examples:
    - "1.000,00 €" -> 1000.00
    - "130,00 €" -> 130.00
    - "0,58" -> 0.58
    - "154,30 €" -> 154.30

    Args:
        value: Currency string or any other value

    Returns:
        float: Parsed decimal value, or original value if not parseable
    """
    if not isinstance(value, str) or not value.strip():
        return value

    # Remove € symbol and whitespace
    cleaned = value.replace('€', '').strip()

    if not cleaned:
        return value

    try:
        # Handle German format: thousand separator (.) and decimal separator (,)
        if ',' in cleaned:
            # Split by comma for decimal part
            parts = cleaned.split(',')
            if len(parts) == 2:
                integer_part = parts[0].replace('.', '')  # Remove thousand separators
                decimal_part = parts[1]
                return float(f"{integer_part}.{decimal_part}")
        else:
            # No decimal part, just remove thousand separators
            return float(cleaned.replace('.', ''))
    except ValueError:
        return value

    return value


def process_table_auto(df):
    """
    Process dataframe by automatically detecting and converting currency values.

    Args:
        df: pandas DataFrame with financial data

    Returns:
        pandas DataFrame with parsed currency values
    """
    result_df = df.copy()

    # Iterate through all cells in the dataframe
    for row_idx in range(len(df)):
        for col_idx in range(len(df.columns)):
            cell_value = df.iloc[row_idx, col_idx]

            # Check if this cell contains currency data
            if is_currency_value(cell_value):
                # Parse the currency value
                parsed_value = parse_currency_value(cell_value)
                result_df.iloc[row_idx, col_idx] = parsed_value

    return result_df


def process_table_columns(df, columns=None):
    """
    Process specific columns for currency conversion (legacy function).

    Args:
        df: pandas DataFrame with invoice data
        columns: list of column indices to process (0-based), or None for columns 1 and 3

    Returns:
        pandas DataFrame with parsed currency values
    """
    result_df = df.copy()

    if columns is None:
        columns = [1, 3]  # Default to columns 2 and 4 (0-based indexing)

    for col_idx in columns:
        if col_idx < len(df.columns):
            result_df.iloc[:, col_idx] = result_df.iloc[:, col_idx].apply(parse_currency_value)

    return result_df


def analyze_table(df):
    """
    Analyze a table to show where currency values are detected.

    Args:
        df: pandas DataFrame to analyze

    Returns:
        dict: Analysis results
    """
    currency_positions = []
    total_currency_cells = 0

    for row_idx in range(len(df)):
        for col_idx in range(len(df.columns)):
            cell_value = df.iloc[row_idx, col_idx]
            if is_currency_value(cell_value):
                currency_positions.append({
                    'row': row_idx,
                    'col': col_idx,
                    'column_index': col_idx,
                    'value': cell_value,
                    'parsed': parse_currency_value(cell_value)
                })
                total_currency_cells += 1

    return {
        'total_currency_cells': total_currency_cells,
        'currency_positions': currency_positions
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Convert Euro currency strings to decimal values in CSV files")
    parser.add_argument("input_file", help="Path to input CSV file")
    parser.add_argument("output_file", help="Path to output CSV file")
    parser.add_argument("--demo", action="store_true", help="Show sample conversions")
    parser.add_argument("--analyze", action="store_true", help="Analyze table and show detected currency positions")
    parser.add_argument("--columns", nargs="*", type=int, help="Specific columns to process (0-based index). If not specified, auto-detects all currency values")

    args = parser.parse_args()

    try:
        # Read input CSV without headers
        df = pd.read_csv(args.input_file, header=None)
        print(f"Processing: {args.input_file}")
        print(f"Table size: {len(df)} rows × {len(df.columns)} columns")

        # Analyze table if requested
        if args.analyze:
            analysis = analyze_table(df)
            print(f"\nCurrency Detection Analysis:")
            print(f"Total currency cells found: {analysis['total_currency_cells']}")

            if analysis['currency_positions']:
                print("\nDetected currency positions:")
                for pos in analysis['currency_positions']:
                    print(f"  Row {pos['row']}, Col {pos['col']}: '{pos['value']}' → {pos['parsed']}")
            else:
                print("No currency values detected.")

        # Process the table
        if args.columns:
            # Use specific columns
            print(f"Processing specific columns: {args.columns}")
            processed_df = process_table_columns(df, args.columns)
        else:
            # Auto-detect currency values
            print("Auto-detecting currency values in all columns...")
            processed_df = process_table_auto(df)

        # Show demo conversions if requested
        if args.demo:
            print("\nSample conversions:")
            print(f"'1.000,00 €' → {parse_currency_value('1.000,00 €')}")
            print(f"'130,00 €' → {parse_currency_value('130,00 €')}")
            print(f"'0,58' → {parse_currency_value('0,58')}")
            print(f"'154,30 €' → {parse_currency_value('154,30 €')}")

        # Save processed table with generic column headers
        processed_df.columns = [str(i) for i in range(len(processed_df.columns))]
        processed_df.to_csv(args.output_file, index=False)
        print(f"\nProcessed table saved to: {args.output_file}")

    except FileNotFoundError:
        print(f"Error: Input file '{args.input_file}' not found.")
        sys.exit(1)
    except Exception as e:
        print(f"Error processing file: {e}")
        sys.exit(1)
