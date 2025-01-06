# This code base is for automating the data filling in the template & returning the output location.
# This includes from scratch preparing the data, calling the functions, converting to json & storing it. 
# After that writing the code to automate filling in template as well

import pandas as pd
import json
import subprocess
import csv
from collections import defaultdict
from pptx import Presentation
import sys
import warnings
warnings.filterwarnings("ignore")
sys.path.append("C:/Users/danish.shaik.lv/Documents/PRUSA FY24 H2/Insights Deck Automation/Insights_Deck_Automation")

from Excel_Automation.Slide7 import *
from Json_Automation.Slide7 import *
# from Non_Thinkcell_Automation.Slide5 import *



def run_thinkcell_cli(ppttc_file, output_pptx,ppttc_local_location):
    command = [
        "C:\\Users\\danish.shaik.lv\\think-cell\\ppttc.exe", "C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation\\Insights_Deck_Automation\\PPTC_files\\Slide7\\slide7.ppttc", '-o', "C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation\\Insights_Deck_Automation\\Output_PPTs\\Slide7\\slide7.pptx"]
    print("Here is the Command:", command) 
    # Execute the command using subprocess.
    try:
        result = subprocess.run(
            command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        print("think-cell Slide 7 processing successful.")
    except subprocess.CalledProcessError as e:
        print("Error:", e)
        print("Standard Output:", e.stdout)
        print("Standard Error:", e.stderr)


def automate_slide_7(df,year,quarters,template_path,ppttc_local_location):
    
    # 1. Logically the first step would be to prepare the data for Slide 1 - this line prepares the excel sheets needed for the the data filling work
    Slide7(df,year,quarters)

    # 2. We would then need to create a json object for each thinkcell chart's data - this writes the json data into it.
    Slide7_json_generation(template_path)

    # 3. the 3rd logical step would be to call the Thinkcell Command line with the new ppttc file 
    run_thinkcell_cli("C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation\\Insights_Deck_Automation\\PPTC_files\\Slide7\\slide7.ppttc","C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation\\Insights_Deck_Automation\\Output_PPTs\\Slide7\\slide7.pptx",ppttc_local_location)
    
    # 4. Run the non thinkcell charts data filling 
    # fill_non_think_cell_data_slide5("C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation\\Insights_Deck_Automation\\Output_PPTs\\Slide5\\slide5.pptx","C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation\\Insights_Deck_Automation\\Output_PPTs\\Slide5\\slide5.pptx")
    return 0


ppttc_local_location = "C:\\Users\\danish.shaik.lv\\think-cell\\ppttc.exe"


template_path = "C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation\\Insights_Deck_Automation\\PPT_Templates\\Slide7.pptx"

year = 2024
quarters = [1, 2, 3, 4]

df=pd.read_csv(r"C:\Users\danish.shaik.lv\Documents\PRUSA FY24 H2\Insights Deck Automation\FY18-FY24 H2 Sellout.csv")

automate_slide_7(df,year,quarters,template_path,ppttc_local_location)