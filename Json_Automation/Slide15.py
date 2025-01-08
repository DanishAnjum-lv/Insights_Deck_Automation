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

    input_path = r"Insights_Deck_Automation\Excel_Templates\Slide15\Slide15.xlsx"
    

    # Load all sheets into a dictionary of DataFrames
    dataframes = pd.read_excel(input_path, sheet_name=None, engine='openpyxl')

    # Access individual sheets by their sheet names
    df_chart1 = dataframes["Chart 1"]
    df_table1 = dataframes["Table 1"]
    df_extra = dataframes["Growth brands"]

    return df_chart1,df_table1,df_extra



# def convert_thinkcell_chart(data1,data2,template_path):

#     # Extract years and ensure they are sorted.
#     years = sorted(data1["FISCAL YEAR"])
    
#     # Define the categories.
#     categories = ["On Premise", "Off Premise"]
    
#     # Map categories to the columns in the dataset.
#     category_mapping1 = {
#         "On Premise": "Sellout on 12-04",
#         "Off Premise": "Sellout off 12-04"
#     }
#     category_mapping2 = {
#         "On Premise": "On Prem Value AP2",
#         "Off Premise": "Off Prem Value AP2"
#     }
    
#     # Prepare the table structure.
#     chart_data = {
#         "template": template_path,
#         "data": [
#             {
#                 "name": "Chart1",
#                 "table": [
#                     # Header row: Type + years in 'CY' format.
#                     [{"string": "Category"}] + [{"string": f"FY{str(year)[-2:]}"} for year in years],
                    
#                     # Empty row for spacing.
#                     [{"string": ""}] * (len(years) + 1),
                    
#                     # Rows for each category.
#                     *[
#                         [{"string": category}] + [{"number": data1[data1["FISCAL YEAR"] == year][column].values[0]} 
#                                                     for year in years]
#                         for category, column in category_mapping1.items()
#                     ]
#                 ]
#             },
#             {
#                 "name": "Chart2",
#                 "table": [
#                     # Header row: Type + years in 'CY' format.
#                     [{"string": "Category"}] + [{"string": f"FY{str(year)[-2:]}"} for year in years],
                    
#                     # Empty row for spacing.
#                     [{"string": ""}] * (len(years) + 1),
                    
#                     # Rows for each category.
#                     *[
#                         [{"string": category}] + [{"number": data2[data2["FISCAL YEAR"] == year][column].values[0]} 
#                                                     for year in years]
#                         for category, column in category_mapping2.items()
#                     ]
#                 ]
#             }
#         ]
#     }
    
    
    
#     # Return the JSON representation.
#     return json.dumps([chart_data], indent=4)

def convert_growth_data_from_excel(input_path, template_path):
    """
    Converts growth data read from an Excel file into a ThinkCell-compatible JSON format.
    """
    # Read data from the Excel file
    df = pd.read_excel(input_path, engine="openpyxl")
    
    # Extract categories and companies
    categories = df.iloc[:, 0] 
    companies = df.columns[1:]
    
    # Prepare chart data
    chart_data = {
        "template": template_path,
        "data": [
            {
                "name": "Growth Chart",
                "table": [
                    # Header row: Company names
                    [{"string": "Category"}] + [{"string": company} for company in companies],

                     # Empty row for spacing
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

def Slide15_json_generation(template_path):
    # Specify the input Excel file and the template path
    input_excel_path = r"Insights_Deck_Automation\Excel_Templates\Slide15\Slide15.xlsx"
    # template_path = "C:\\Users\\divyashish.s.lv\\Downloads\\Insights automattion\\Insights_Deck_Automation\\PPT_Templates\\3_testing.pptx"

    # Convert data to ThinkCell-compatible JSON
    growth_json = convert_growth_data_from_excel(input_excel_path, template_path)

    # Write JSON to a file
    with open("Insights_Deck_Automation\\PPTC_files\\Slide15\\slide15.ppttc", "w") as file:
        file.write(growth_json)

    return 0
        

print("JSON generated successfully!")

# def Slide1_json_generation(template_path):
#     df_chart1,df_chart2,df_table1,df_table2,df_extra = retrieve_relevant_data()
#     df_chart1[['Sellout on 12-04','Sellout off 12-04']] = df_chart1[['Sellout on 12-04','Sellout off 12-04']].astype('float')
#     df_chart2[['On Prem Value AP2','Off Prem Value AP2']] = df_chart2[['On Prem Value AP2','Off Prem Value AP2']].astype('float')
# # Total US	DIAGEO	SAZERAC	BACARDI	BEAM SUNTORY	PERNOD RICARD	BROWN-FORMAN	MOET & HENNESSY	PROXIMO	FIFTH GENERATION	E&J GALLO	REMY COINTREAU	CONSTELLATION

#     # template_path = "PPT_Templates\one_slide_testing.pptx"
#     chart1_json = convert_thinkcell_chart(df_chart1,df_chart2,template_path)
    
#     # storing the ppttc file for later use
    
#     with open("Insights_Deck_Automation\\PPTC_files\\slide1\\slide1.ppttc", 'w') as file:
#         file.write(chart1_json)
    

#     return 0

# Slide1_json_generation("C:\\Users\\aisvath.r.lv\\Desktop\\Deck Automation\\Insights Deck Automation\\PPT_Templates\\one_slide_testing.pptx")