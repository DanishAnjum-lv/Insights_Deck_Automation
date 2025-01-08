import pandas as pd

def calculate_dollar_change(df, year1, year2,categories):


    # Define the categories to display
    
    # categories = [
    #     'WHISKEY IRISH', 'VODKA', 'RUM', 'CORDIALS', 'SINGLE MALT SCOTCH', 'GIN', 'TEQUILA', 
    #     'NA WHISKEY', 'BLENDED SCOTCH', 'COGNAC', 'RTD', 'SPIRITS A/O'
    # ]
    states = (df.groupby('GEOGRAPHY')['total value'].sum().nlargest(10).index.tolist())
    # states = ['TX', 'FL', 'NY', 'PA', 'CA', 'CO', 'NJ', 'GA', 'IL', 'MI']

    # Filter data for the relevant categories and years
    try:
        df['New Category'] = df['New Category'].replace({'WHISKEY AMERICAN': 'NA WHISKEY', 'WHISKEY CANADIAN': 'NA WHISKEY'})
        df['New Category'] = df['New Category'].replace({ 'MEZCAL': 'TEQUILA','REPOSADO': 'TEQUILA', 'BLANCO': 'TEQUILA', 'ANEJO + OTHERS': 'TEQUILA'})
        df_filtered = df[(df['FISCAL YEAR'].isin([year1, year2])) & (df['New Category'].isin(categories))  & (df['GEOGRAPHY'].isin(states))]
        
    except KeyError as e:
        raise ValueError(f"Missing column: {e}")

    # Check if the filtered DataFrame is not empty
    if df_filtered.empty:
        raise ValueError("No data found for the given years and categories")

    # Group by category, state, and year, and calculate the sum of 'On Prem Value AP2'
    df_grouped = df_filtered.groupby(['New Category', 'GEOGRAPHY', 'FISCAL YEAR'])['total value'].sum().reset_index()

    # Pivot the DataFrame to have categories and states as columns
    df_pivoted = df_grouped.pivot_table(index=['New Category', 'GEOGRAPHY'], columns='FISCAL YEAR', values='total value')

    # Calculate the $ change
    df_pivoted['$ Change'] = df_pivoted[year2] - df_pivoted[year1]

    # Unpivot the DataFrame to have a single row for each category and state
    df_unpivoted = df_pivoted.reset_index().melt(id_vars=['New Category', 'GEOGRAPHY'], value_vars=['$ Change'])

    # Pivot the DataFrame again to have categories as rows and states as columns
    df_result = df_unpivoted.pivot_table(index='New Category', columns='GEOGRAPHY', values='value')

    # Round the output values to millions
    df_result = df_result.applymap(lambda x: round(x / 1e6, 2) if x >= 0 else round(x / 1e6, 2))


    return df_result

def calculate_growth_index(df: pd.DataFrame, year1: int, year2: int) -> pd.DataFrame:
    """
    Calculate the $M Sales Chg, % Growth, and Growth Index vs Total US.

    Args:
    - df (pd.DataFrame): The input DataFrame containing liquor sales data.
    - year1 (int): The first year for which the growth index needs to be calculated.
    - year2 (int): The second year for which the growth index needs to be calculated.

    Returns:
    - pd.DataFrame: A DataFrame containing the $M Sales Chg, % Growth, and Growth Index vs Total US.
    """

    # Define the states to filter
    # states = ['TX', 'FL', 'NY', 'PA', 'CA', 'CO', 'NJ', 'GA', 'IL', 'MI']
    states = (df.groupby('GEOGRAPHY')['total value'].sum().nlargest(10).index.tolist())

    # Filter data for the relevant years and states
    try:
        df_filtered = df[(df['FISCAL YEAR'].isin([year1, year2])) & (df['GEOGRAPHY'].isin(states))]
    except KeyError as e:
        raise ValueError(f"Missing column: {e}")

    # Check if the filtered DataFrame is not empty
    if df_filtered.empty:
        raise ValueError("No data found for the given years and states")

    # Group by year and state, and calculate the sum of 'On Prem Value AP2'
    df_grouped = df_filtered.groupby(['FISCAL YEAR', 'GEOGRAPHY'])['total value'].sum().reset_index()

    # Pivot the DataFrame to have years as columns
    df_pivoted = df_grouped.pivot_table(index='GEOGRAPHY', columns='FISCAL YEAR', values='total value')
    

    # Calculate the $M Sales Chg
    df_pivoted['$M Sales Chg'] = (df_pivoted[year2] - df_pivoted[year1]) / 1e6

    # Calculate the % Growth
    df_pivoted['% Growth'] = ((df_pivoted[year2]  / df_pivoted[year1])-1) * 100

    # Calculate the total US sales for each year
    total_us_sales_year1 = df_pivoted[year1].sum()
    total_us_sales_year2 = df_pivoted[year2].sum()
    # print(total_us_sales_year1)
    # print(total_us_sales_year2)

    # Calculate the total US growth rate
    total_us_growth_rate = ((total_us_sales_year2  / total_us_sales_year1) -1)* 100
    # print(total_us_growth_rate)

    # Calculate the Growth Index vs Total US
    df_pivoted['Growth Index vs Total US'] = (df_pivoted['% Growth'] / total_us_growth_rate) * 100 

    # Round the output values to millions
    # df_pivoted['$M Sales Chg'] = df_pivoted['$M Sales Chg'] / 1e6

    # Round all numerical values to 1 decimal place
    df_pivoted = df_pivoted.round(1)

    # Select the required columns
    df_result = df_pivoted[['$M Sales Chg', '% Growth', 'Growth Index vs Total US']]

    return df_result

# Load the dataset and process it
# file_path = "C:\\Users\\divyashish.s.lv\\Downloads\\FY18-FY24 H2 Sellout.csv"
# # file_path = "C:\\Users\\divyashish.s.lv\\Downloads\\FY2018-2024sellout new check.csv"
# df = pd.read_csv(file_path)
# year1=2023
# year2=2024
# total_dollor_chg = calculate_dollar_change(df,2023,2024)
# total_growth_index = calculate_growth_index(df,2023,2024)

# # Save the output to an Excel file with two sheets
# output_path = "C:\\Users\\divyashish.s.lv\\Downloads\\Slide 15.xlsx"
# with pd.ExcelWriter(output_path) as writer:
#     total_dollor_chg.to_excel(writer, sheet_name='Chart 1')
#     total_growth_index.to_excel(writer, sheet_name='Table 1')

# # Display final result
# print("Excel file with On-Prem Share and On-Prem Share Return Index has been saved.")

def Slide15(df,year2,categories):
    year1=year2-1
    total_dollor_chg = calculate_dollar_change(df,year1,year2,categories)
    total_growth_index = calculate_growth_index(df,year1,year2)
    
    # Save the output to an Excel file with two sheets
    output_path = r"Insights_Deck_Automation\Excel_Templates\Slide15\Slide15.xlsx"
    with pd.ExcelWriter(output_path) as writer:
        total_dollor_chg.to_excel(writer, sheet_name='Chart 1')
        total_growth_index.to_excel(writer, sheet_name='Table 1')
    
    # Display final result
    print("Excel file with On-Prem Share and On-Prem Share Return Index has been saved.")

# Load the dataset and process it
# file_path = "C:\\Users\\divyashish.s.lv\\Downloads\\FY18-FY24 H2 Sellout.csv"
# file_path = "C:\\Users\\divyashish.s.lv\\Downloads\\FY2018-2024sellout new check.csv"
# df = pd.read_csv(file_path)
year1=2023
year2=2024
df = pd.read_csv(r"Insights_Deck_Automation\Sellout_files\FY18-FY24 H2 Sellout.csv")
Slide15(df,year2)