# This code base is for going into each slide and automating the non thinkcell entries for our references.  
# This will only take up data entries in tables & non-thinkcell charts if they are not present. 


import pandas as pd
import json
import subprocess
import csv
from collections import defaultdict
from pptx import Presentation
import sys
sys.path.append("C:/Users/danish.shaik.lv/Documents/PRUSA FY24 H2/Insights Deck Automation/Insights_Deck_Automation")

from pptx.util import Pt  # For setting font size in points

# Define the desired font style and size
desired_font_name = 'Calibri'  # Set your preferred font name
desired_font_size = Pt(11) 


def retrieve_relevant_data(): 

    input_path = r"C:\Users\danish.shaik.lv\Documents\PRUSA FY24 H2\Insights Deck Automation\Insights_Deck_Automation\Excel_Templates\Slide24\Slide24.xlsx"

    # Load all sheets into a dictionary of DataFrames
    dataframes = pd.read_excel(input_path, sheet_name=None, engine='openpyxl')

    # Access individual sheets by their sheet names
    df_chart1 = dataframes["Chart 1"]
    df_table1 = dataframes["Growth Drivers"]
    df_additional = dataframes["Growth rates of growth drivers"]
    
    

    return df_chart1,df_table1,df_additional


# function to go through the deck & fill in the data from the tables 
def fill_non_think_cell_data_slide24(template_path,output_location):
    df_chart1,df_table1,df_additional = retrieve_relevant_data()

    

    # Opening a Ppt object & going to the slide number (indexed to 0)
    prs = Presentation(template_path)

    # Get the specified slide
    slide = prs.slides[0]

    # Find the tables in the slide
    tables = []
    table_count = 0
    for shape in slide.shapes:
        #print(f"Checking shape: {shape} | Shape Type: {type(shape)}")
        if shape.has_table:
            tables.append(shape.table)
            table_count += 1  # Increment the counter for each table found
            print(f"Table found: {shape} | Table count: {table_count}")

    # Print the number of tables found
    print(f"Number of tables found on the slide: {table_count}")

    if table_count == 0:
        raise ValueError("No table found on slide")

    # # Check if there are at least two tables
    # if table_count < 2:
    #     raise ValueError("Not enough tables found. Two tables are required.")

    # Find the tables in the slide
    tables = []
    table_count = 0
    for shape in slide.shapes:
        #print(f"Checking shape: {shape} | Shape Type: {type(shape)}")
        if shape.has_table:
            tables.append(shape.table)
            table_count += 1  # Increment the counter for each table found
            print(f"Table found: {shape} | Table count: {table_count}")

    # Print the number of tables found
    print(f"Number of tables found on the slide: {table_count}")

    if table_count == 0:
        raise ValueError("No table found on slide")

    # Process the first table with data from df_table1
    table1 = tables[0]
    print("Processing Table 1")
    
    header_and_data = list(df_table1.itertuples(index=False))
    # Get table dimensions
    num_rows = len(table1.rows)
    num_cols = len(table1.columns)
    print(f"Table dimensions: {num_rows} rows, {num_cols} columns")

    # Loop through the combined iterable (header + data rows)
    for row_idx, row_values in enumerate(header_and_data, start=0):
        if row_idx >= num_rows:  # Prevent exceeding the table's row count
            break
        for col_idx, value in enumerate(row_values,start=1):
            # if col_idx == 0:  # Skip the first column in the slide (leave it as is)
            #     continue
            if col_idx >= num_cols:  # Prevent exceeding the table's column count
                break
            # Start filling from the second column in the slide (corresponds to the first column in df_table1)
            body_cell = table1.cell(row_idx, col_idx)  # Access the correct cell
            body_paragraph = body_cell.text_frame.paragraphs[0]
            body_paragraph.text = str(value) if pd.notna(value) else ""  # Handle NaN to blank

            # Apply font styling for body cells
            for run in body_paragraph.runs:
                run.font.name = desired_font_name
                run.font.size = desired_font_size


    

    # Save the updated PowerPoint
    prs.save(output_location)
    print(f"Updated PowerPoint saved to {output_location}")



#fill_non_think_cell_data_slide21("C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation\\Insights_Deck_Automation\\PPT_Templates\\Slide21.pptx","C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation\\Insights_Deck_Automation\\Output_PPTs\\Slide21\\slide21.pptx")
