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
# sys.path.append("C:/Users/danish.shaik.lv/Documents/PRUSA FY24 H2/Insights Deck Automation/Insights_Deck_Automation")

from Excel_Automation.Slide41 import *
from Json_Automation.Slide41 import *
from Non_Thinkcell_Automation.Slide41 import *



def run_thinkcell_cli(base_path,ppttc_file, output_pptx,ppttc_local_location):
    command = [
        ppttc_local_location, base_path+"Insights_Deck_Automation\\PPTC_files\\Slide41\\slide41.ppttc", '-o', base_path+"Insights_Deck_Automation\\Output_PPTs\\Slide41\\slide41.pptx"]
    print("Here is the Command:", command) 
    # Execute the command using subprocess.
    try:
        result = subprocess.run(
            command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        print("think-cell Slide 41 processing successful.")
    except subprocess.CalledProcessError as e:
        print("Error:", e)
        print("Standard Output:", e.stdout)
        print("Standard Error:", e.stderr)


def automate_slide_41(df,year,quarters,category,brand,ppttc_local_location,base_path):
    
    # 1. Logically the first step would be to prepare the data for Slide 1 - this line prepares the excel sheets needed for the the data filling work
    Slide41(df,year,quarters,category,brand)

    template_path = base_path+"Insights_Deck_Automation\\PPT_Templates\\Slide41.pptx"

    # 2. We would then need to create a json object for each thinkcell chart's data - this writes the json data into it.
    Slide41_json_generation(template_path)

    # 3. the 3rd logical step would be to call the Thinkcell Command line with the new ppttc file 
    run_thinkcell_cli(base_path,base_path+"Insights_Deck_Automation\\PPTC_files\\Slide41\\slide41.ppttc",base_path+"Insights_Deck_Automation\\Output_PPTs\\Slide41\\slide41.pptx",ppttc_local_location)
    
    # 4. Run the non thinkcell charts data filling 
    fill_non_think_cell_data_slide41(base_path+"Insights_Deck_Automation\\Output_PPTs\\Slide41\\slide41.pptx",base_path+"Insights_Deck_Automation\\Output_PPTs\\Slide41\\slide41.pptx")
    return 0









