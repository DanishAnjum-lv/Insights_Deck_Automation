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
desired_font_name = 'Arial'  # Set your preferred font name
desired_font_size = Pt(14) 


def retrieve_relevant_data(): 

    input_path = r"Excel_Templates\Slide2\Slide2.xlsx"

    # Load all sheets into a dictionary of DataFrames
    dataframes = pd.read_excel(input_path, sheet_name=None, engine='openpyxl')

    # Access individual sheets by their sheet names
    df_chart1 = dataframes["Chart 1"]
    df_table1 = dataframes["SP+"]
    df_table2 = dataframes["Point Chg"]
    df_table3 = dataframes["Growth Drivers"]
    df_table4 = dataframes["Growth Decliners"]

    headers_df = dataframes["Headers"]
    header_text = headers_df.loc[0, "HEADER_TEXT"]
    subheader_text = headers_df.loc[0, "SUBHEADER_TEXT"]


    return df_chart1,df_table1,df_table2,df_table3,df_table4,header_text,subheader_text

# function to go through the deck & fill in the data from the tables 
def fill_non_think_cell_data_slide2(template_path,output_location):
    df_chart1,df_table1,df_table2,df_table3,df_table4,header_text,subheader_text = retrieve_relevant_data()

    # Opening a Ppt object & going to the slide number (indexed to 0)
    prs = Presentation(template_path)

    # Get the specified slide
    slide = prs.slides[0]

    # Initialize a list to store rectangles and a counter
    rectangles = []
    rectangle_count = 0

    # Loop through all shapes in the slide
    for shape in slide.shapes:
        
        if shape.has_text_frame:
            if "header_placeholder" in shape.text.lower():
                shape.text = header_text
            elif "subheader_placeholder" in shape.text.lower():
                shape.text = subheader_text
        # Check if the shape is a rectangle
        if shape.shape_type == 1:  # 1 corresponds to rectangles in python-pptx
            rectangles.append(shape)  # Add the rectangle to the list
            rectangle_count += 1  # Increment the counter
            #print(f"Rectangle found: {shape} | Rectangle count: {rectangle_count}")

    # Print the number of rectangles found
    print(f"Number of rectangles found on the slide: {rectangle_count}")

    # Raise an error if no rectangles are found
    if rectangle_count == 0:
        raise ValueError("No rectangles found on the slide.")
    
    # Check if there are at least two tables
    if rectangle_count < 4:
        raise ValueError("Not enough rectangles found. Two rectangles are required.")

    
    # Extract the values from df_table1 (excluding the first column 'Category')
    values = df_table1.iloc[0, 1:].values.tolist()

    # Print the values to verify the order
    print("Values from df_table1:", values)

    # Check the number of rectangles
    if len(values) != len(rectangles):
        raise ValueError(f"Number of values ({len(values)}) does not match the number of rectangles ({len(rectangles)}).")

    # Debugging: Print rectangle order
    for idx, rect in enumerate(rectangles):
        print(f"Rectangle {idx}: {rect}")

    # Populate the rectangles with the values (ensuring the order is correct)
    for idx, rect in enumerate(rectangles):
        # Access the text frame of the rectangle
        text_frame = rect.text_frame
        if text_frame:
            # Set the text content of the rectangle to the corresponding value
            text_frame.text = f"{values[idx]:.2f}"  # Format to 2 decimal places

            # Apply font styling
            for paragraph in text_frame.paragraphs:
                for run in paragraph.runs:
                    run.font.name = desired_font_name
                    run.font.size = desired_font_size

    print("Rectangles have been populated with values from the dataframe.")

    # Save the updated PowerPoint
    prs.save(output_location)
    print(f"Updated PowerPoint saved to {output_location}")


# fill_non_think_cell_data_slide2("C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation\\Insights_Deck_Automation\\Output_PPTs\\Slide2\\slide2.pptx","C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation\\Insights_Deck_Automation\\Output_PPTs\\Slide2\\slide2.pptx")
