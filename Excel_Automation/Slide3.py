import pandas as pd
import numpy as np

def calculate_filtered_volume_value_growth(df, year_current, year_previous, supplier_list, output_path):
    """
    Calculate volume and value growth for specific suppliers.

    Parameters:
    - df: Input DataFrame with data for fiscal years.
    - year_current: Current fiscal year (e.g., FY24).
    - year_previous: Previous fiscal year (e.g., FY23).
    - supplier_list: List of suppliers to include in the output.
    - output_path: Path to save the output Excel file.

    Returns:
    - None
    """
    # Calculate Total Volume and Total Value
    # df['Total Volume'] = df['Sellout on 12-04'] + df['Sellout off 12-04']
    # df['Total Value'] = df['On Prem Value AP2'] + df['Off Prem Value AP2']
    
    # Filter data for the specified fiscal years
    df_current = df[df['FISCAL YEAR'] == year_current]
    df_previous = df[df['FISCAL YEAR'] == year_previous]
    
    # Group by MANUFACTURER_SUPPLIER and calculate sums for current and previous years
    grouped_current = df_current.groupby('MANUFACTURER_SUPPLIER')[['TOTAL VOLUME', 'total value']].sum()
    grouped_previous = df_previous.groupby('MANUFACTURER_SUPPLIER')[['TOTAL VOLUME', 'total value']].sum()
    
    # Combine the current and previous year data
    combined = pd.merge(grouped_current, grouped_previous, 
                        left_index=True, 
                        right_index=True, 
                        suffixes=('_current', '_previous'))
    
    # Calculate growth percentages
    combined['Volume Growth'] = ((combined['TOTAL VOLUME_current'] / combined['TOTAL VOLUME_previous']) - 1) * 100
    combined['Value Growth'] = ((combined['total value_current'] / combined['total value_previous']) - 1) * 100
    
    # Filter for the specified suppliers
    filtered_combined = combined.loc[supplier_list]
    
    # Add a "Total US" row for the overall growth
    total_us = pd.DataFrame(filtered_combined[['Volume Growth', 'Value Growth']].mean()).T
    total_us.index = ['Total US']
    
    # Append the "Total US" row to the filtered data
    final_output = pd.concat([total_us, filtered_combined[['Volume Growth', 'Value Growth']]])
    
    # Reset index for the pivot operation
    final_output.reset_index(inplace=True)
    final_output.rename(columns={'index': 'Supplier'}, inplace=True)
    
    # Pivot the table to make rows as columns and vice versa
    pivoted_output = final_output.set_index('Supplier').T
    
    # Add headers to distinguish between growth types
    pivoted_output.index.name = "Category"
    # pivoted_output.reset_index(inplace=True)
    
    
    return pivoted_output


def calculate_supplier_value_growth_premise_type(df, year_current, year_previous, supplier_list, output_path):
    # Filter for the specified fiscal years
    df_current = df[df['FISCAL YEAR'] == year_current]
    df_previous = df[df['FISCAL YEAR'] == year_previous]
    
    # Calculate sums grouped by supplier for premise types
    current_grouped = df_current.groupby('MANUFACTURER_SUPPLIER')[['Off Prem Value AP2', 'On Prem Value AP2', 'total value']].sum()
    previous_grouped = df_previous.groupby('MANUFACTURER_SUPPLIER')[['Off Prem Value AP2', 'On Prem Value AP2', 'total value']].sum()
    
    # Merge the current and previous year data
    combined = pd.merge(
        current_grouped, 
        previous_grouped, 
        left_index=True, 
        right_index=True, 
        suffixes=('_current', '_previous')
    )
    
    # Calculate value growth by premise type
    combined['$ Off'] = ((combined['Off Prem Value AP2_current'] / combined['Off Prem Value AP2_previous']) - 1) * 100
    combined['$ On'] = ((combined['On Prem Value AP2_current'] / combined['On Prem Value AP2_previous']) - 1) * 100
    
    # Calculate $ Share and Points Change
    combined['$ Share'] = (combined['total value_current'] / combined['total value_current'].sum()) * 100
    combined['Pt Chg'] = combined['$ Share'] - (combined['total value_previous'] / combined['total value_previous'].sum()) * 100
    
    # Filter for the specified suppliers
    filtered_combined = combined.loc[supplier_list, ['$ Off', '$ On', '$ Share', 'Pt Chg']]
    
    
    # Add a "Total US" row for overall values
    total_us = pd.DataFrame(filtered_combined.mean()).T
    total_us.index = ['Total US']
    
    # Append the "Total US" row to the filtered data
    final_output = pd.concat([total_us, filtered_combined])
    final_output[['$ Off', '$ On', '$ Share', 'Pt Chg']] = final_output[['$ Off', '$ On', '$ Share', 'Pt Chg']].round(2)

    
    # Reset index for pivoting
    final_output.reset_index(inplace=True)
    final_output.rename(columns={'index': 'Supplier'}, inplace=True)

    
    # Pivot the table to make rows as columns and vice versa
    # pivoted_output = final_output.set_index('Supplier').T
    
    # # Add headers to distinguish growth metrics
    # pivoted_output.index.name = "Metric Type"
    # pivoted_output.reset_index(inplace=True)
    
    return final_output

def top_growth_contributors(df, current_year, prev_year,supplier_list):
    """
    Identify top growth contributor brands by category based on growth in On Prem Value AP2.
    
    Parameters:
    df (DataFrame): Input DataFrame with columns 'FISCAL YEAR', 'CATEGORY', 'BRAND', and 'On Prem Value AP2'.
    current_year (int): The current fiscal year.
    prev_year (int): The previous fiscal year.
    
    Returns:
    DataFrame: A DataFrame showing top growth contributor brands by category.
    """
    # Filter data for the current year and previous year
    df_current = df[df['FISCAL YEAR'] == current_year]
    df_previous = df[df['FISCAL YEAR'] == prev_year]

    # Group by CATEGORY and BRAND to calculate total On-Prem Value AP2 for both years
    current_year_values = (
        df_current.groupby(['MANUFACTURER_SUPPLIER', 'New Brand'])['total value']
        .sum()
        .reset_index()
        .rename(columns={'total value': 'Current Year Value'})
    )
    previous_year_values = (
        df_previous.groupby(['MANUFACTURER_SUPPLIER', 'New Brand'])['total value']
        .sum()
        .reset_index()
        .rename(columns={'total value': 'Previous Year Value'})
    )

    # Merge the current and previous year data on CATEGORY and BRAND
    growth_df = pd.merge(
        current_year_values,
        previous_year_values,
        on=['MANUFACTURER_SUPPLIER', 'New Brand'],
        how='left'
    )

    # Fill missing previous year values with 0 (e.g., for new brands)
    growth_df['Previous Year Value'] = growth_df['Previous Year Value'].fillna(0)

    # Calculate growth as the difference and percentage change
    growth_df['Growth Value'] = growth_df['Current Year Value'] - growth_df['Previous Year Value']
    growth_df['Growth %'] = (growth_df['Growth Value'] / growth_df['Previous Year Value'].replace(0, np.nan)) * 100
    growth_df['Growth %'] = growth_df['Growth %'].fillna(0)  # Replace NaN with 0 for percentage growth

    # Sort the data within each category by Growth Value (descending)
    growth_df = growth_df.sort_values(by=['MANUFACTURER_SUPPLIER', 'Growth Value'], ascending=[True, False])

    # Keep only the top contributor (per category)
    top_growth_contributors = growth_df.groupby('MANUFACTURER_SUPPLIER').head(2).reset_index(drop=True)

    # Filter by the supplier list, if provided
    if supplier_list is not None:
        growth_df = growth_df[growth_df['MANUFACTURER_SUPPLIER'].isin(supplier_list)]

    # Get top contributors for each manufacturer
    top_growth_contributors = growth_df.groupby('MANUFACTURER_SUPPLIER').head(2).reset_index(drop=True)

    return top_growth_contributors

def Slide3(df,current_year):
    output_file = r"Insights_Deck_Automation\Excel_Templates\Slide3\Slide3.xlsx"
    prev_year = current_year-1

    supplier_list = [
    "DIAGEO", "SAZERAC", "BACARDI", "BEAM SUNTORY", "PERNOD RICARD", 
    "BROWN-FORMAN", "MOET & HENNESSY", "PROXIMO", "FIFTH GENERATION", 
    "E&J GALLO", "REMY COINTREAU", "CONSTELLATION"
]

    volume_value_growth = calculate_filtered_volume_value_growth(
        df, 
        current_year, 
        prev_year, 
        supplier_list=supplier_list, 
        output_path=output_file
    )
    
    value_growth_premise = calculate_supplier_value_growth_premise_type(
        df, 
        current_year, 
        prev_year, 
        supplier_list=supplier_list, 
        output_path=output_file
    )
    
    growth_contributers= top_growth_contributors(df, current_year, prev_year,supplier_list=supplier_list)
    
    # Save the output to an Excel file with two sheets
    output_path = r"Insights_Deck_Automation\Excel_Templates\Slide3\Slide3.xlsx"
    with pd.ExcelWriter(output_path) as writer:
        volume_value_growth.to_excel(writer, sheet_name='Chart 1')
        value_growth_premise.to_excel(writer, sheet_name='Table 1')
        growth_contributers.to_excel(writer, sheet_name='Growth brands')
    
    # Display final result
    print("Excel file with On-Prem Share and On-Prem Share Return Index has been saved.")

# Usage example
# file_path = "C:\\Users\\divyashish.s.lv\\Downloads\\FY18-FY24 H2 Sellout.csv"


# current_year=2024, 
# prev_year=2023,

# df = pd.read_csv(file_path)
# df = pd.read_csv(r"Insights_Deck_Automation\Sellout_files\Aggregated_sellout.csv")
# Slide3(df,supplier_list,current_year,prev_year)
