# This codebase is for converting the data that is retrieved into a json format that is needed for thinkcell 
# for non thinkcell entries and charts, it will directly turn it into the required fromats so that they can go in there 
# directly. 

import pandas as pd 
import numpy as np 
import json
import subprocess
import csv
from collections import defaultdict
from pptx import Presentation



def retrieve_relevant_data(): 

    input_path = r"Insights_Deck_Automation\Excel_Templates\Slide3\Slide3.xlsx"
    

    # Load all sheets into a dictionary of DataFrames
    dataframes = pd.read_excel(input_path, sheet_name=None, engine='openpyxl')

    # Access individual sheets by their sheet names
    df_chart1 = dataframes["Chart 1"]
    df_table1 = dataframes["Table 1"]
    df_extra = dataframes["Growth brands"]

    return df_chart1,df_table1,df_extra

def convert_growth_data_from_excel(input_path, template_path):
    """
    Converts growth data read from an Excel file into a ThinkCell-compatible JSON format.
    """
    # Read data from the Excel file
    df = pd.read_excel(input_path, engine="openpyxl")
    
    # Extract categories and companies
    categories = df['Growth Type']
    companies = df.columns[1:]
    
    # Prepare chart data
    chart_data = {
        "template": template_path,
        "data": [
            {
                "name": "Chart1",
                "table": [
                    # Header row: Company names
                    [{"string": "Growth Type"}] + [{"string": company} for company in companies],

                    # Empty row for spacing.
                    [{"string": ""}] * (len(companies) + 1),
                    
                    # Rows for each growth type
                    *[
                        [{"string": category}] + [{"number": value} for value in df.iloc[idx, 1:].values]
                        for idx, category in enumerate(categories)
                    ]
                ]
            }
        ]
    }
    
    # Return the JSON representation
    return json.dumps([chart_data], indent=4)

def Slide3_json_generation(template_path):
    # Specify the input Excel file and the template path
    input_excel_path = r"Insights_Deck_Automation\Excel_Templates\Slide3\Slide3.xlsx"
    # template_path = "C:\\Users\\divyashish.s.lv\\Downloads\\Insights automattion\\Insights_Deck_Automation\\PPT_Templates\\3_testing.pptx"

    # Convert data to ThinkCell-compatible JSON
    growth_json = convert_growth_data_from_excel(input_excel_path, template_path)

    # Write JSON to a file
    with open("Insights_Deck_Automation\\PPTC_files\\Slide3\\slide3.ppttc", "w") as file:
        file.write(growth_json)

    return 0
        