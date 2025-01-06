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

    input_path = r"C:\Users\danish.shaik.lv\Documents\PRUSA FY24 H2\Insights Deck Automation\Insights_Deck_Automation\Excel_Templates\Slide23\Slide23.xlsx"

    # Load all sheets into a dictionary of DataFrames
    dataframes = pd.read_excel(input_path, sheet_name=None, engine='openpyxl')

    # Access individual sheets by their sheet names
    df_chart1 = dataframes["TequilaValueGrowth"]
    df_chart2 = dataframes["PRUSATequilaValueGrowth"]
    df_table1 = dataframes["MarketShare"]
    df_table2 = dataframes["PRUSAMarketShare"]
    df_totmktgrowthdrivers = dataframes["TotalMktGrowthDrivers"]
    df_prusagrowthdrivers = dataframes["PRUSAGrowthDrivers"]
    df_totmktgrowthratesofdrivers = dataframes["TotalMktGrowthRatesOfDrivers"]
    df_prusagrowthratesofdrivers = dataframes["PRUSAGrowthRatesOfDrivers"]
    
    
    return df_chart1,df_chart2,df_table1,df_table2,df_totmktgrowthdrivers,df_prusagrowthdrivers,df_totmktgrowthratesofdrivers,df_prusagrowthratesofdrivers



 

    


# function to go through the deck & fill in the data from the tables 
def fill_non_think_cell_data_slide23(template_path,output_location):
    df_chart1,df_chart2,df_table1,df_table2,df_totmktgrowthdrivers,df_prusagrowthdrivers,df_totmktgrowthratesofdrivers,df_prusagrowthratesofdrivers = retrieve_relevant_data()

    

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

    # # Process the first table with data from df_table1
    # table1 = tables[0]
    # print("Processing Table 1")
    
    # # Combine the headers and data rows into a single iterable
    # header_and_data = [df_table1.columns] + list(df_table1.itertuples(index=False))

    # # Loop through the combined iterable
    # for row_idx, row_values in enumerate(header_and_data, start=0):
    #     for col_idx, value in enumerate(row_values):
    #         body_cell = table1.cell(row_idx, col_idx)  # Start filling from the first row in the table
    #         body_paragraph = body_cell.text_frame.paragraphs[0]
    #         body_paragraph.text = str(value)  # Set text for body cell

    #         # Apply font styling for body cells
    #         for run in body_paragraph.runs:
    #             run.font.name = desired_font_name
    #             run.font.size = desired_font_size

    # table2 = tables[1]
    # print("Processing Table 2")

    # # Combine the headers and data rows into a single iterable
    # header_and_data2 = [df_table2.columns] + list(df_table2.itertuples(index=False))

    # # Loop through the combined iterable
    # for row_idx, row_values in enumerate(header_and_data2, start=0):
    #     for col_idx, value in enumerate(row_values):
    #         body_cell = table2.cell(row_idx, col_idx)  # Start filling from the first row in the table
    #         body_paragraph = body_cell.text_frame.paragraphs[0]
    #         body_paragraph.text = str(value)  # Set text for body cell

    #         # Apply font styling for body cells
    #         for run in body_paragraph.runs:
    #             run.font.name = desired_font_name
    #             run.font.size = desired_font_size
    

    # # Save the updated PowerPoint
    # prs.save(output_location)
    # print(f"Updated PowerPoint saved to {output_location}")


    # Function to merge rows from the DataFrame for PowerPoint table
    def merge_rows(df):
        merged_data = []
        for i in range(0, len(df), 2):  # Loop through rows in steps of 2
            if i + 1 < len(df):  # If there's a next row to merge
                merged_row = df.iloc[i].fillna("").astype(str) + "\n" + df.iloc[i + 1].fillna("").astype(str)
            else:  # If it's the last row and no pair exists
                merged_row = df.iloc[i].fillna("").astype(str)
            merged_data.append(merged_row)
        return merged_data

    # Process the first table with data from df_table1
    table1 = tables[0]
    print("Processing Table 1")

    # Combine the headers and merged rows into a single iterable
    header_and_merged_data1 = [df_table1.columns] + merge_rows(df_table1)

    # Loop through the combined iterable for Table 1
    for row_idx, row_values in enumerate(header_and_merged_data1, start=0):
        for col_idx, value in enumerate(row_values):
            body_cell = table1.cell(row_idx, col_idx)  # Start filling from the first row in the table
            body_paragraph = body_cell.text_frame.paragraphs[0]
            body_paragraph.text = str(value).replace("nan", "").strip()  # Replace NaN with a blank string

            # Apply font styling for body cells
            for run in body_paragraph.runs:
                run.font.name = desired_font_name
                run.font.size = desired_font_size

    # Process the second table with data from df_table2
    table2 = tables[1]
    print("Processing Table 2")

    # Combine the headers and merged rows into a single iterable
    header_and_merged_data2 = [df_table2.columns] + merge_rows(df_table2)

    # Loop through the combined iterable for Table 2
    for row_idx, row_values in enumerate(header_and_merged_data2, start=0):
        for col_idx, value in enumerate(row_values):
            body_cell = table2.cell(row_idx, col_idx)  # Use table2 for the second table
            body_paragraph = body_cell.text_frame.paragraphs[0]
            body_paragraph.text = str(value).replace("nan", "").strip()  # Replace NaN with a blank string

            # Apply font styling for body cells
            for run in body_paragraph.runs:
                run.font.name = desired_font_name
                run.font.size = desired_font_size

    # Save the updated PowerPoint
    prs.save(output_location)
    print(f"Updated PowerPoint saved to {output_location}")



#fill_non_think_cell_data_slide21("C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation\\Insights_Deck_Automation\\PPT_Templates\\Slide21.pptx","C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation\\Insights_Deck_Automation\\Output_PPTs\\Slide21\\slide21.pptx")
