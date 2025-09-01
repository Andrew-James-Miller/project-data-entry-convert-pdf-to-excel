# Author  Andrew James Miller
# Email   andrewmiller.professional+git@gmail.com
# Website https://www.andrewjamesmiller.org/
#
# (c) Copyright 2025 Andrew J. Miller. All rights reserved.

import pdfplumber
import pandas as pd
import os
import argparse

def extract_tables_from_pdf(pdf_path, output_dir):
    with pdfplumber.open(pdf_path) as pdf:
        for page_num, page in enumerate(pdf.pages, start=1):
            # Extract tables with custom settings for better accuracy
            tables = page.extract_tables(table_settings={
                "vertical_strategy": "lines",  # Use lines for bordered tables
                "horizontal_strategy": "lines",
                "snap_tolerance": 3,  # Adjust for merged cells
                "join_tolerance": 3,
                "intersection_tolerance": 3
            })

            for table_num, table in enumerate(tables):
                if table:  # Skip empty detections
                    df = pd.DataFrame(table[1:], columns=table[0])  # Use first row as header
                    output_file = os.path.join(output_dir, f"page_{page_num}_table_{table_num+1}.csv")
                    df.to_csv(output_file, index=False)
                    print(f"Saved: {output_file}")

def main():
    parser = argparse.ArgumentParser(description='Extract tables from a PDF file and save them as CSV files.')
    parser.add_argument('pdf_path', help='Path to the PDF file')
    parser.add_argument('--output-dir', default='extracted_tables',
                      help='Directory to save extracted tables (default: extracted_tables)')
    
    args = parser.parse_args()
    
    # Create output directory if it doesn't exist
    os.makedirs(args.output_dir, exist_ok=True)
    
    # Extract tables
    extract_tables_from_pdf(args.pdf_path, args.output_dir)

if __name__ == '__main__':
    main()