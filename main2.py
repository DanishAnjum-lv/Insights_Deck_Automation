### Main Function for entire Insights Deck Automation

#-------------------------------------------------------------------------------------------------#
# Importing necessary packages 
import json
import subprocess
import csv
from collections import defaultdict
from pptx import Presentation
import pandas as pd
import os
from comtypes.client import CreateObject

#-------------------------------------------------------------------------------------------------#
# Calling the packages & functions from other folders 

#-------------------------------------------------------------------------------------------------#

#

# main.py

import sys
import pandas as pd

# Adding the path to include the necessary modules
# sys.path.append("C:/Users/danish.shaik.lv/Documents/PRUSA FY24 H2/Insights Deck Automation/Insights_Deck_Automation")
base_path = "C:\\Users\\danish.shaik.lv\\Documents\\From_March_2025\\Automatrix\\"

# Adding the path to include the necessary modules
sys.path.append(base_path + "Insights_Deck_Automation")

from Automation.slide1 import *
from Automation.slide2 import *
from Automation.slide3 import *
from Automation.slide4 import *
from Automation.slide5 import *
from Automation.slide6 import *
from Automation.slide7 import *
from Automation.slide8 import *
from Automation.slide9 import *
from Automation.slide10 import *
from Automation.slide11 import *
from Automation.slide12 import *
from Automation.slide13 import *
from Automation.slide14 import *
from Automation.slide15 import *
from Automation.slide16 import *
from Automation.slide17 import *
from Automation.slide18 import *
from Automation.slide19 import *
from Automation.slide20 import *
from Automation.slide21 import *
from Automation.slide22 import *
from Automation.slide23 import *
from Automation.slide24 import *
from Automation.slide30 import *
from Automation.slide31 import *
from Automation.slide41 import *
from Automation.slide42 import *

ppttc_local_location = "C:\\Users\\danish.shaik.lv\\think-cell\\ppttc.exe"

df = pd.read_csv(r"C:\Users\danish.shaik.lv\Downloads\FY18-FY24 Sellout Final 10-03-25 (2).csv")

df['On Prem Value AP2'].fillna(0,inplace=True)
df['Off Prem Value AP2'].fillna(0,inplace=True)

df['Sellout on 12-04'].fillna(0,inplace=True)
df['Sellout off 12-04'].fillna(0,inplace=True)

df['total value']=df['On Prem Value AP2']+df['Off Prem Value AP2']
df['TOTAL VOLUME']=df['Sellout on 12-04']+df['Sellout off 12-04']

# def slide1():
#     number_of_years = 5
#     latest_year = 2024
#     automate_slide_1(df,latest_year,number_of_years,ppttc_local_location,base_path)

def slide2():
    # Define only the dynamic variables here
    year = 2024
    quarters = [1, 2, 3, 4]
    categories = ['ULTRA', 'SUPER', 'PREMIUM', 'MID', 'VALUE', 'SP+']

    # Call the automate_slide_2 function from slide2.py
    automate_slide_2(df, year, quarters, categories, ppttc_local_location,base_path)

# def slide3():
#     number_of_years = 5
#     latest_year = 2024
#     automate_slide_3(df,latest_year,ppttc_local_location,base_path)

# def slide4():
#     number_of_years = 5
#     latest_year = 2024
#     categories = ['TOTAL SPIRITS', 'NA WHISKEY', 'VODKA', 'TEQUILA', 'CORDIALS', 'COGNAC', 'RUM', 'GIN', 'WHISKEY IRISH', 'BLENDED SCOTCH', 'SINGLE MALT SCOTCH', 'RTD', 'RTS', 'MEZCAL']     
#     quarter = [1,2,3,4]
#     automate_slide_4(df,latest_year,categories,quarter,number_of_years,ppttc_local_location)

def slide5():
    # Define only the dynamic variables here
    year = 2024
    quarters = [1, 2, 3, 4]
    # Define the categories list
    categories = ['Total Spirits','WHISKEY IRISH', 'VODKA', 'RUM','NA WHISKEY','CORDIALS', 'SINGLE MALT SCOTCH', 
              'GIN', 'TEQUILA', 'BLENDED SCOTCH', 'COGNAC', 'RTD']

    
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
    year = 2024
    quarters = [1, 2, 3, 4]
    automate_slide_8(df,year,quarters,ppttc_local_location,base_path)

# def slide9():
#     categories = ['Total Spirits','WHISKEY IRISH', 'VODKA', 'CORDIALS', 'RUM', 'SINGLE MALT SCOTCH', 
#               'GIN', 'NA WHISKEY', 'TEQUILA', 'BLENDED SCOTCH', 'COGNAC', 'RTD','MEZCAL']
#     latest_year = 2024
#     automate_slide_9(df,latest_year,categories,ppttc_local_location,base_path)

# def slide10():
#     categories = ['RTD', 'TEQUILA','GIN','WHISKEY IRISH', 'CORDIALS', 'VODKA','SINGLE MALT SCOTCH', 'RUM',  
#                'NA WHISKEY','COGNAC' ,'BLENDED SCOTCH' ]
#     latest_year = 2024
#     automate_slide_10(df,latest_year,categories,ppttc_local_location,base_path)

# def slide11():
#     suppliers = ['DIAGEO', 'PERNOD RICARD', 'BACARDI', 'FIFTH GENERATION', 'SAZERAC', 'BEAM SUNTORY', 'BROWN-FORMAN',
#          'PROXIMO', 'CAMPARI', 'HEAVEN HILL', 'MOET & HENNESSY', 'E&J GALLO', 'WILLIAM GRANT', 'REMY COINTREAU', 'CONSTELLATION']
#     latest_year = 2024
#     automate_slide_11(df,latest_year,suppliers,ppttc_local_location,base_path)

def slide12():
    categories = ['TEQUILA', 'GIN', 'WHISKEY IRISH', 'CORDIALS', 'VODKA', 'SINGLE MALT SCOTCH',
                  'RUM', 'NA WHISKEY', 'COGNAC', 'BLENDED SCOTCH']
    precovid_year=2019
    current_year=2024
    quarters = [1, 2, 3, 4]
    automate_slide_12(df,precovid_year,current_year,quarters,categories,ppttc_local_location,base_path)

# def slide13():
#     categories = ['Total Spirits','WHISKEY IRISH', 'VODKA', 'CORDIALS', 'RUM', 'SINGLE MALT SCOTCH', 
#               'GIN', 'NA WHISKEY', 'TEQUILA', 'BLENDED SCOTCH', 'COGNAC', 'RTD','MEZCAL']
#     latest_year = 2024
#     automate_slide_13(df,latest_year,categories,ppttc_local_location,base_path)

# def slide14():
#     suppliers = ['DIAGEO', 'PERNOD RICARD', 'BACARDI', 'FIFTH GENERATION', 'SAZERAC', 'BEAM SUNTORY', 'BROWN-FORMAN',
#          'PROXIMO', 'CAMPARI', 'HEAVEN HILL', 'MOET & HENNESSY', 'E&J GALLO', 'WILLIAM GRANT', 'REMY COINTREAU', 'CONSTELLATION']
#     latest_year = 2024
#     automate_slide_14(df,latest_year,suppliers,ppttc_local_location,base_path)

# def slide15():
#     categories = [ 'WHISKEY IRISH', 'VODKA', 'RUM', 'CORDIALS', 'SINGLE MALT SCOTCH', 'GIN', 'TEQUILA', 
#         'NA WHISKEY', 'BLENDED SCOTCH', 'COGNAC', 'RTD', 'SPIRITS A/O']
#     latest_year = 2024
#     automate_slide_15(df,latest_year,categories,ppttc_local_location,base_path)

def slide16():
    year=2024
    quarters=[1,2,3,4]
    automate_slide_16(df,year,quarters,ppttc_local_location,base_path)

# def slide17():
#     quarters = [1,2,3,4]
#     year=2024
#     automate_slide_17(df,year,quarters,ppttc_local_location,base_path)

# def slide18():
#     categories = [ 'WHISKEY IRISH', 'VODKA', 'RUM', 'CORDIALS', 'SINGLE MALT SCOTCH', 'GIN', 'TEQUILA', 
#         'NA WHISKEY', 'BLENDED SCOTCH', 'COGNAC', 'RTD', 'SPIRITS A/O']
#     latest_year = 2024
#     automate_slide_18(df,latest_year,categories,ppttc_local_location,base_path)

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
    categories = ['NA + IRISH', 'VODKA', 'RUM', 'CORDIALS', 'SINGLE MALT', 'COGNAC', 'US WHISKEY', 'TEQUILA','RTD']
    year = 2024
    quarters = [1, 2,3,4]
    automate_slide_21(df,year,quarters,categories,ppttc_local_location,base_path)

def slide22():
    categories = ['NA + IRISH', 'VODKA', 'RUM', 'CORDIALS', 'SINGLE MALT', 'COGNAC', 'US WHISKEY', 'TEQUILA','RTD']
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

def slide30():
    year=2024
    quarters=[1,2,3,4]
    categories = ['WHISKEY AMERICAN', 'WHISKEY CANADIAN']
    automate_slide_30(df,year,quarters,categories,ppttc_local_location,base_path)

def slide31():
    year=2024
    quarters=[1,2,3,4]
    categories = ['WHISKEY AMERICAN']
    automate_slide_31(df,year,quarters,categories,ppttc_local_location,base_path)

def slide41():
    year=2024
    quarters=[1,2,3,4]
    category='RUM'
    brand='MALIBU'
    automate_slide_41(df,year,quarters,category,brand,ppttc_local_location,base_path)

def slide42():
    year=2024
    quarters=[1,2,3,4]
    categories = ['RUM']
    automate_slide_42(df,year,quarters,categories,ppttc_local_location,base_path)

if __name__ == "__main__":
    # #slide1()
    slide2()
    # slide3()
    # slide4()
    # slide5()
    # slide6()
    # slide7()
    # slide8()
    # slide9()
    # slide10()
    # slide11()
    # slide12()
    # # slide13()
    # # slide14()
    # # slide15()
    # slide16()
    # # slide17()
    # # slide18()
    # slide19()
    # slide20()
    # slide21()
    # slide22()
    # slide23()
    # slide24()
    # slide30()
    # # slide31()
    # slide41()
    # slide42()






