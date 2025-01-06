import pandas as pd 
import numpy as np 
import json
import subprocess
import csv
from collections import defaultdict
from pptx import Presentation


def retrieve_relevant_data(): 

    input_path = r"C:\Users\danish.shaik.lv\Documents\PRUSA FY24 H2\Insights Deck Automation\Insights_Deck_Automation\Excel_Templates\Slide8\Slide8.xlsx"

    # Load all sheets into a dictionary of DataFrames
    dataframes = pd.read_excel(input_path, sheet_name=None, engine='openpyxl')

    # Access individual sheets by their sheet names
    df_chart1 = dataframes["Sheet1"]
    
    

    return df_chart1

def convert_thinkcell_chart(data1,template_path):

    
    chart_data = {
            "name": "Chart1",
            "table": [
                [{"string": ""}] + [{"string": col} for col in data1.columns[1:]],  # header row
                # [{"string": ""}] * len(data1.columns),  # empty row for spacing
                *[
                    [{"string": brand}] + [
                        {"number": value} if isinstance(value, (int, float)) else {"string": str(value)}  # handle numeric and string types
                        for value in row[1:]
                    ]
                    for brand, row in zip(data1['Brand'], data1.values)  # iterate over the rows
                ],
                [{"string": ""}] * len(data1.columns)  # empty row after data
            ]
        }
    # Return the JSON representation.
    return json.dumps([chart_data], indent=4)

def Slide8_json_generation(template_path):
    df_chart1 = retrieve_relevant_data()
    

    # template_path = "PPT_Templates\one_slide_testing.pptx"
    chart1_json = convert_thinkcell_chart(df_chart1,template_path)
    
    # storing the ppttc file for later use
    
    with open(r"C:\Users\danish.shaik.lv\Documents\PRUSA FY24 H2\Insights Deck Automation\Insights_Deck_Automation\PPTC_files\Slide8\slide8.ppttc", 'w') as file:
        file.write(chart1_json)
    

    return 0

# Slide8_json_generation("C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation\\Insights_Deck_Automation\\PPT_Templates\\Slide8.pptx")