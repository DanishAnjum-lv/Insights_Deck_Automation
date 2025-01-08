import pandas as pd


def calculate_on_prem_gap_to_market(df, year_current_1, year_previous_1, year_current_2, year_previous_2,categories,supplier_name="PERNOD RICARD"):
    # # Categories to display
    # categories = ['SINGLE MALT SCOTCH', 'VODKA', 'RUM', 
    #               'CORDIALS', 'GIN', 'BLENDED SCOTCH', 'WHISKEY IRISH', 
    #               'COGNAC', 'NA Whiskey', 'RTD', 'MEZCAL','TEQUILA']
    
    # Filter data for the relevant years for both calculations
    df_current_1 = df[df['Calendar Year'] == year_current_1]
    df_previous_1 = df[df['Calendar Year'] == year_previous_1]
    
    df_current_2 = df[df['Calendar Year'] == year_current_2]
    df_previous_2 = df[df['Calendar Year'] == year_previous_2]

    # Replace 'WHISKEY AMERICAN' and 'WHISKEY CANADIAN' into 'NA Whiskey'
    df_current_1['New Category'] = df_current_1['New Category'].replace({'WHISKEY AMERICAN': 'NA WHISKEY', 'WHISKEY CANADIAN': 'NA WHISKEY'})
    df_previous_1['New Category'] = df_previous_1['New Category'].replace({'WHISKEY AMERICAN': 'NA WHISKEY', 'WHISKEY CANADIAN': 'NA WHISKEY'})
    
    df_current_2['New Category'] = df_current_2['New Category'].replace({'WHISKEY AMERICAN': 'NA WHISKEY', 'WHISKEY CANADIAN': 'NA WHISKEY'})
    df_previous_2['New Category'] = df_previous_2['New Category'].replace({'WHISKEY AMERICAN': 'NA WHISKEY', 'WHISKEY CANADIAN': 'NA WHISKEY'})

    df_current_1['New Category'] = df_current_1['New Category'].replace({ 'REPOSADO': 'TEQUILA', 'BLANCO': 'TEQUILA', 'ANEJO + OTHERS': 'TEQUILA'})
    df_previous_2['New Category'] = df_previous_2['New Category'].replace({ 'REPOSADO': 'TEQUILA', 'BLANCO': 'TEQUILA', 'ANEJO + OTHERS': 'TEQUILA'})

    df_current_1['New Category'] = df_current_1['New Category'].replace({ 'REPOSADO': 'TEQUILA', 'BLANCO': 'TEQUILA', 'ANEJO + OTHERS': 'TEQUILA'})
    df_previous_2['New Category'] = df_previous_2['New Category'].replace({ 'REPOSADO': 'TEQUILA', 'BLANCO': 'TEQUILA', 'ANEJO + OTHERS': 'TEQUILA'})
    
    

    # Filter data by categories
    df_current_1_filtered = df_current_1[
        df_current_1['New Category'].isin(categories) & 
        df_current_1['MANUFACTURER_SUPPLIER'].isin([supplier_name])  # Wrap the string in a list
    ]
    
    df_previous_1_filtered = df_previous_1[
        df_previous_1['New Category'].isin(categories) & 
        df_previous_1['MANUFACTURER_SUPPLIER'].isin([supplier_name])
    ]
    
    df_current_2_filtered = df_current_2[
        df_current_2['New Category'].isin(categories) & 
        df_current_2['MANUFACTURER_SUPPLIER'].isin([supplier_name])
    ]
    
    df_previous_2_filtered = df_previous_2[
        df_previous_2['New Category'].isin(categories) & 
        df_previous_2['MANUFACTURER_SUPPLIER'].isin([supplier_name])
    ]



    # Group by category and sum the 'On Prem Value AP2' for both years
    current_values_1 = df_current_1_filtered.groupby('New Category')['On Prem Value AP2'].sum().reset_index()
    previous_values_1 = df_previous_1_filtered.groupby('New Category')['On Prem Value AP2'].sum().reset_index()
    
    current_values_2 = df_current_2_filtered.groupby('New Category')['On Prem Value AP2'].sum().reset_index()
    previous_values_2 = df_previous_2_filtered.groupby('New Category')['On Prem Value AP2'].sum().reset_index()

    # Merge current and previous year data on category for both calculations
    merged_values_1 = pd.merge(current_values_1, previous_values_1, on='New Category', suffixes=('_CY23', '_CY22'))
    merged_values_2 = pd.merge(current_values_2, previous_values_2, on='New Category', suffixes=('_CY22', '_CY21'))

    # Calculate percentage growth for each category for both calculations
    merged_values_1['Category % Growth CY23'] = (merged_values_1['On Prem Value AP2_CY23'] / merged_values_1['On Prem Value AP2_CY22']) - 1
    merged_values_2['Category % Growth CY22'] = (merged_values_2['On Prem Value AP2_CY22'] / merged_values_2['On Prem Value AP2_CY21']) - 1


    # merged_values_1 = merged_values_1[merged_values_1['MANUFACTURER_SUPPLIER'].isin(supplier_name)]
    # merged_values_2 = merged_values_2[merged_values_2['MANUFACTURER_SUPPLIER'].isin(supplier_name)]

    # Calculate Total Market % Growth (market sum of all categories) for both calculations
    total_market_current_1 = df_current_1['On Prem Value AP2'].sum()
    total_market_previous_1 = df_previous_1['On Prem Value AP2'].sum()

    total_market_current_2 = df_current_2['On Prem Value AP2'].sum()
    total_market_previous_2 = df_previous_2['On Prem Value AP2'].sum()

    total_market_growth_1 = (total_market_current_1 / total_market_previous_1) - 1
    total_market_growth_2 = (total_market_current_2 / total_market_previous_2) - 1

    # Calculate Gap to Market for each category for both years (as percentage)
    merged_values_1['Gap to Market CY23'] = (merged_values_1['Category % Growth CY23'] - total_market_growth_1) * 100
    merged_values_2['Gap to Market CY22'] = (merged_values_2['Category % Growth CY22'] - total_market_growth_2) * 100


    # Filter and order categories for merged_values_1
    merged_values_1 = merged_values_1[merged_values_1['New Category'].isin(categories)]
    merged_values_1['New Category'] = pd.Categorical(merged_values_1['New Category'], categories=categories, ordered=True)
    merged_values_1.sort_values('New Category', inplace=True)

    # Filter and order categories for merged_values_2
    merged_values_2 = merged_values_2[merged_values_2['New Category'].isin(categories)]
    merged_values_2['New Category'] = pd.Categorical(merged_values_2['New Category'], categories=categories, ordered=True)
    merged_values_2.sort_values('New Category', inplace=True)

    # Reshape the output to have categories as columns
    result = merged_values_1.set_index('New Category').T

    # Add Total Spirits (Total Market % Growth) row for both years
    result.loc['Total Spirits CY23'] = [total_market_growth_1 * 100] * len(result.columns)
    result.loc['Total Spirits CY22'] = [total_market_growth_2 * 100] * len(result.columns)

    # Add CY22 and CY23 rows for values
    result.loc['CY22'] = merged_values_1['On Prem Value AP2_CY22'].values
    result.loc['CY23'] = merged_values_1['On Prem Value AP2_CY23'].values

    # Add Gap to Market rows for both years
    result.loc['Gap to Market CY23'] = merged_values_1['Gap to Market CY23'].values
    result.loc['Gap to Market CY22'] = merged_values_2['Gap to Market CY22'].values

    # Reorder the columns to match the specified categories
    # result = result[['WHISKEY IRISH', 'VODKA', 'CORDIALS', 'RUM', 'SINGLE MALT SCOTCH', 'GIN', 'NA Whiskey', 'BLENDED SCOTCH', 'COGNAC', 'RTD', 'MEZCAL']]

    result = result.drop('On Prem Value AP2_CY23')
    result = result.drop('On Prem Value AP2_CY22')
    result = result.drop('Category % Growth CY23')
    result = result.drop('Total Spirits CY23')
    result = result.drop('Total Spirits CY22')
    result = result.drop('CY23')
    result = result.drop('CY22')


    return result


def calculate_shares_and_growth(df, year_current, year_previous, supplier_name="PERNOD RICARD"):
    # Filter data for the relevant years and supplier
    categories = ['Total Spirits','WHISKEY IRISH', 'VODKA', 'CORDIALS', 'RUM', 'SINGLE MALT SCOTCH', 
              'GIN', 'NA WHISKEY', 'TEQUILA', 'BLENDED SCOTCH', 'COGNAC', 'RTD','MEZCAL']

    df_current = df[df['Calendar Year'] == year_current]
    df_previous = df[df['Calendar Year'] == year_previous]

    # Replace 'WHISKEY AMERICAN' and 'WHISKEY CANADIAN' into 'NA Whiskey'
    df_current['New Category'] = df_current['New Category'].replace({'WHISKEY AMERICAN': 'NA WHISKEY', 'WHISKEY CANADIAN': 'NA WHISKEY'})
    df_previous['New Category'] = df_previous['New Category'].replace({'WHISKEY AMERICAN': 'NA WHISKEY', 'WHISKEY CANADIAN': 'NA WHISKEY'})
    df_current['New Category'] = df_current['New Category'].replace({ 'REPOSADO': 'TEQUILA', 'BLANCO': 'TEQUILA', 'ANEJO + OTHERS': 'TEQUILA'})
    df_previous['New Category'] = df_previous['New Category'].replace({ 'REPOSADO': 'TEQUILA', 'BLANCO': 'TEQUILA', 'ANEJO + OTHERS': 'TEQUILA'})
    

    # Filter data for the given supplier
    df_current_supplier = df_current[df_current['MANUFACTURER_SUPPLIER'] == supplier_name]
    df_previous_supplier = df_previous[df_previous['MANUFACTURER_SUPPLIER'] == supplier_name]

    # Group by category and sum the values for both years
    current_values = df_current.groupby('New Category')['On Prem Value AP2'].sum().reset_index()
    previous_values = df_previous.groupby('New Category')['On Prem Value AP2'].sum().reset_index()
    
    current_supplier_values = df_current_supplier.groupby('New Category')['On Prem Value AP2'].sum().reset_index()
    previous_supplier_values = df_previous_supplier.groupby('New Category')['On Prem Value AP2'].sum().reset_index()

    # Merge the values for current and previous years
    merged_values = pd.merge(current_values, previous_values, on='New Category', suffixes=('_CY23', '_CY22'))
    merged_values_supplier = pd.merge(current_supplier_values, previous_supplier_values, on='New Category', suffixes=('_PRUSA_CY23', '_PRUSA_CY22'))

    # Calculate percentage growth for the market and PRUSA
    merged_values['CY23 MKT Growth'] = (merged_values['On Prem Value AP2_CY23'] / merged_values['On Prem Value AP2_CY22']) - 1
    merged_values['CY23 PRUSA Growth'] = (merged_values_supplier['On Prem Value AP2_PRUSA_CY23'] / merged_values_supplier['On Prem Value AP2_PRUSA_CY22']) - 1

    # Calculate share for PRUSA in percentage
    merged_values['Share of Total (On-Premise)'] = (merged_values_supplier['On Prem Value AP2_PRUSA_CY23'] / merged_values['On Prem Value AP2_CY23']) * 100

    # Calculate Share of Total (On-Premise) for PRUSA in percentage
    total_market_value = merged_values['On Prem Value AP2_CY23'].sum()  # Total CY23 market value
    merged_values['Share for PRUSA (On-Premise)'] = (merged_values_supplier['On Prem Value AP2_PRUSA_CY23'] / total_market_value) * 1000

    # Format the share and growth columns as percentages
    merged_values['Share for PRUSA (On-Premise)'] = merged_values['Share for PRUSA (On-Premise)'].round(2)
    merged_values['Share of Total (On-Premise)'] = merged_values['Share of Total (On-Premise)'].round(2)
    merged_values['CY23 MKT Growth'] = merged_values['CY23 MKT Growth'].round(4) * 100  # Convert to percentage
    merged_values['CY23 PRUSA Growth'] = merged_values['CY23 PRUSA Growth'].round(4) * 100  # Convert to percentage

     # Pivot the data: Convert columns into rows and rows into columns
    merged_values_pivoted = merged_values.melt(id_vars=['New Category'], 
                                              value_vars=['Share for PRUSA (On-Premise)','CY23 MKT Growth', 'CY23 PRUSA Growth', 
                                                            'Share of Total (On-Premise)'], 
                                              var_name='Metric', 
                                              value_name='Value')
    # Reorder the Metric column
    desired_order = ['Share for PRUSA (On-Premise)', 'CY23 MKT Growth', 'CY23 PRUSA Growth', 'Share of Total (On-Premise)']
    merged_values_pivoted['Metric'] = pd.Categorical(merged_values_pivoted['Metric'], categories=desired_order, ordered=True)


    # Pivot the 'Metric' to rows and 'New Category' to columns
    # pivoted_result = merged_values_pivoted.pivot(index='Metric', columns='New Category', values='Value')
    pivoted_result2 = merged_values_pivoted.pivot(index='New Category', columns='Metric', values='Value')

    # Reset the index to make it cleaner
    pivoted_result2.reset_index(inplace=True)

     # Filter and reorder the categories
    pivoted_result2 = pivoted_result2[pivoted_result2['New Category'].isin(categories)]
    pivoted_result2['New Category'] = pd.Categorical(pivoted_result2['New Category'], categories=categories, ordered=True)
    pivoted_result2.sort_values('New Category', inplace=True)

    return pivoted_result2

def callouts(df,year):
    # Filter and calculate growth rates for JAMESON
    brand = 'JAMESON'
    jameson_categories = ['WHISKEY AMERICAN', 'WHISKEY CANADIAN', 'WHISKEY IRISH']

    jameson_totals_prev = df[(df['FISCAL YEAR'] == year-1) & (df['New Brand'] == brand)]['On Prem Value AP2'].sum()
    jameson_totals_curr = df[(df['FISCAL YEAR'] == year) & (df['New Brand'] == brand)]['On Prem Value AP2'].sum()
    jameson_gr = ((jameson_totals_curr - jameson_totals_prev) / jameson_totals_prev) * 100 if jameson_totals_prev else 0

    # Filter and calculate growth rates for NA+Irish (WHISKEY AMERICAN, WHISKEY CANADIAN, WHISKEY IRISH)
    na_irish_totals_prev = df[(df['FISCAL YEAR'] == year-1) & 
                            (df['New Category'].isin(jameson_categories))]['On Prem Value AP2'].sum()
    na_irish_totals_curr = df[(df['FISCAL YEAR'] == year) & 
                            (df['New Category'].isin(jameson_categories))]['On Prem Value AP2'].sum()
    na_irish_gr = ((na_irish_totals_curr - na_irish_totals_prev) / na_irish_totals_prev) * 100 if na_irish_totals_prev else 0

    # Calculate the difference
    growth_rate_difference = jameson_gr - na_irish_gr

    # Create the result DataFrame
    jameson_output = pd.DataFrame({
        'Category': ['JAMESON', 'NA+Irish', 'Difference'],
        'Growth Rate (%)': [jameson_gr, na_irish_gr, growth_rate_difference]
    })

    # Display the result

    return jameson_output


def Slide9(df,year1,categories):
    year2=year1-1
    year3=year1-2
    # categories = ['Total Spirits','WHISKEY IRISH', 'VODKA', 'CORDIALS', 'RUM', 'SINGLE MALT SCOTCH', 
    #           'GIN', 'NA WHISKEY', 'TEQUILA', 'BLENDED SCOTCH', 'COGNAC', 'RTD','MEZCAL']
    # Calculate the On-Premise Gap to Market for CY23 and CY22
    gap_to_market = calculate_on_prem_gap_to_market(df, year1, year2, year2, year3,categories,supplier_name="PERNOD RICARD")
    
    # Calculate the Share and Growth metrics for CY23, CY22, and Pernod Ricard (PRUSA)
    shares_and_growth = calculate_shares_and_growth(df, year1, year2, supplier_name="PERNOD RICARD")

    call_out = callouts(df,year1)
    
    # Save the output to a new Excel sheet
    output_path = r"Insights_Deck_Automation\Excel_Templates\Slide9\Slide9.xlsx"
    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        # Write the Gap to Market sheet
        gap_to_market.to_excel(writer, sheet_name='Chart 1')
        # Write the Share and Growth sheet
        shares_and_growth.to_excel(writer, sheet_name='Table 1')
        call_out.to_excel(writer, sheet_name='Growth brands', index=False)
    
    print("Excel file with Gap to Market and Share data has been saved.")

# Load the dataset
# file_path = "C:\\Users\\divyashish.s.lv\\Downloads\\FY18-FY24 H2 Sellout.csv"
# df = pd.read_csv(file_path)
# df = pd.read_csv(r"Insights_Deck_Automation\Sellout_files\Aggregated_sellout.csv")
# year1 = 2023
# year2=2022
# year3=2021


# Slide9(df,year1)