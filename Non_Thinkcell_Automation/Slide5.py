# This code base is for going into each slide and automating the non thinkcell entries for our references.  
# This will only take up data entries in tables & non-thinkcell charts if they are not present. 


import pandas as pd
import json
import subprocess
import csv
from collections import defaultdict
from pptx import Presentation
import sys
# sys.path.append("C:/Users/danish.shaik.lv/Documents/PRUSA FY24 H2/Insights Deck Automation/Insights_Deck_Automation")

from pptx.util import Pt  # For setting font size in points

# Define the desired font style and size
desired_font_name = 'Calibri'  # Set your preferred font name
desired_font_size = Pt(11) 




def retrieve_relevant_data(): 

    input_path = r"Excel_Templates\Slide5\Slide5.xlsx"

    # Load all sheets into a dictionary of DataFrames
    dataframes = pd.read_excel(input_path, sheet_name=None, engine='openpyxl')

    # Access individual sheets by their sheet names
    df_chart1 = dataframes["Chart 1"]
    df_table1 = dataframes["Table 1"]
    df_additional = dataframes["Jameson Callout"]

    headers_df = dataframes["Headers"]
    header_text = headers_df.loc[0, "HEADER_TEXT"]
    subheader_text = headers_df.loc[0, "SUBHEADER_TEXT"]
    

    return df_chart1,df_table1,df_additional,header_text,subheader_text



# function to go through the deck & fill in the data from the tables 
def fill_non_think_cell_data_slide5(template_path,output_location):
    df_chart1,df_table1,df_additional,header_text,subheader_text = retrieve_relevant_data()

    

    # Opening a Ppt object & going to the slide number (indexed to 0)
    prs = Presentation(template_path)

    # Get the specified slide
    slide = prs.slides[0]

    # Find the tables in the slide
    tables = []
    table_count = 0
    for shape in slide.shapes:
        if shape.has_text_frame:
            if "header_placeholder" in shape.text.lower():
                shape.text = header_text
            elif "subheader_placeholder" in shape.text.lower():
                shape.text = subheader_text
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

    # Process the first table with data from df_table1
    table1 = tables[0]
    print("Processing Table 1")
    
    # Loop through the dataframe starting from the first data row
    for row_idx, row_values in enumerate(df_table1.itertuples(index=False), start=0):  # Skip column headers automatically
        for col_idx, value in enumerate(row_values):
            body_cell = table1.cell(row_idx, col_idx)  # No header row, so start filling from the first row in the table
            body_paragraph = body_cell.text_frame.paragraphs[0]
            body_paragraph.text = str(value)  # Set text for body cell

            # Apply font styling for body cells
            for run in body_paragraph.runs:
                run.font.name = desired_font_name
                run.font.size = desired_font_size


    

    # Save the updated PowerPoint
    prs.save(output_location)
    print(f"Updated PowerPoint saved to {output_location}")


#fill_non_think_cell_data_slide5("C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation\\Insights_Deck_Automation\\Output_PPTs\\Slide5\\slide5.pptx","C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation\\Insights_Deck_Automation\\Output_PPTs\\Slide5\\slide5.pptx")
