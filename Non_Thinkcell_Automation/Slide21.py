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

from pptx.util import Pt
from pptx.dml.color import RGBColor

# Define RGB color values
RED_COLOR = RGBColor(248, 178, 180)  # #F8B2B4
YELLOW_COLOR = RGBColor(251, 240, 183)  # #FBF0B7
GREEN_COLOR = RGBColor(200, 230, 178)  # #C8E6B2




def retrieve_relevant_data(): 

    input_path = r"C:\Users\danish.shaik.lv\Documents\PRUSA FY24 H2\Insights Deck Automation\Insights_Deck_Automation\Excel_Templates\Slide21\Slide21.xlsx"

    # Load all sheets into a dictionary of DataFrames
    dataframes = pd.read_excel(input_path, sheet_name=None, engine='openpyxl')

    # Access individual sheets by their sheet names
    
    df_table1 = dataframes["Table 1"]
    df_additional = dataframes["All Categories"]

    return df_table1,df_additional



# function to go through the deck & fill in the data from the tables 
def fill_non_think_cell_data_slide21(template_path,output_location):
    df_table1,df_additional = retrieve_relevant_data()

    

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
    
    # Combine the headers and data rows into a single iterable
    header_and_data = [df_table1.columns] + list(df_table1.itertuples(index=False))

    # Loop through the combined iterable
    for row_idx, row_values in enumerate(header_and_data, start=0):
        for col_idx, value in enumerate(row_values):
            body_cell = table1.cell(row_idx, col_idx)  # Start filling from the first row in the table
            body_paragraph = body_cell.text_frame.paragraphs[0]
            body_paragraph.text = str(value)  # Set text for body cell

            # Apply font styling for body cells
            for run in body_paragraph.runs:
                run.font.name = desired_font_name
                run.font.size = desired_font_size

            # Skip coloring for the first row (header) and first column
            if row_idx > 0 and col_idx > 0:  # Skip header row and first column
                try:
                    # Convert value to a number (skip non-numeric cells)
                    numeric_value = float(value)

                    # Apply conditional formatting
                    if numeric_value < 90:
                        fill_color = RED_COLOR
                    elif 90 <= numeric_value <= 99:
                        fill_color = YELLOW_COLOR
                    elif numeric_value > 100:
                        fill_color = GREEN_COLOR
                    else:
                        fill_color = None  # Default: No coloring if conditions don't match

                    # Apply the background color to the cell
                    if fill_color:
                        body_cell.fill.solid()
                        body_cell.fill.fore_color.rgb = fill_color

                except ValueError:
                    # Skip non-numeric cells (e.g., text or headers)
                    pass


    

    # Save the updated PowerPoint
    prs.save(output_location)
    print(f"Updated PowerPoint saved to {output_location}")


#fill_non_think_cell_data_slide21("C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation\\Insights_Deck_Automation\\PPT_Templates\\Slide21.pptx","C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation\\Insights_Deck_Automation\\Output_PPTs\\Slide21\\slide21.pptx")
