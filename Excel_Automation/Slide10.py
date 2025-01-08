import pandas as pd
import numpy as np

# Load the dataset and process it
# file_path = "C:\\Users\\divyashish.s.lv\\Downloads\\FY18-FY24 H2 Sellout.csv"
# df = pd.read_csv(file_path)

def calculate_on_prem_share(df, year,categories):
    

    # Combine 'WHISKEY AMERICAN' and 'WHISKEY CANADIAN' into 'NA Whiskey'
    df['New Category'] = df['New Category'].replace({'WHISKEY AMERICAN': 'NA WHISKEY', 'WHISKEY CANADIAN': 'NA WHISKEY'})
    df['New Category'] = df['New Category'].replace({ 'MEZCAL': 'TEQUILA','REPOSADO': 'TEQUILA', 'BLANCO': 'TEQUILA', 'ANEJO + OTHERS': 'TEQUILA'})
    

    # Filter data for the relevant categories and year
    df_filtered = df[df['FISCAL YEAR'] == year]
    df_filtered = df_filtered[df_filtered['New Category'].isin(categories)]

    # Group by category and calculate On-Prem value sum
    category_on_prem_values = df_filtered.groupby('New Category')['On Prem Value AP2'].sum().reset_index()

    total_on_prem_value = category_on_prem_values['On Prem Value AP2'].sum()

    # Calculate On-Prem Share in percentage
    category_on_prem_values['On-Prem Share'] = (category_on_prem_values['On Prem Value AP2'] / total_on_prem_value) * 100

    # Reshape the output (making categories as columns)
    category_on_prem_values = category_on_prem_values.set_index('New Category').T
    return category_on_prem_values

def calculate_on_prem_share_return_index(df,categories):
    # Get On-Prem Share for H1 FY24 and H1 FY19
    on_prem_share_fy24 = calculate_on_prem_share(df, 2024,categories)
    on_prem_share_fy19 = calculate_on_prem_share(df, 2019,categories)

    # Calculate the On-Prem Share Return Index
    on_prem_share_return_index = (on_prem_share_fy24 / on_prem_share_fy19) *100

    # Add 'Total Spirits Benchmark' row as None values
    # on_prem_share_return_index.loc['Total Spirits Benchmark'] = [None] * len(on_prem_share_return_index.columns)

    # Add 'H1 FY24 On-Prem $ Share' and 'H1 FY19 On-Prem $ Share' rows to show shares
    on_prem_share_return_index.loc['H1 FY24 On-Prem $ Share'] = on_prem_share_fy24.loc['On-Prem Share'].values
    on_prem_share_return_index.loc['H1 FY19 On-Prem $ Share'] = on_prem_share_fy19.loc['On-Prem Share'].values

    # Add 'On-Prem Share Return Index' row
    on_prem_share_return_index.loc['On-Prem Share Return Index'] = (on_prem_share_return_index.loc['H1 FY24 On-Prem $ Share'] / on_prem_share_return_index.loc['H1 FY19 On-Prem $ Share']) * 100

    on_prem_share_return_index = on_prem_share_return_index.drop('H1 FY24 On-Prem $ Share')
    on_prem_share_return_index = on_prem_share_return_index.drop('H1 FY19 On-Prem $ Share')
    on_prem_share_return_index = on_prem_share_return_index.drop('On Prem Value AP2')
    on_prem_share_return_index = on_prem_share_return_index.drop('On-Prem Share')

    # Ensure the columns are in the correct order and match the desired categories
    on_prem_share_return_index.columns = ['TEQUILA', 'SINGLE MALT SCOTCH', 'VODKA', 'RUM', 
                                          'CORDIALS', 'GIN', 'BLENDED SCOTCH', 'WHISKEY IRISH', 
                                          'COGNAC', 'NA WHISKEY','RTD']
    
    on_prem_share_fy24 = on_prem_share_fy24.drop('On Prem Value AP2')

    # on_prem_share_fy24['New Category'] = on_prem_share_fy24.index

    on_prem_share_fy24.columns = categories
    on_prem_share_return_index.columns = categories

     # Now pivot, as we are directly working with the index
    on_prem_share_fy24_pivoted = on_prem_share_fy24.T
    on_prem_share_fy24_pivoted = on_prem_share_fy24_pivoted.round(1)


    return on_prem_share_fy24_pivoted, on_prem_share_return_index


def top_growth_contributors(df, current_year, prev_year,categories):

    # Filter data for the current year and previous year
    df_current = df[df['FISCAL YEAR'] == current_year]
    df_previous = df[df['FISCAL YEAR'] == prev_year]

    # Group by CATEGORY and BRAND to calculate total On-Prem Value AP2 for both years
    current_year_values = (
        df_current.groupby(['New Category', 'New Brand'])['On Prem Value AP2']
        .sum()
        .reset_index()
        .rename(columns={'On Prem Value AP2': 'Current Year Value'})
    )
    previous_year_values = (
        df_previous.groupby(['New Category', 'New Brand'])['On Prem Value AP2']
        .sum()
        .reset_index()
        .rename(columns={'On Prem Value AP2': 'Previous Year Value'})
    )

    # Merge the current and previous year data on CATEGORY and BRAND
    growth_df = pd.merge(
        current_year_values,
        previous_year_values,
        on=['New Category', 'New Brand'],
        how='left'
    )

    # Fill missing previous year values with 0 (e.g., for new brands)
    growth_df['Previous Year Value'] = growth_df['Previous Year Value'].fillna(0)

    # Calculate growth as the difference and percentage change
    growth_df['Growth Value'] = growth_df['Current Year Value'] - growth_df['Previous Year Value']
    growth_df['Growth %'] = (growth_df['Growth Value'] / growth_df['Previous Year Value'].replace(0, np.nan)) * 100
    growth_df['Growth %'] = growth_df['Growth %'].fillna(0)  # Replace NaN with 0 for percentage growth

    # Sort the data within each category by Growth Value (descending)
    growth_df = growth_df.sort_values(by=['New Category', 'Growth Value'], ascending=[True, False])

    # Keep only the top contributor (per category)
    top_growth_contributors = growth_df.groupby('New Category').head(3).reset_index(drop=True)



    # Return the DataFrame
    return top_growth_contributors


def Slide10(df,current_year,categories):
    prev_year = current_year-1

    # categories = ['RTD', 'TEQUILA','GIN','WHISKEY IRISH', 'CORDIALS', 'VODKA','SINGLE MALT SCOTCH', 'RUM',  
    #            'NA WHISKEY','COGNAC' ,'BLENDED SCOTCH' ]

    on_prem_share_fy24, on_prem_share_return_index = calculate_on_prem_share_return_index(df,categories)
    growth_contributers= top_growth_contributors(df, current_year, prev_year,categories)
    
    
    # Save the output to an Excel file with two sheets
    output_path = r"Insights_Deck_Automation\Excel_Templates\\Slide10\\Slide10.xlsx"
    with pd.ExcelWriter(output_path) as writer:

        on_prem_share_return_index.to_excel(writer, sheet_name='Chart 1')

        on_prem_share_fy24.to_excel(writer, sheet_name='Table 1')
        
        growth_contributers.to_excel(writer, sheet_name='Growth brands')
    
    # Display final result
    print("Excel file with On-Prem Share and On-Prem Share Return Index has been saved.")

# Categories to display

# df = pd.read_csv(r"Insights_Deck_Automation\Sellout_files\Aggregated_sellout.csv")
# current_year= 2024
# prev_year=2023
# Slide10(df,current_year)