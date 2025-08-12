import pandas as pd 
import numpy as np 
import json
import subprocess
import csv
from collections import defaultdict
from pptx import Presentation


def retrieve_relevant_data(): 

    input_path = r"Excel_Templates\Slide30\Slide30.xlsx"

    # Load all sheets into a dictionary of DataFrames
    dataframes = pd.read_excel(input_path, sheet_name=None, engine='openpyxl')

    # Access individual sheets by their sheet names
    df_chart1 = dataframes["Chart 1"]
    df_chart2 = dataframes["Chart 2"]
    

    return df_chart1,df_chart2

def convert_thinkcell_chart(data1,data2,template_path):

    # Prepare the table structure.
    chart_data = {
        "template": template_path,
        "data": [
            {
                "name": "Chart1",
                "table": [
                    # Header row: Include the 'Category' column and the rest of the columns from the dataframe.
                    [{"string": "Category"}] + [{"string": col} for col in data1.columns[1:]],

                    # Empty row for spacing after the header.
                    [{"string": ""}] * len(data1.columns),

                    # Rows for each category.
                    *[
                        [{"string": category}] + [
                            {"number": round(data1[data1["Category"] == category][col].values[0], 2)} 
                            for col in data1.columns[1:]
                        ] 
                        for category in data1["Category"].unique()
                    ],

                    # Empty row after data for spacing.
                    [{"string": ""}] * len(data1.columns)
                ]
            },
            {
                "name": "Chart2",
                "table": [
                    # Header row: Include the 'Category' column and the rest of the columns from the dataframe.
                    [{"string": "Category"}] + [{"string": col} for col in data2.columns[1:]],

                    # Empty row for spacing after the header.
                    [{"string": ""}] * len(data2.columns),

                    # Rows for each category.
                    # Rows for each category.
                    *[
                        [{"string": category}] + [
                            {"number": round(data2[data2["Category"] == category][col].values[0], 2)} 
                            for col in data2.columns[1:]
                        ] 
                        for category in data2["Category"].unique()
                    ],

                    # Empty row after data for spacing.
                    [{"string": ""}] * len(data2.columns)
                ]
            }
        ]
    }

    

    # Return the JSON representation.
    return json.dumps([chart_data], indent=4)

def Slide30_json_generation(template_path):
    df_chart1,df_chart2 = retrieve_relevant_data()
    

    # template_path = "PPT_Templates\one_slide_testing.pptx"
    chart1_json = convert_thinkcell_chart(df_chart1,df_chart2,template_path)
    
    # storing the ppttc file for later use
    
    with open("PPTC_files\\Slide30\\slide30.ppttc", 'w') as file:
        file.write(chart1_json)
    

    return 0

