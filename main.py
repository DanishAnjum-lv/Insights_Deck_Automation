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

from Automation.slide1 import *
from Automation.slide2 import *
from Automation.slide3 import *
from Automation.slide5 import *
from Automation.slide6 import *
from Automation.slide7 import *
from Automation.slide8 import *
from Automation.slide12 import *
from Automation.slide16 import *
from Automation.slide19 import *
from Automation.slide20 import *
from Automation.slide21 import *
from Automation.slide22 import *
from Automation.slide23 import *
from Automation.slide24 import *

ppttc_local_location = "C:\\Users\\danish.shaik.lv\\think-cell\\ppttc.exe"
df = pd.read_csv(r"C:\Users\danish.shaik.lv\Documents\PRUSA FY24 H2\Insights Deck Automation\FY18-FY24 H2 Sellout.csv")

def slide1():
    number_of_years = 5
    latest_year = 2024
    automate_slide_1(df,latest_year,number_of_years,ppttc_local_location,base_path)

def slide2():
    # Define only the dynamic variables here
    year = 2023
    quarters = [1, 2, 3, 4]
    categories = ['ULTRA', 'SUPER', 'PREMIUM', 'MID', 'VALUE', 'SP+']

    # Call the automate_slide_2 function from slide2.py
    automate_slide_2(df, year, quarters, categories, ppttc_local_location,base_path)

def slide3():
    number_of_years = 5
    latest_year = 2024
    automate_slide_3(df,latest_year,ppttc_local_location,base_path)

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

def slide7():
    year = 2024
    quarters = [1, 2, 3, 4]
    automate_slide_7(df,year,quarters,ppttc_local_location,base_path)

def slide8():
    year = 2023
    quarters = [1, 2, 3, 4]
    automate_slide_8(df,year,quarters,ppttc_local_location,base_path)

def slide12():
    categories = ['TEQUILA', 'GIN', 'WHISKEY IRISH', 'CORDIALS', 'VODKA', 'SINGLE MALT SCOTCH',
                  'RUM', 'NA WHISKEY', 'COGNAC', 'BLENDED SCOTCH']
    precovid_year=2019
    current_year=2024
    quarters = [1, 2, 3, 4]
    automate_slide_12(df,precovid_year,current_year,quarters,categories,ppttc_local_location,base_path)

def slide16():
    year=2024
    quarters=[1,2,3,4]
    automate_slide_16(df,year,quarters,ppttc_local_location,base_path)

def slide19():
    precovid_year = 2019
    current_year = 2024
    quarters = [1, 2, 3, 4]
    automate_slide_19(df,precovid_year,current_year,quarters,ppttc_local_location,base_path)

def slide20():
    year = 2024
    quarters = [1, 2, 3, 4]
    brands = ["JAMESON", "ABSOLUT", "MALIBU", "KAHLUA", "GLENLIVET", "MARTELL", "JEFFERSON'S WSKY","CHIVAS REGAL", "PRUSA TEQUILA", "PRUSA RTDS"]
    automate_slide_20(df,year,quarters,brands,ppttc_local_location,base_path)

def slide21():
    categories = ['NA + IRISH', 'VODKA', 'RUM', 'CORDIALS', 'SINGLE MALT', 'COGNAC', 'US WHISKEY', 'TEQUILA']
    year = 2024
    quarters = [1, 2,3,4]
    automate_slide_21(df,year,quarters,categories,ppttc_local_location,base_path)

def slide22():
    categories = ['NA + IRISH', 'VODKA', 'RUM', 'CORDIALS', 'SINGLE MALT', 'COGNAC', 'US WHISKEY', 'TEQUILA']
    year = 2024
    quarters = [1, 2,3,4]
    automate_slide_22(df,year,quarters,categories,ppttc_local_location,base_path)

def slide23():
    year=2024
    quarters=[1,2,3,4]
    categories = ['TEQUILA', 'ANEJO + OTHERS', 'BLANCO', 'MEZCAL', 'REPOSADO']
    automate_slide_23(df,year,quarters,categories,ppttc_local_location,base_path)

def slide24():
    year=2024
    quarters=[1,2,3,4]
    automate_slide_24(df,year,quarters,ppttc_local_location,base_path)

if __name__ == "__main__":
    slide1()
    slide2()
    slide3()
    slide5()
    slide6()
    slide7()
    slide8()
    slide12()
    slide16()
    slide19()
    slide20()
    slide21()
    slide22()
    slide23()
    slide24()
