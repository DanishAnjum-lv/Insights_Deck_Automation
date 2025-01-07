# This code base is for going into each slide and automating the non thinkcell entries for our references.  
# This will only take up data entries in tables & non-thinkcell charts if they are not present. 


import pandas as pd
import json
import subprocess
import csv
from collections import defaultdict
from pptx import Presentation
import sys
# sys.path.append("c:/Users/aisvath.r.lv/Desktop/Deck Automation/Insights Deck Automation/")

from pptx.util import Pt  # For setting font size in points

# Define the desired font style and size
desired_font_name = 'Calibri'  # Set your preferred font name
desired_font_size = Pt(11) 




# Function to retrieve the excel sheets for Slide 1
def retrieve_relevant_data(): 
    # Specify the input path to the Excel teplates folder
    input_path = r"Insights_Deck_Automation\Excel_Templates\Slide1\Slide1.xlsx"

    # Load all sheets into a dictionary of DataFrames
    dataframes = pd.read_excel(input_path, sheet_name=None, engine='openpyxl')

    # Access individual sheets by their sheet names
    df_chart1 = dataframes["chart1"]
    df_chart2 = dataframes["chart2"]
    df_table1 = dataframes["table1"]
    df_table2 = dataframes["table2"]
    df_extra = dataframes["additional"]

    return df_chart1,df_chart2,df_table1,df_table2,df_extra



# function to go through the deck & fill in the data from the tables 
def fill_non_think_cell_data_slide1(template_path,output_location):
    df_chart1, df_chart2, df_table1, df_table2, df_extra = retrieve_relevant_data()

    # Getting the columns exactly in the format we want for the table
    df_table1 = df_table1[['Total Volume growth','On prem 9L growth', 'Off prem 9L growth', 'On Vol share', 'Off Vol share']]
    df_table2 = df_table2[['Total Value growth','On prem Value growth', 'Off prem Value growth', 'On Val share', 'Off Val share']]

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
    if table_count < 2:
        raise ValueError("Not enough tables found. Two tables are required.")

    # Process the first table with data from df_table1
    table1 = tables[0]
    print("Processing Table 1")
    
    for row_idx, (column_name, column_values) in enumerate(df_table1.items(), start=0):
        if row_idx == 0:  # Assuming the first row is for headers
            for col_idx, value in enumerate(column_values):
                header_cell = table1.cell(row_idx, col_idx+1)  # Get header cell
                header_paragraph = header_cell.text_frame.paragraphs[0]
                header_paragraph.text = str(value)  # Set header text

                # Apply font styling for header if desired
                for run in header_paragraph.runs:
                    run.font.name = desired_font_name
                    run.font.size = desired_font_size
                    run.font.bold = True
        else:
            for col_idx, value in enumerate(column_values):
                body_cell = table1.cell(row_idx, col_idx+1)  # Adjust for the header row
                body_paragraph = body_cell.text_frame.paragraphs[0]
                body_paragraph.text = str(value)  # Set text for body cell

                # Apply font styling for body cells
                for run in body_paragraph.runs:
                    run.font.name = desired_font_name
                    run.font.size = desired_font_size

    # Process the second table with data from df_table2
    table2 = tables[1]
    print("Processing Table 2")
    
    for row_idx, (column_name, column_values) in enumerate(df_table2.items(), start=0):
        if row_idx == 0:  # Assuming the first row is for headers
            for col_idx, value in enumerate(column_values):
                header_cell = table2.cell(row_idx, col_idx+1)  # Get header cell
                header_paragraph = header_cell.text_frame.paragraphs[0]
                header_paragraph.text = str(value)  # Set header text

                # Apply font styling for header if desired
                for run in header_paragraph.runs:
                    run.font.name = desired_font_name
                    run.font.size = desired_font_size
                    run.font.bold = True
        else:
            for col_idx, value in enumerate(column_values):
                body_cell = table2.cell(row_idx, col_idx+1)  # Adjust for the header row
                body_paragraph = body_cell.text_frame.paragraphs[0]
                body_paragraph.text = str(value)  # Set text for body cell

                # Apply font styling for body cells
                for run in body_paragraph.runs:
                    run.font.name = desired_font_name
                    run.font.size = desired_font_size

    # Save the updated PowerPoint
    prs.save(output_location)
    print(f"Updated PowerPoint saved to {output_location}")


# fill_non_think_cell_data_slide1()
