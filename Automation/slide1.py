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
# sys.path.append("c:/Users/aisvath.r.lv/Desktop/Deck Automation/Insights Deck Automation/")

from Excel_Automation.Slide1 import *
from Json_Automation.Slide1 import *
from Non_Thinkcell_Automation.Slide1 import *



def run_thinkcell_cli(base_path,ppttc_file, output_pptx,ppttc_local_location):
    command = [
        ppttc_local_location, base_path+"Insights_Deck_Automation\\PPTC_files\\Slide1\\slide1.ppttc", '-o', base_path+"Insights_Deck_Automation\\Output_PPTs\\Slide1\\slide1.pptx"]
    print("Here is the Command:", command)
    # Execute the command using subprocess.
    try:
        result = subprocess.run(
            command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        print("think-cell Slide 1 processing successful.")
    except subprocess.CalledProcessError as e:
        print("Error:", e)
        print("Standard Output:", e.stdout)
        print("Standard Error:", e.stderr)


def automate_slide_1(data,latest_year,number_of_years,ppttc_local_location,base_path):
    
    # 1. Logically the first step would be to prepare the data for Slide 1 - this line prepares the excel sheets needed for the the data filling work
    Slide1(data,latest_year,number_of_years)

    template_path = base_path+"Insights_Deck_Automation\\PPT_Templates\\one_slide_testing.pptx"

    # 2. We would then need to create a json object for each thinkcell chart's data - this writes the json data into it.
    Slide1_json_generation(template_path)

    # 3. the 3rd logical step would be to call the Thinkcell Command line with the new ppttc file 
    run_thinkcell_cli(base_path,base_path+"Insights_Deck_Automation\\PPTC_files\\Slide1\\slide1.ppttc",base_path+"Insights_Deck_Automation\\Output_PPTs\\Slide1\\slide1.pptx",ppttc_local_location)
    
    # 4. Run the non thinkcell charts data filling 
    fill_non_think_cell_data_slide1(base_path+"Insights_Deck_Automation\\Output_PPTs\\Slide1\\slide1.pptx",base_path+"Insights_Deck_Automation\\Output_PPTs\\Slide1\\slide1.pptx")
    return 0


# ppttc_local_location = "C:\\Users\\aisvath.r.lv\\ppttc.exe"

# number_of_years = 5
# latest_year = 2024
# data = pd.read_csv(r"Sellout_files\\Aggregated_sellout.csv")
# template_path = "C:\\Users\\aisvath.r.lv\\Desktop\\Deck Automation\\Insights Deck Automation\\PPT_Templates\\one_slide_testing.pptx"

# automate_slide_1(data,latest_year,number_of_years,template_path,ppttc_local_location)
