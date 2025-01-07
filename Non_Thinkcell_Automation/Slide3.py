# This code base is for going into each slide and automating the non thinkcell entries for our references.  
# This will only take up data entries in tables & non-thinkcell charts if they are not present. 


import pandas as pd
import json
import subprocess
import csv
from collections import defaultdict
from pptx import Presentation
import sys
# sys.path.append("C:\\Users\\divyashish.s.lv\\Downloads\\Insights automattion\\Insights_Deck_Automation")

from pptx.util import Pt  # For setting font size in points

# Define the desired font style and size
desired_font_name = 'Calibri'  # Set your preferred font name
desired_font_size = Pt(11) 




# Function to retrieve the excel sheets for Slide 1
def retrieve_relevant_data(): 
    # Specify the input path to the Excel teplates folder
    input_path = r"Insights_Deck_Automation\Excel_Templates\Slide3\Slide3.xlsx"

    # Load all sheets into a dictionary of DataFrames
    dataframes = pd.read_excel(input_path, sheet_name=None, engine='openpyxl')

    # Access individual sheets by their sheet names
    df_chart1 = dataframes["Chart 1"]
    df_table1 = dataframes["Table 1"]
    df_extra = dataframes["Growth brands"]

    return df_chart1,df_table1,df_extra



# function to go through the deck & fill in the data from the tables 
def fill_non_think_cell_data_slide3(template_path,output_location):
    df_chart1, df_table1, df_extra = retrieve_relevant_data()

    # Getting the columns exactly in the format we want for the table
    df_table1 = df_table1[['$ Off',	'$ On'	,'$ Share'	,'Pt Chg']]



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

    # Check if there are at least two tables
    # if table_count < 2:
    #     raise ValueError("Not enough tables found. Two tables are required.")

    # Process the first table with data from df_table1
    table1 = tables[0]
    print("Processing Table 1")
    
    # Assuming df_table1 is the DataFrame and table1 is the PowerPoint table object
    # Assuming df_table1 is the DataFrame and table1 is the PowerPoint table object
    num_rows = len(df_table1) + 1  # Adding 1 for header row
    num_cols = len(df_table1.columns)

    # Make sure the PowerPoint table has enough rows and columns
    # table1 = slide.shapes.add_table(num_rows, num_cols, left, top, width, height).table

    # Populate table
    for row_idx, (column_name, column_values) in enumerate(df_table1.items()):
        if row_idx == 0:  # First row is for headers
            for col_idx, header_value in enumerate(column_values.index):
                try:
                    # Populate header cells
                    header_cell = table1.cell(row_idx, col_idx + 1)  # Adjust for header placement
                    header_paragraph = header_cell.text_frame.paragraphs[0]
                    header_paragraph.text = str(header_value)

                    # Apply font styling for header
                    for run in header_paragraph.runs:
                        run.font.name = desired_font_name
                        run.font.size = desired_font_size
                        run.font.bold = True
                except IndexError:
                    print(f"Header index out of range: row {row_idx}, column {col_idx + 1}.")
        else:
            for col_idx, value in enumerate(column_values):
                try:
                    # Populate body cells
                    body_cell = table1.cell(row_idx, col_idx + 1)  # Adjust for body placement
                    body_paragraph = body_cell.text_frame.paragraphs[0]
                    body_paragraph.text = str(value)

                    # Apply font styling for body cells
                    for run in body_paragraph.runs:
                        run.font.name = desired_font_name
                        run.font.size = desired_font_size
                except IndexError:
                    print(f"Body cell index out of range: row {row_idx + 1}, column {col_idx + 1}.")


    # Save the updated PowerPoint
    prs.save(output_location)
    print(f"Updated PowerPoint saved to {output_location}")


# fill_non_think_cell_data_slide1()