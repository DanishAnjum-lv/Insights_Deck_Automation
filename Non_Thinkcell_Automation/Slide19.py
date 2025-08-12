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
    input_path = r"Excel_Templates\Slide19\Slide19.xlsx"

    # Load all sheets into a dictionary of DataFrames
    dataframes = pd.read_excel(input_path, sheet_name=None, engine='openpyxl')

    # Access individual sheets by their sheet names
    df_chart1 = dataframes["Chart 1"]
    df_chart2 = dataframes["growth_decliners"]
    df_chart3 = dataframes["growth_drivers"]
    

    headers_df = dataframes["Headers"]
    header_text = headers_df.loc[0, "HEADER_TEXT"]
    subheader_text = headers_df.loc[0, "SUBHEADER_TEXT"]


    return df_chart1,df_chart2,df_chart3,header_text,subheader_text

def fill_non_think_cell_data_slide19(template_path,output_location):
    df_chart1,df_chart2,df_chart3,header_text,subheader_text = retrieve_relevant_data()

    # Opening a Ppt object & going to the slide number (indexed to 0)
    prs = Presentation(template_path)

    # Get the specified slide
    slide = prs.slides[0]

   

    # Loop through all shapes in the slide
    for shape in slide.shapes:
        
        if shape.has_text_frame:
            if "header_placeholder" in shape.text.lower():
                shape.text = header_text
            elif "subheader_placeholder" in shape.text.lower():
                shape.text = subheader_text
    
    # Save the updated PowerPoint
    prs.save(output_location)
    print(f"Updated PowerPoint saved to {output_location}")
        