# This file will house the code for automatically finding the data points needed for slide 1. 

import pandas as pd 
import numpy as np 

# this take the aggregated data as an argument and then with that data returns the data 
# needed for slide 1 in an excel workbook


# this take the aggregated sellout & groups at a fiscal year level & gives you the data for volume & Value
def Preparing_slide1_data(data,number_of_years):
    print("--------------Process start : Preparing data")
    # Aggregating the sellout data
    df1 = data.groupby(['FISCAL YEAR'])[['Sellout on 12-04',
       'Sellout off 12-04','On Prem Value AP2','Off Prem Value AP2','Total Value','New Sellout 11-4']].sum().reset_index()

    # for volume     
    df1['Sellout on 12-04'] = round(df1['Sellout on 12-04']/1000000,0)
    df1['Sellout off 12-04'] = round(df1['Sellout off 12-04']/1000000,0)
    df1['New Sellout 11-4'] = round(df1['New Sellout 11-4']/1000000,0)

    # For value
    df1['On Prem Value AP2'] = round(df1['On Prem Value AP2']/1000000,0)
    df1['Off Prem Value AP2'] = round(df1['Off Prem Value AP2']/1000000,0)
    df1['Total Value'] = round(df1['Total Value']/1000000,0)

    # Taking only the 5 years for our case & using it for caluclating growth rates
    latest_year = df1["FISCAL YEAR"].max()
    filtered_df = df1[df1["FISCAL YEAR"].between(latest_year - number_of_years+1, latest_year)]
    filtered_df['Prev Year'] = filtered_df['FISCAL YEAR'] - 1

    # Megring to calcutae growth rates 
    df_merged = pd.merge(filtered_df,df1,left_on=['Prev Year'],right_on=['FISCAL YEAR'],suffixes=('',' Prev'))
    
    # Calculating growth rates & shares 
    df_merged['On prem 9L growth'] = round((df_merged['Sellout on 12-04']/df_merged['Sellout on 12-04 Prev'] - 1)*100,1)
    df_merged['Off prem 9L growth'] = round((df_merged['Sellout off 12-04']/df_merged['Sellout off 12-04 Prev'] - 1)*100,1)
    df_merged['Total Volume growth'] = round((df_merged['New Sellout 11-4']/df_merged['New Sellout 11-4 Prev'] - 1)*100,1)

    df_merged['On prem Value growth'] = round((df_merged['On Prem Value AP2']/df_merged['On Prem Value AP2 Prev'] - 1)*100,1)
    df_merged['Off prem Value growth'] = round((df_merged['Off Prem Value AP2']/df_merged['Off Prem Value AP2 Prev'] - 1)*100,1)
    df_merged['Total Value growth'] = round((df_merged['Total Value']/df_merged['Total Value Prev'] - 1)*100,1)

    df_merged.drop(['Prev Year',
       'FISCAL YEAR Prev', 'Sellout on 12-04 Prev', 'Sellout off 12-04 Prev','Total Value Prev','New Sellout 11-4 Prev',
       'On Prem Value AP2 Prev', 'Off Prem Value AP2 Prev'],axis=1,inplace=True)    
    
    df_merged['On Vol share'] = round((df_merged['Sellout on 12-04']/(df_merged['Sellout on 12-04'] + df_merged['Sellout off 12-04']))*100,1)
    df_merged['Off Vol share'] = round((df_merged['Sellout off 12-04']/(df_merged['Sellout on 12-04'] + df_merged['Sellout off 12-04']))*100,1)

    df_merged['On Val share'] = round((df_merged['On Prem Value AP2']/(df_merged['On Prem Value AP2'] + df_merged['Off Prem Value AP2']))*100,1)
    df_merged['Off Val share'] = round((df_merged['Off Prem Value AP2']/(df_merged['On Prem Value AP2'] + df_merged['Off Prem Value AP2']))*100,1)
    
    print(df_merged.columns)
    return df_merged

# Gives you the CAGR for the last number of years based on requirement.
def CAGR_data_prep(data,latest_year,number_of_years):
    # normal data CAGR
    df = Preparing_slide1_data(data,number_of_years)
    total_volume_CAGR = round(((((list(df[df['FISCAL YEAR'].isin([latest_year])]['New Sellout 11-4'])[0])/(list(df[df['FISCAL YEAR'].isin([latest_year-number_of_years+1])]['New Sellout 11-4'])[0]))**(1/number_of_years))-1)*100,1)
    total_value_CAGR = round(((((list(df[df['FISCAL YEAR'].isin([latest_year])]['Total Value'])[0])/(list(df[df['FISCAL YEAR'].isin([latest_year-number_of_years+1])]['Total Value'])[0]))**(1/number_of_years))-1)*100,1)

    # Excl RTD's CAGR
    df = Preparing_slide1_data(data[~data['New Category'].isin(['RTD'])],number_of_years)
    total_volume_CAGR_excl_RTD = round(((((list(df[df['FISCAL YEAR'].isin([latest_year])]['New Sellout 11-4'])[0])/(list(df[df['FISCAL YEAR'].isin([latest_year-number_of_years+1])]['New Sellout 11-4'])[0]))**(1/number_of_years))-1)*100,1)
    total_value_CAGR_excl_RTD = round(((((list(df[df['FISCAL YEAR'].isin([latest_year])]['Total Value'])[0])/(list(df[df['FISCAL YEAR'].isin([latest_year-number_of_years+1])]['Total Value'])[0]))**(1/number_of_years))-1)*100,1)

    return total_volume_CAGR,total_value_CAGR,total_volume_CAGR_excl_RTD,total_value_CAGR_excl_RTD


# This function will call the prepared dataset and put it in the format necessary for the template to be stored
def Slide1(data,latest_year,number_of_years):
    
    try: 
        df = Preparing_slide1_data(data,number_of_years)
        print("--------------Process start : Completed data Prep")
    except:
        print("There is an error with preparing the data for Slide 1")

    try :     
        
        df_chart1 = df[['FISCAL YEAR', 'Sellout on 12-04', 'Sellout off 12-04']]
        df_chart2 = df[['FISCAL YEAR', 'On Prem Value AP2', 'Off Prem Value AP2']]

        df_table1 = df[['FISCAL YEAR','On prem 9L growth', 'Off prem 9L growth','Total Volume growth','On Vol share','Off Vol share']]
        df_table2 = df[['FISCAL YEAR','On prem Value growth', 'Off prem Value growth','Total Value growth','On Val share','Off Val share']]
        print(df_table1)
        # Define latest year here & call the additional data points charts
        
        total_volume_CAGR,total_value_CAGR,total_volume_CAGR_excl_RTD,total_value_CAGR_excl_RTD = CAGR_data_prep(data,latest_year,number_of_years)
        
        df_extra = pd.DataFrame({
            'total_volume_CAGR': [total_volume_CAGR],
            'total_value_CAGR': [total_value_CAGR],
            'total_volume_CAGR_excl_RTD': [total_volume_CAGR_excl_RTD],
            'total_value_CAGR_excl_RTD': [total_value_CAGR_excl_RTD]
        })
        print("hereeeeee")
        output_path = r"Insights_Deck_Automation\Excel_Templates\Slide1\Slide1.xlsx"
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            df_chart1.to_excel(writer, index=False, sheet_name="chart1")
            df_chart2.to_excel(writer, index=False, sheet_name="chart2")
            df_table1.to_excel(writer, index=False, sheet_name="table1")
            df_table2.to_excel(writer, index=False, sheet_name="table2")
            df_extra.to_excel(writer, index=False, sheet_name="additional")
        
        print("--------------Process end : Successfully written data")

    except: 
        print("There is an error with writing to the excel file")

    

    return 0

# number_of_years = 5
# latest_year = 2024
# data = pd.read_csv(r"Sellout_files\\Aggregated_sellout.csv")
# Slide1(data,latest_year,number_of_years)
