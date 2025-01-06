import pandas as pd 
import numpy as np 
import json
import subprocess
import csv
from collections import defaultdict
from pptx import Presentation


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

def Slide23_json_generation(template_path):
    df_chart1,df_chart2,df_table1,df_table2,df_totmktgrowthdrivers,df_prusagrowthdrivers,df_totmktgrowthratesofdrivers,df_prusagrowthratesofdrivers = retrieve_relevant_data()
    

    # template_path = "PPT_Templates\one_slide_testing.pptx"
    chart1_json = convert_thinkcell_chart(df_chart1,df_chart2,template_path)
    
    # storing the ppttc file for later use
    
    with open(r"C:\Users\danish.shaik.lv\Documents\PRUSA FY24 H2\Insights Deck Automation\Insights_Deck_Automation\PPTC_files\Slide23\slide23.ppttc", 'w') as file:
        file.write(chart1_json)
    

    return 0

# Slide23_json_generation("C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation\\Insights_Deck_Automation\\PPT_Templates\\Slide23.pptx")