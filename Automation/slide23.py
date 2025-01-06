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

from Excel_Automation.Slide23 import *
from Json_Automation.Slide23 import *
from Non_Thinkcell_Automation.Slide23 import *



def run_thinkcell_cli(ppttc_file, output_pptx,ppttc_local_location):
    command = [
        "C:\\Users\\danish.shaik.lv\\think-cell\\ppttc.exe", "C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation\\Insights_Deck_Automation\\PPTC_files\\Slide23\\slide23.ppttc", '-o', "C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation\\Insights_Deck_Automation\\Output_PPTs\\Slide23\\slide23.pptx"]
    print("Here is the Command:", command) 
    # Execute the command using subprocess.
    try:
        result = subprocess.run(
            command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        print("think-cell Slide 23 processing successful.")
    except subprocess.CalledProcessError as e:
        print("Error:", e)
        print("Standard Output:", e.stdout)
        print("Standard Error:", e.stderr)


def automate_slide_23(df,year,quarters,categories,template_path,ppttc_local_location):
    
    # 1. Logically the first step would be to prepare the data for Slide 1 - this line prepares the excel sheets needed for the the data filling work
    Slide23(df,year,quarters,categories)

    # 2. We would then need to create a json object for each thinkcell chart's data - this writes the json data into it.
    Slide23_json_generation(template_path)

    # 3. the 3rd logical step would be to call the Thinkcell Command line with the new ppttc file 
    run_thinkcell_cli("C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation\\Insights_Deck_Automation\\PPTC_files\\Slide23\\slide23.ppttc","C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation\\Insights_Deck_Automation\\Output_PPTs\\Slide23\\slide23.pptx",ppttc_local_location)
    
    # 4. Run the non thinkcell charts data filling 
    fill_non_think_cell_data_slide23("C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation\\Insights_Deck_Automation\\Output_PPTs\\Slide23\\slide23.pptx","C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation\\Insights_Deck_Automation\\Output_PPTs\\Slide23\\slide23.pptx")
    return 0


ppttc_local_location = "C:\\Users\\danish.shaik.lv\\think-cell\\ppttc.exe"


template_path = "C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation\\Insights_Deck_Automation\\PPT_Templates\\Slide23.pptx"

year=2024
quarters=[1,2,3,4]
categories = ['TEQUILA', 'ANEJO + OTHERS', 'BLANCO', 'MEZCAL', 'REPOSADO']
df=pd.read_csv(r"C:\Users\danish.shaik.lv\Documents\PRUSA FY24 H2\Insights Deck Automation\FY18-FY24 H2 Sellout.csv")
automate_slide_23(df,year,quarters,categories,template_path,ppttc_local_location)






