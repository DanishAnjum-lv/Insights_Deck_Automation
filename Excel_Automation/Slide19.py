import pandas as pd
import numpy as np
import warnings
warnings.filterwarnings("ignore")

# Function to calculate index for specific geographies or for the "Total US"
def calculate_index(df, fiscal_year, quarters, column, geographies=None):
    df_filtered = df[(df['FISCAL YEAR'] == fiscal_year) & (df['Quarter'].isin(quarters))]
    if geographies:
        df_filtered = df_filtered[df_filtered['GEOGRAPHY'].isin(geographies)]
    grouped = df_filtered.groupby('GEOGRAPHY')[column].sum() / df_filtered.groupby('GEOGRAPHY')['total value'].sum()
    return grouped

# Function to calculate Total US index
def calculate_total_us_index(df, fiscal_year, quarters, column):
    return (df[(df['FISCAL YEAR'] == fiscal_year) & (df['Quarter'].isin(quarters))][column].sum() / 
            df[(df['FISCAL YEAR'] == fiscal_year) & (df['Quarter'].isin(quarters))]['total value'].sum())

# Function to get top states based on total value
def get_top_states(df, current_year, quarters):
    df_2024 = df[(df['FISCAL YEAR'] == current_year) & (df['Quarter'].isin(quarters))]
    top_states = df_2024.groupby('GEOGRAPHY')['total value'].sum().nlargest(10).index.tolist()
    return top_states

# Function to calculate all indexes
def calculate_indexes(df,precovid_year,current_year,quarters, geographies_to_consider):
    # Calculate indexes for 2019 and 2024 for top states
    index_2019_top = calculate_index(df, precovid_year, quarters, 'On Prem Value AP2', geographies_to_consider)
    index_2024_top = calculate_index(df, current_year, quarters, 'On Prem Value AP2', geographies_to_consider)

    # Calculate "Total US" separately for all states using the new function
    index_2019_us = calculate_total_us_index(df, precovid_year, quarters, 'On Prem Value AP2')
    index_2024_us = calculate_total_us_index(df, current_year, quarters, 'On Prem Value AP2')

    # Calculate all_index and multiply by 100
    all_index_top = ((index_2024_top / index_2019_top) * 100).reset_index()
    all_index_top.columns = ['GEOGRAPHY', 'all_index']

    # Add "Total US" to all_index
    all_index_total_us = pd.DataFrame([{
        'GEOGRAPHY': 'Total US',
        'all_index': (index_2024_us / index_2019_us) * 100
    }])
    all_index = pd.concat([all_index_top, all_index_total_us], ignore_index=True)

    # Repeat for PERNOD RICARD
    df_pernod = df[df['MANUFACTURER_SUPPLIER'] == 'PERNOD RICARD']
    index_2019_pr_top = calculate_index(df_pernod, precovid_year, quarters, 'On Prem Value AP2', geographies_to_consider)
    index_2024_pr_top = calculate_index(df_pernod, current_year, quarters, 'On Prem Value AP2', geographies_to_consider)

    index_2019_pr_us = calculate_total_us_index(df_pernod, precovid_year, quarters, 'On Prem Value AP2')
    index_2024_pr_us = calculate_total_us_index(df_pernod, current_year, quarters, 'On Prem Value AP2')

    prusa_index_top = ((index_2024_pr_top / index_2019_pr_top) * 100).reset_index()
    prusa_index_top.columns = ['GEOGRAPHY', 'prusa_index']

    # Add "Total US" to prusa_index
    prusa_index_total_us = pd.DataFrame([{
        'GEOGRAPHY': 'Total US',
        'prusa_index': (index_2024_pr_us / index_2019_pr_us) * 100
    }])
    prusa_index = pd.concat([prusa_index_top, prusa_index_total_us], ignore_index=True)

    # Merge results
    final_df = pd.merge(all_index, prusa_index, on='GEOGRAPHY', how='outer')

    # Enforce the order of geographies in the output
    geography_order = geographies_to_consider + ['Total US']  # Add "Total US" at the end
    final_df['GEOGRAPHY'] = pd.Categorical(final_df['GEOGRAPHY'], categories=geography_order, ordered=True)
    final_df = final_df.sort_values(by='GEOGRAPHY')

    return final_df, all_index, prusa_index

# Function to calculate growth drivers and decliners
def calculate_growth(df,current_year, prusa_index, all_index, output_df):
    # Filter the data for PERNOD RICARD supplier
    df_pernod = df[df['MANUFACTURER_SUPPLIER'] == 'PERNOD RICARD']

    # Filter the data for current and previous fiscal year
    df_pernod_cleaned = df_pernod[(df_pernod['FISCAL YEAR'] == current_year) | (df_pernod['FISCAL YEAR'] == current_year - 1)]

    # Pivot the data to create two columns: one for current year and one for previous year
    df_pivot = df_pernod_cleaned.pivot_table(index=['GEOGRAPHY', 'New Brand'], columns='FISCAL YEAR', values='On Prem Value AP2', aggfunc='sum')

    # Ensure both the current year and previous year are present
    df_pivot = df_pivot.dropna(subset=[current_year, current_year - 1])

    # Create a new 'Jump' column by calculating the difference between the current and previous years
    df_pivot['Jump'] = df_pivot[current_year] - df_pivot[current_year - 1]

    # Reset the index to bring 'GEOGRAPHY' and 'New Brand' back as columns
    df_pivot = df_pivot.reset_index()

    # Remove zeroes and blanks from the 'On Prem Value AP2' columns and drop rows where 'Jump' is NaN
    df_pivot = df_pivot[(df_pivot[current_year] != 0) & 
                        (df_pivot[current_year].notnull()) & 
                        (df_pivot[current_year - 1] != 0) &
                        (df_pivot[current_year - 1].notnull()) & 
                        (df_pivot['Jump'].notnull())]

    # Create empty dataframes for storing the results
    growth_decliners = pd.DataFrame(columns=['GEOGRAPHY', 'New Brand', 'Jump', 'Contribution'])
    growth_drivers = pd.DataFrame(columns=['GEOGRAPHY', 'New Brand', 'Jump', 'Contribution'])

    # Loop through each geography (state) in the output_df, excluding 'Total US'
    for geography in output_df.columns:
        if geography == 'Total US':  # Skip 'Total US'
            continue

        # Ensure the geography exists in prusa_index and all_index
        if geography in prusa_index['GEOGRAPHY'].values and geography in all_index['GEOGRAPHY'].values:
            # Compare prusa_index with market_index for the geography
            prusa_value = prusa_index[prusa_index['GEOGRAPHY'] == geography].iloc[0]['prusa_index']
            market_value = all_index[all_index['GEOGRAPHY'] == geography].iloc[0]['all_index']

            # Get the relevant data for this geography
            df_geography = df_pivot[df_pivot['GEOGRAPHY'] == geography]

            if prusa_value < market_value:  # Growth Decliners
                # Filter for negative jumps only
                df_geography_negative = df_geography[df_geography['Jump'] < 0]

                # Calculate total negative Jump for the geography
                total_negative_jump = df_geography_negative['Jump'].sum()

                if total_negative_jump != 0:  # Prevent division by zero
                    # Calculate Contribution and sort by Contribution
                    df_geography_negative['Contribution'] = (df_geography_negative['Jump'] / total_negative_jump) * 100
                    top_3_brands = df_geography_negative.sort_values(by='Contribution', ascending=False).head(3)

                    # Append the top 3 brands to the growth_decliners dataframe
                    growth_decliners = pd.concat([growth_decliners, pd.DataFrame({
                        'GEOGRAPHY': [geography] * len(top_3_brands),
                        'New Brand': top_3_brands['New Brand'].values,
                        'Jump': top_3_brands['Jump'].values,
                        'Contribution': top_3_brands['Contribution'].values
                    })], ignore_index=True)

            elif prusa_value > market_value:  # Growth Drivers
                # Filter for positive jumps only
                df_geography_positive = df_geography[df_geography['Jump'] > 0]

                # Calculate total positive Jump for the geography
                total_positive_jump = df_geography_positive['Jump'].sum()

                if total_positive_jump != 0:  # Prevent division by zero
                    # Calculate Contribution and sort by Contribution
                    df_geography_positive['Contribution'] = (df_geography_positive['Jump'] / total_positive_jump) * 100
                    top_3_brands = df_geography_positive.sort_values(by='Contribution', ascending=False).head(3)

                    # Append the top 3 brands to the growth_drivers dataframe
                    growth_drivers = pd.concat([growth_drivers, pd.DataFrame({
                        'GEOGRAPHY': [geography] * len(top_3_brands),
                        'New Brand': top_3_brands['New Brand'].values,
                        'Jump': top_3_brands['Jump'].values,
                        'Contribution': top_3_brands['Contribution'].values
                    })], ignore_index=True)

    return growth_decliners, growth_drivers

# Function to transform the output
def transform_output(final_df):
    # Create a DataFrame where each geography is a column
    geographies = final_df['GEOGRAPHY'].values  # Extract all geographies
    market_row = final_df['all_index'].values  # Get all_index values for the "Market" row
    prusa_row = final_df['prusa_index'].values  # Get prusa_index values for the "PRUSA" row

    # Construct the DataFrame in the desired format
    output_df = pd.DataFrame([market_row, prusa_row], columns=geographies, index=['Market', 'PRUSA'])

    # Add 'Category' as the first column
    output_df.insert(0, 'Category', output_df.index)

    # Ensure "Total US" is the second column
    columns_order = ['Category', 'Total US'] + [col for col in output_df.columns if col not in ['Category', 'Total US']]
    output_df = output_df[columns_order]

    return output_df

# Main function - orchestrates the workflow
def Slide19(df,precovid_year,current_year,quarters):
    # Step 1: Get top states
    top_states = get_top_states(df, current_year, quarters)
    
    # Step 2: Calculate the indexes
    final_df, all_index, prusa_index = calculate_indexes(df,precovid_year,current_year,quarters, top_states)
    
    # Step 3: Transform the output data
    output_df = transform_output(final_df)

    growth_decliners, growth_drivers = calculate_growth(df,current_year, prusa_index, all_index, output_df)
    
    #New sheet for header & subheader
    header_text = "On-Premise Split by State – PRUSA vs Market" 
    subheader_text = "FY24 share indexed to FY19 baseline, top 10 states by value"

    # Step 4: Export to Excel
    output_path = r"Excel_Templates\Slide19\Slide19.xlsx"
    with pd.ExcelWriter(output_path) as writer:
        output_df.to_excel(writer, sheet_name='Chart 1', index=False)
        growth_decliners.to_excel(writer, sheet_name='growth_decliners', index=False)
        growth_drivers.to_excel(writer, sheet_name='growth_drivers', index=False)
        pd.DataFrame({
            "HEADER_TEXT": [header_text],
            "SUBHEADER_TEXT": [subheader_text]
        }).to_excel(writer, sheet_name='Headers', index=False)

    # print(output_df)
    # print(growth_decliners)
    # print(growth_drivers)

    print("Sheets exported successfully!")


# Declare constants globally
# precovid_year = 2019
# current_year = 2024
# quarters = [1, 2, 3, 4]

# df=pd.read_csv(r"C:\Users\danish.shaik.lv\Documents\PRUSA FY24 H2\Insights Deck Automation\FY18-FY24 H2 Sellout.csv")
# Slide19(df,precovid_year,current_year,quarters)
