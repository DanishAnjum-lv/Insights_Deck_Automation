# Importing the necessary packages and modules 

import pandas as pd 
import numpy as np

#Reading the existing sellout and aggregating it to create a copy of the sellout but in a smaller format for  later use
# Note for later use : this code is written such that the current sellout from FY19 to FY24 (at a fiscal year level)
# has to be fed in and the code will aggregate it at a fiscal year level. 


def Sellout_aggregation(Sellout):
    try : 
        print("--------------Process start : Aggregating the sellout - Beggining")

        # Aggregating code 
        Sellout_agg = Sellout.groupby(['FISCAL YEAR', 'GEOGRAPHY',
        'Sub_brand', 'Subcategory', 'Brand', 'New Brand', 'Category',
        'New Category', 'MANUFACTURER_SUPPLIER','Nielsen Syndicated Price Tier'])[[ 'New Sellout 11-4', 'Sellout on 12-04', 'On Prem Value AP2',
        'Off Prem Value AP2', 'Sellout off 12-04']].sum().reset_index()
        
        Sellout_agg['Total Value'] = Sellout_agg['Off Prem Value AP2'] + Sellout_agg['On Prem Value AP2']

        # Saving the sellout
        Sellout_agg.to_csv(r"Sellout_files\\Aggregated_sellout.csv",index=False)
        print("--------------Process End : Saved Aggregated Sellout to the Folder")

    except:
        print("--------------Process End : There's an error with Aggregating the sellout")

    return 0

# data = pd.read_csv(r"Sellout_files\\FY18 to FY24 H1 with Mezcal name corrections, Pernod brands mapping & Price Tier mapping & Lalo + Tequila, Teeling Corrections - 13.09.24.csv")
# Sellout_aggregation(data)