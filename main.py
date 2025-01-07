### Main Function for entire Insights Deck Automation

#-------------------------------------------------------------------------------------------------#
# Importing necessary packages 
import json
import subprocess
import csv
from collections import defaultdict
from pptx import Presentation
import pandas as pd

#-------------------------------------------------------------------------------------------------#
# Calling the packages & functions from other folders 

#-------------------------------------------------------------------------------------------------#

#

# main.py

import sys
import pandas as pd

# Adding the path to include the necessary modules
# sys.path.append("C:/Users/danish.shaik.lv/Documents/PRUSA FY24 H2/Insights Deck Automation/Insights_Deck_Automation")
base_path = "C:\\Users\\danish.shaik.lv\\Documents\\PRUSA FY24 H2\\Insights Deck Automation\\"

# Adding the path to include the necessary modules
sys.path.append(base_path + "Insights_Deck_Automation")

from Automation.slide2 import *
from Automation.slide5 import *
from Automation.slide6 import *



ppttc_local_location = "C:\\Users\\danish.shaik.lv\\think-cell\\ppttc.exe"
df = pd.read_csv(r"C:\Users\danish.shaik.lv\Documents\PRUSA FY24 H2\Insights Deck Automation\FY18-FY24 H2 Sellout.csv")

def slide2():
    # Define only the dynamic variables here
    year = 2023
    quarters = [1, 2, 3, 4]
    categories = ['ULTRA', 'SUPER', 'PREMIUM', 'MID', 'VALUE', 'SP+']

    # Call the automate_slide_2 function from slide2.py
    automate_slide_2(df, year, quarters, categories, ppttc_local_location,base_path)

def slide5():
    # Define only the dynamic variables here
    year = 2023
    quarters = [1, 2, 3, 4]
    # Define the categories list
    categories = ['Total Spirits','WHISKEY IRISH', 'VODKA', 'CORDIALS', 'RUM', 'SINGLE MALT SCOTCH', 
              'GIN', 'NA WHISKEY', 'TEQUILA', 'BLENDED SCOTCH', 'COGNAC', 'RTD']

    
    automate_slide_5(df,year,quarters,categories,ppttc_local_location,base_path)

def slide6():
    year = 2024
    quarters = [1, 2, 3, 4]

    automate_slide_6(df,year,quarters,ppttc_local_location,base_path)


if __name__ == "__main__":
    slide2()
    slide5()
    slide6()
