import pandas as pd
import numpy as np

def calculate_category_value_growth(df,year1, year2,categories):
  
    # Filter data for the relevant years and categories
    try:
        df['New Category'] = df['New Category'].replace({'REPOSADO': 'TEQUILA', 'BLANCO': 'TEQUILA', 'ANEJO + OTHERS': 'TEQUILA'})
        df['New Category'] = df['New Category'].replace({'WHISKEY AMERICAN': 'NA WHISKEY', 'WHISKEY CANADIAN': 'NA WHISKEY'})
        df_filtered = df[(df['FISCAL YEAR'].isin([year1, year2])) & (df['New Category'].isin(categories))]
    except KeyError as e:
        raise ValueError(f"Missing column: {e}")

    # Check if the filtered DataFrame is not empty
    if df_filtered.empty:
        raise ValueError("No data found for the given years and categories")

    
    # Group by year and category, and calculate the sum of 'On Prem Value AP2'
    df_grouped = df_filtered.groupby(['FISCAL YEAR', 'New Category'])['total value'].sum().reset_index()

    # Pivot the DataFrame to have years as columns
    df_pivoted = df_grouped.pivot_table(index='New Category', columns='FISCAL YEAR', values='total value')

    # Calculate the value growth
    df_pivoted['Value Growth'] = ((df_pivoted[year2] / df_pivoted[year1]) - 1) * 100

    # Create a new DataFrame for the output
    df_output = pd.DataFrame(index=['Total Market', 'PRUSA'], columns=categories)

    # Calculate the total market value growth
    for category in categories:
        if category in df_pivoted.index:
            df_output.loc['Total Market', category] = df_pivoted.loc[category, 'Value Growth']
        else:
            df_output.loc['Total Market', category] = np.nan

    # Calculate the PRUSA value growth
    prusa_data = df_filtered[df_filtered['MANUFACTURER_SUPPLIER'] == 'PERNOD RICARD']
    prusa_grouped = prusa_data.groupby(['FISCAL YEAR', 'New Category'])['total value'].sum().reset_index()
    prusa_pivoted = prusa_grouped.pivot_table(index='New Category', columns='FISCAL YEAR', values='total value')
    prusa_pivoted['Value Growth'] = ((prusa_pivoted[year2] / prusa_pivoted[year1]) - 1) * 100
    for category in categories:
        if category in prusa_pivoted.index:
            df_output.loc['PRUSA', category] = prusa_pivoted.loc[category, 'Value Growth']
        else:
            df_output.loc['PRUSA', category] = np.nan

    return df_output

def calculate_price_mix(df, year,quarters,categories,supplier_name="PERNOD RICARD"):
    # Initialize the result dictionary for Total Market and Supplier
    price_mix_result = {"Total Market": {}, supplier_name: {}}

    # Filter data for the specified year and quarters
    df['New Category'] = df['New Category'].replace({'REPOSADO': 'TEQUILA', 'BLANCO': 'TEQUILA', 'ANEJO + OTHERS': 'TEQUILA'})
    df['New Category'] = df['New Category'].replace({'WHISKEY AMERICAN': 'NA WHISKEY', 'WHISKEY CANADIAN': 'NA WHISKEY'})
    df_filtered = df[df['Quarter'].isin(quarters)]

    # # Get all categories
    # categories = ['TOTAL SPIRITS', 'NA WHISKEY', 'VODKA', 'TEQUILA', 'CORDIALS', 'COGNAC', 'RUM', 'GIN', 'WHISKEY IRISH', 'BLENDED SCOTCH', 'SINGLE MALT SCOTCH', 'RTD', 'RTS', 'MEZCAL']


    # Calculate price mix for Total Market
    for category in categories:
        # Filter data for the category
        df_category = df_filtered[df_filtered['New Category'] == category]

        # Calculate Total Market value growth rate
        value_2024 = df_category[df_category['FISCAL YEAR'] == year]['total value'].sum()
        value_2023 = df_category[df_category['FISCAL YEAR'] == (year - 1)]['total value'].sum()
        value_growth_rate = (value_2024 - value_2023) / value_2023 if value_2023 > 0 else None

        # Calculate Total Market volume growth rate
        volume_2024 = df_category[df_category['FISCAL YEAR'] == year]['TOTAL VOLUME'].sum()
        volume_2023 = df_category[df_category['FISCAL YEAR'] == (year - 1)]['TOTAL VOLUME'].sum()
        volume_growth_rate = (volume_2024 - volume_2023) / volume_2023 if volume_2023 > 0 else None
        

        # Calculate Total Market price mix
        if value_growth_rate is not None and volume_growth_rate is not None and volume_growth_rate != 0:
            price_mix = value_growth_rate / volume_growth_rate
        else:
            price_mix = None

        # Store the result for Total Market
        price_mix_result["Total Market"][category] = price_mix

    # Calculate price mix for the specified supplier
    for category in categories:
        # Filter data for the category and supplier
        df_category_supplier = df_filtered[
            (df_filtered['New Category'] == category) &
            (df_filtered['MANUFACTURER_SUPPLIER'] == supplier_name)
        ]

        # Calculate supplier value growth rate
        value_2024 = df_category_supplier[df_category_supplier['FISCAL YEAR'] == year]['total value'].sum()
        value_2023 = df_category_supplier[df_category_supplier['FISCAL YEAR'] == (year - 1)]['total value'].sum()
        value_growth_rate = ((value_2024 / value_2023)-1 ) * 100 if value_2023 > 0 else None

        # Calculate supplier volume growth rate
        volume_2024 = df_category_supplier[df_category_supplier['FISCAL YEAR'] == year]['TOTAL VOLUME'].sum()
        volume_2023 = df_category_supplier[df_category_supplier['FISCAL YEAR'] == (year - 1)]['TOTAL VOLUME'].sum()
        volume_growth_rate = ((volume_2024 / volume_2023)-1 ) * 100 if volume_2023 > 0 else None

        # Calculate supplier price mix
        if value_growth_rate is not None and volume_growth_rate is not None and volume_growth_rate != 0:
            price_mix = value_growth_rate / volume_growth_rate
        else:
            price_mix = None

        # Store the result for the supplier
        price_mix_result[supplier_name][category] = price_mix

    # Create the output DataFrame
    output = pd.DataFrame(columns=["Category"] + list(categories))

    # Add row for Total Market
    total_market_row = ["Total Market"]
    for category in categories:
        value = price_mix_result["Total Market"].get(category, "N/A")
        total_market_row.append(round(value, 2) if isinstance(value, (int, float)) else value)
    output.loc[len(output)] = total_market_row

    # Add row for Supplier
    supplier_row = [supplier_name]
    for category in categories:
        value = price_mix_result[supplier_name].get(category, "N/A")
        supplier_row.append(round(value, 2) if isinstance(value, (int, float)) else value)
    output.loc[len(output)] = supplier_row

    # Pivot the table to make rows as columns and vice versa
    pivoted_output = output.set_index('Category').T
    
    # Add headers to distinguish growth metrics
    pivoted_output.index.name = "Metric Type"
    pivoted_output.reset_index(inplace=True)

    # Return the resulting DataFrame
    return pivoted_output

def top_growth_contributors(df, current_year, prev_year):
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
        df_current.groupby(['New Category', 'New Brand'])['total value']
        .sum()
        .reset_index()
        .rename(columns={'total value': 'Current Year Value'})
    )
    previous_year_values = (
        df_previous.groupby(['New Category', 'New Brand'])['total value']
        .sum()
        .reset_index()
        .rename(columns={'total value': 'Previous Year Value'})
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
    top_growth_contributors = growth_df.groupby('New Category').head(2).reset_index(drop=True)

    # Return the DataFrame
    return top_growth_contributors


# Load the dataset and process it
def Slide4(df, year2,categories,quarter):
    # categories = ['TOTAL SPIRITS', 'NA WHISKEY', 'VODKA', 'TEQUILA', 'CORDIALS', 'COGNAC', 'RUM', 'GIN', 'WHISKEY IRISH', 'BLENDED SCOTCH', 'SINGLE MALT SCOTCH', 'RTD', 'RTS', 'MEZCAL']
    
    # quarter = [1,2,3,4]
    year1= year2-1
    total_dollor_chg = calculate_category_value_growth(df, year1, year2,categories)
    total_growth_index = calculate_price_mix(df, year2, quarter,categories)
    growth_contributers= top_growth_contributors(df, year2, year1)
    
    # Save the output to an Excel file with two sheets
    output_path =r"Insights_Deck_Automation\Excel_Templates\Slide4\Slide4.xlsx"
    with pd.ExcelWriter(output_path) as writer:
        total_dollor_chg.to_excel(writer, sheet_name='Chart 1')
        total_growth_index.to_excel(writer, sheet_name='Table 1')
        growth_contributers.to_excel(writer, sheet_name='Growth brands')
    
    # Display final result
    print("Excel file with On-Prem Share and On-Prem Share Return Index has been saved.")


# file_path = "C:\\Users\\divyashish.s.lv\\Downloads\\FY18-FY24 H2 Sellout.csv"
# df = pd.read_csv(file_path)
df = pd.read_csv(r"Insights_Deck_Automation\Sellout_files\Aggregated_sellout.csv")
year1=2023
year2=2024
  # Define the categories to filter

Slide4(df,year2)

# df = pd.read_csv(file_path)

