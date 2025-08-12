import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings("ignore")


# Function to process data by year and column
def calculate_contributions(df, year, quarters, value_column):
    filtered_df = df[(df['FISCAL YEAR'] == year) & (df['Quarter'].isin(quarters))]
    grouped_df = (
        filtered_df.groupby('Nielsen Syndicated Price Tier')[value_column]
        .sum()
        .reset_index()
    )
    total_value = grouped_df[value_column].sum()
    grouped_df['Contribution'] = (grouped_df[value_column] / total_value) * 100

    # Calculate SP+ values
    super_ultra_df = grouped_df[grouped_df['Nielsen Syndicated Price Tier'].isin(['SUPER', 'ULTRA'])]
    sp_plus_total_value = super_ultra_df[value_column].sum()
    sp_plus_contribution = super_ultra_df['Contribution'].sum()

    # Append SP+ row
    sp_plus_row = {
        'Nielsen Syndicated Price Tier': 'SP+',
        value_column: sp_plus_total_value,
        'Contribution': sp_plus_contribution
    }
    grouped_df = pd.concat([grouped_df, pd.DataFrame([sp_plus_row])], ignore_index=True)

    return grouped_df

# Function to calculate growth drivers and decliners
def calculate_growth_drivers_decliners(df, year, quarters, value_column, categories):
    filtered_df = df[
        (df['FISCAL YEAR'].isin([year, year - 1])) & 
        (df['Quarter'].isin(quarters))
    ]
    
    pivots = {}
    growth_drivers_output = []
    growth_decliners_output = []

    for category in categories:
        if category == 'SP+':
            category_filtered_df = filtered_df[
                filtered_df['Nielsen Syndicated Price Tier'].isin(['SUPER', 'ULTRA'])
            ]
        else:
            category_filtered_df = filtered_df[
                filtered_df['Nielsen Syndicated Price Tier'] == category
            ]
        
        category_pivot = (
            category_filtered_df.groupby(['New Brand','FISCAL YEAR'])[value_column].sum().unstack('FISCAL YEAR').reset_index()
        )
        
        category_pivot.columns = ['New Brand' ,f'{year-1} {value_column}', f'{year} {value_column}']
        
        category_pivot = category_pivot[
            (category_pivot[f'{year-1} {value_column}'].notnull()) & 
            (category_pivot[f'{year} {value_column}'].notnull()) & 
            (category_pivot[f'{year-1} {value_column}'] != 0) & 
            (category_pivot[f'{year} {value_column}'] != 0)
        ]
        
        category_pivot['jump'] = category_pivot[f'{year} {value_column}'] - category_pivot[f'{year-1} {value_column}']

        positive_jumps_df = category_pivot[category_pivot['jump'] > 0]
        negative_jumps_df = category_pivot[category_pivot['jump'] < 0]

        total_positive_jump = positive_jumps_df['jump'].sum()
        total_negative_jump = negative_jumps_df['jump'].sum()

        positive_jumps_df['brand contribution'] = positive_jumps_df['jump'] / total_positive_jump
        negative_jumps_df['brand contribution'] = negative_jumps_df['jump'] / total_negative_jump

        positive_jumps_df_sorted = positive_jumps_df.sort_values('brand contribution', ascending=False)
        negative_jumps_df_sorted = negative_jumps_df.sort_values('brand contribution', ascending=False)

        positive_jumps_df_sorted = positive_jumps_df_sorted[~positive_jumps_df_sorted['New Brand'].str.contains('PL', case=False, na=False)]
        negative_jumps_df_sorted = negative_jumps_df_sorted[~negative_jumps_df_sorted['New Brand'].str.contains('PL', case=False, na=False)]

        positive_jumps_df_sorted_top3 = positive_jumps_df_sorted.head(3)
        negative_jumps_df_sorted_top3 = negative_jumps_df_sorted.head(3)

        growth_drivers = [
            f"{row['New Brand']}({row['brand contribution'] * 100:.2f})" for _, row in positive_jumps_df_sorted_top3.iterrows()
        ]
        
        growth_decliners = [
            f"{row['New Brand']}({row['brand contribution'] * 100:.2f})" for _, row in negative_jumps_df_sorted_top3.iterrows()
        ]
        
        growth_drivers_output.append(', '.join(growth_drivers))
        growth_decliners_output.append(', '.join(growth_decliners))

        pivots[category] = category_pivot

    return growth_drivers_output, growth_decliners_output

# Function to calculate point change (now separate)
def calculate_point_change(df_new, df_old, output_df):
    temp_new = df_new.set_index('Nielsen Syndicated Price Tier')['Contribution']
    temp_old = df_old.set_index('Nielsen Syndicated Price Tier')['Contribution']
    return output_df['Category'].map(temp_new - temp_old).fillna(0)

# Function to handle the entire workflow
def Slide2(df,year,quarters,categories):
    # Process data for each fiscal year and scenario
    df_2021 = calculate_contributions(df, year - 2, quarters, 'total value')
    df_2022 = calculate_contributions(df, year - 1, quarters, 'total value')
    df_2023 = calculate_contributions(df, year, quarters, 'total value')

    df_2022_on = calculate_contributions(df, year - 1, quarters, 'On Prem Value AP2')
    df_2023_on = calculate_contributions(df, year, quarters, 'On Prem Value AP2')

    df_2022_off = calculate_contributions(df, year - 1, quarters, 'Off Prem Value AP2')
    df_2023_off = calculate_contributions(df, year, quarters, 'Off Prem Value AP2')

    # Combine results into the final output format
    categories = ['ULTRA', 'SUPER', 'PREMIUM', 'MID', 'VALUE', 'SP+']
    output_df = pd.DataFrame({'Category': categories})

    # Map contributions to the output DataFrame
    def map_contributions(df):
        temp = df.set_index('Nielsen Syndicated Price Tier')['Contribution']
        return output_df['Category'].map(temp).fillna(0)

    # Add the contribution data to the output DataFrame
    output_df[f'FY{str(year-2)[-2:]}'] = map_contributions(df_2021)
    output_df[f'FY{str(year-1)[-2:]}'] = map_contributions(df_2022)
    output_df[f'FY{str(year)[-2:]} Total Mkt'] = map_contributions(df_2023)
    output_df[f'FY{str(year-1)[-2:]} On Prem'] = map_contributions(df_2022_on)
    output_df[f'FY{str(year)[-2:]} On Prem'] = map_contributions(df_2023_on)
    output_df[f'FY{str(year-1)[-2:]} Off Prem'] = map_contributions(df_2022_off)
    output_df[f'FY{str(year)[-2:]} Off Prem'] = map_contributions(df_2023_off)


    # Reorder columns if needed
    output_df = output_df[
    [
        'Category',
        f'FY{str(year-1)[-2:]}',                # FY22
        f'FY{str(year)[-2:]} Total Mkt',        # FY23 Total Mkt
        f'FY{str(year)[-2:]} On Prem',          # FY23 On Prem
        f'FY{str(year)[-2:]} Off Prem'          # FY23 Off Prem
    ]
]

    # Calculate point changes using the separate function
    point_change_df = pd.DataFrame({'Category': categories})

    point_change_df[f'FY{str(year-1)[-2:]} - FY{str(year-2)[-2:]}'] = calculate_point_change(df_2022, df_2021, output_df)
    point_change_df[f'FY{str(year)[-2:]} Total Mkt - FY{str(year-1)[-2:]}'] = calculate_point_change(df_2023, df_2022, output_df)
    point_change_df[f'FY{str(year)[-2:]} On Prem - FY{str(year-1)[-2:]} On Prem'] = calculate_point_change(df_2023_on, df_2022_on, output_df)
    point_change_df[f'FY{str(year)[-2:]} Off Prem - FY{str(year-1)[-2:]} Off Prem'] = calculate_point_change(df_2023_off, df_2022_off, output_df)


    # Split the output_df into two DataFrames
    output_df_except_sp = output_df[output_df['Category'] != 'SP+'].reset_index(drop=True)
    output_df_sp_only = output_df[output_df['Category'] == 'SP+'].reset_index(drop=True)

    # Calculate growth drivers and decliners
    df_2022_growth_drivers, df_2022_growth_decliners = calculate_growth_drivers_decliners(df, year - 1, quarters, 'total value', categories)
    df_2023_growth_drivers, df_2023_growth_decliners = calculate_growth_drivers_decliners(df, year, quarters, 'total value', categories)
    df_2023_on_growth_drivers, df_2023_on_growth_decliners = calculate_growth_drivers_decliners(df, year, quarters, 'On Prem Value AP2', categories)
    df_2023_off_growth_drivers, df_2023_off_growth_decliners = calculate_growth_drivers_decliners(df, year, quarters, 'Off Prem Value AP2', categories)

    # Convert results to DataFrames
    df_2022_growth_drivers = pd.DataFrame(df_2022_growth_drivers)
    df_2023_growth_drivers = pd.DataFrame(df_2023_growth_drivers)
    df_2023_on_growth_drivers = pd.DataFrame(df_2023_on_growth_drivers)
    df_2023_off_growth_drivers = pd.DataFrame(df_2023_off_growth_drivers)

    df_2022_growth_decliners = pd.DataFrame(df_2022_growth_decliners)
    df_2023_growth_decliners = pd.DataFrame(df_2023_growth_decliners)
    df_2023_on_growth_decliners = pd.DataFrame(df_2023_on_growth_decliners)
    df_2023_off_growth_decliners = pd.DataFrame(df_2023_off_growth_decliners)

    growth_drivers_output_df = pd.DataFrame({'Category': categories})

    def map_contributions1(df, year_column):
        return df[0]

    growth_decliners_output_df = pd.DataFrame({'Category': categories})

# Dynamically add contributions for growth drivers
    growth_drivers_output_df[f'FY{str(year-1)[-2:]}'] = map_contributions1(df_2022_growth_drivers, f'FY{str(year-1)[-2:]}')
    growth_drivers_output_df[f'FY{str(year)[-2:]} Total Mkt'] = map_contributions1(df_2023_growth_drivers, f'FY{str(year)[-2:]} Total Mkt')
    growth_drivers_output_df[f'FY{str(year)[-2:]} On Prem'] = map_contributions1(df_2023_on_growth_drivers, f'FY{str(year)[-2:]} On Prem')
    growth_drivers_output_df[f'FY{str(year)[-2:]} Off Prem'] = map_contributions1(df_2023_off_growth_drivers, f'FY{str(year)[-2:]} Off Prem')

    # Dynamically add contributions for growth decliners
    growth_decliners_output_df[f'FY{str(year-1)[-2:]}'] = map_contributions1(df_2022_growth_decliners, f'FY{str(year-1)[-2:]}')
    growth_decliners_output_df[f'FY{str(year)[-2:]} Total Mkt'] = map_contributions1(df_2023_growth_decliners, f'FY{str(year)[-2:]} Total Mkt')
    growth_decliners_output_df[f'FY{str(year)[-2:]} On Prem'] = map_contributions1(df_2023_on_growth_decliners, f'FY{str(year)[-2:]} On Prem')
    growth_decliners_output_df[f'FY{str(year)[-2:]} Off Prem'] = map_contributions1(df_2023_off_growth_decliners, f'FY{str(year)[-2:]} Off Prem')



    # Export the results to Excel
    # output_path = r"Excel_Templates\\Slide2\\Slide2.xlsx"
    # output_path = r"Insights_Deck_Automation\Excel_Templates\Slide2\Slide2.xlsx"

    #New sheet for header & subheader
    header_text = "Price Tier Contribution to Total Spirits Value" 
    subheader_text = ""

    output_path = r"Excel_Templates\Slide2\Slide2.xlsx"
    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        output_df_except_sp.to_excel(writer, sheet_name='Chart 1', index=False)
        output_df_sp_only.to_excel(writer, sheet_name='SP+', index=False)
        point_change_df.to_excel(writer, sheet_name='Point Chg', index=False)
        growth_drivers_output_df.to_excel(writer, sheet_name='Growth Drivers', index=False)
        growth_decliners_output_df.to_excel(writer, sheet_name='Growth Decliners', index=False)
        pd.DataFrame({
            "HEADER_TEXT": [header_text],
            "SUBHEADER_TEXT": [subheader_text]
        }).to_excel(writer, sheet_name='Headers', index=False)
    # print(output_df_except_sp)
    # print(output_df_sp_only)
    # print(point_change_df)              
    # print(growth_drivers_output_df)
    # print(growth_decliners_output_df)

    print("Sheets exported successfully!")

# Declare variables outside the functions
# year = 2023
# quarters = [1, 2, 3, 4]
# categories = ['ULTRA', 'SUPER', 'PREMIUM', 'MID', 'VALUE', 'SP+']
# # Call the function to process the data
# df=pd.read_csv(r"C:\Users\danish.shaik.lv\Documents\PRUSA FY24 H2\Insights Deck Automation\FY18-FY24 H2 Sellout.csv")
# Slide2(df,year,quarters,categories)
