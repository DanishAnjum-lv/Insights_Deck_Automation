import pandas as pd

def calculate_growth_rate(current_value, previous_value):
    """Calculate growth rate as ((FY24 / FY23) - 1) * 100."""
    if previous_value == 0:  # Avoid division by zero
        return 0
    growth_rate = ((current_value / previous_value) - 1) * 100
    return f"{growth_rate:.1f}"

def calculate_category_growth_rates(df, year, quarters, categories, supplier=None):
    """Calculate growth rates for Off-Premise and On-Premise for the given categories."""
    # Filter data for the specified year and quarters
    filtered_df = df[(df['FISCAL YEAR'].isin([year, year - 1])) & (df['Quarter'].isin(quarters))]
    if supplier:
        filtered_df = filtered_df[filtered_df['MANUFACTURER_SUPPLIER'] == supplier]
    
    # Initialize the result dictionary
    result = {'Category': ['Off-Premise', 'On-Premise']}
    
    # Loop through each category
    for category in categories:
        if category == 'TEQUILA':
            # Calculate TEQUILA as the sum of subcategories
            subcategories = ['ANEJO + OTHERS', 'BLANCO', 'MEZCAL', 'REPOSADO']
            current_values_off = filtered_df[
                (filtered_df['New Category'].isin(subcategories)) & (filtered_df['FISCAL YEAR'] == year)
            ]['Off Prem Value AP2'].sum()
            previous_values_off = filtered_df[
                (filtered_df['New Category'].isin(subcategories)) & (filtered_df['FISCAL YEAR'] == year - 1)
            ]['Off Prem Value AP2'].sum()
            
            current_values_on = filtered_df[
                (filtered_df['New Category'].isin(subcategories)) & (filtered_df['FISCAL YEAR'] == year)
            ]['On Prem Value AP2'].sum()
            previous_values_on = filtered_df[
                (filtered_df['New Category'].isin(subcategories)) & (filtered_df['FISCAL YEAR'] == year - 1)
            ]['On Prem Value AP2'].sum()
        else:
            # Handle individual categories
            current_values_off = filtered_df[
                (filtered_df['New Category'] == category) & (filtered_df['FISCAL YEAR'] == year)
            ]['Off Prem Value AP2'].sum()
            previous_values_off = filtered_df[
                (filtered_df['New Category'] == category) & (filtered_df['FISCAL YEAR'] == year - 1)
            ]['Off Prem Value AP2'].sum()
            
            current_values_on = filtered_df[
                (filtered_df['New Category'] == category) & (filtered_df['FISCAL YEAR'] == year)
            ]['On Prem Value AP2'].sum()
            previous_values_on = filtered_df[
                (filtered_df['New Category'] == category) & (filtered_df['FISCAL YEAR'] == year - 1)
            ]['On Prem Value AP2'].sum()
        
        # Calculate growth rates
        off_prem_growth = calculate_growth_rate(current_values_off, previous_values_off)
        on_prem_growth = calculate_growth_rate(current_values_on, previous_values_on)
        
        # Append results
        if category not in result:
            result[category] = []
        result[category].extend([off_prem_growth, on_prem_growth])
    
    # Convert result to a DataFrame
    result_df = pd.DataFrame(result)
    result_df.set_index('Category', inplace=True)

    # Ensure all numeric columns are converted to float to handle JSON serialization
    result_df = result_df.astype(float)
    
    return result_df

def calculate_top_brands_contribution_with_growth_rates(df, year, quarters, result_df, supplier=None):
   
    # Initialize an empty list to store pivoted data for each category and premise
    pivoted_data = []

    # Extract categories (columns) from result_df
    categories = result_df.columns.tolist()

    # Extract premise types (index) from result_df
    premise_types = result_df.index.tolist()

    # Initialize DataFrames to store results
    final_result_df = pd.DataFrame(columns=categories, index=premise_types)
    growth_rates_df = pd.DataFrame(columns=categories, index=premise_types)

    # Ensure all values in result_df are numeric
    result_df = result_df.apply(pd.to_numeric, errors='coerce')

    # Iterate through each category and premise type
    for category in categories:
        for premise in premise_types:
            # Get the growth rate value for the current category and premise type
            growth_rate = result_df.loc[premise, category]

            # Check if the growth rate is positive
            if growth_rate > 0:
                # Filter the DataFrame for the current year, year-1, and quarters
                filtered_df = df[
                    (df['FISCAL YEAR'].isin([year, year - 1])) &
                    (df['Quarter'].isin(quarters))
                ]

                # Determine the appropriate column based on the premise type
                premise_column = 'On Prem Value AP2' if premise == 'On-Premise' else 'Off Prem Value AP2'

                # Filter for the current category
                if category == 'TEQUILA':
                    category_filtered = filtered_df[
                        filtered_df['Category'] == category
                    ]
                else:
                    category_filtered = filtered_df[
                        filtered_df['New Category'] == category
                    ]

                if supplier:
                    category_filtered = category_filtered[category_filtered['MANUFACTURER_SUPPLIER'] == supplier]
                
                # Pivot the filtered DataFrame
                pivot_column = 'Brand' if category == 'TEQUILA' else 'New Brand'
                category_pivot = (
                    category_filtered
                    .groupby([pivot_column, 'FISCAL YEAR'])[premise_column]
                    .sum()
                    .unstack('FISCAL YEAR')
                    .reset_index()
                )

                # Rename the columns to reflect the year and premise type
                category_pivot.columns = [
                    pivot_column, 
                    f'{year - 1} {premise_column}', 
                    f'{year} {premise_column}'
                ]

                # Remove rows where either the {year - 1} or {year} column is zero or null
                category_pivot = category_pivot[
                    (category_pivot[f'{year - 1} {premise_column}'].notnull()) &
                    (category_pivot[f'{year} {premise_column}'].notnull()) &
                    (category_pivot[f'{year - 1} {premise_column}'] != 0) &
                    (category_pivot[f'{year} {premise_column}'] != 0)
                ]

                # Calculate the 'jump' column (difference between the two years)
                category_pivot['jump'] = category_pivot[f'{year} {premise_column}'] - category_pivot[f'{year - 1} {premise_column}']

                # Filter for positive jumps
                category_pivot = category_pivot[category_pivot['jump'] > 0]

                # Calculate the total of positive jumps
                total_positive_jump = category_pivot['jump'].sum()

                # Add a 'contribution' column: jump / total_positive_jump
                category_pivot['contribution'] = (category_pivot['jump'] / total_positive_jump) * 100

                # Sort by 'contribution' column in descending order
                category_pivot_sorted = category_pivot.sort_values('contribution', ascending=False)

                # Filter out any rows where the pivot_column contains 'PL'
                category_pivot_sorted = category_pivot_sorted[~category_pivot_sorted[pivot_column].str.contains('PL', case=False, na=False)]

                # Get the top 3 brands
                category_pivot_sorted_top3 = category_pivot_sorted.head(3)

                # Format the top 3 brands and their contributions
                top_brands = [
                    f"{row[pivot_column]}({row['contribution']:.2f})" for _, row in category_pivot_sorted_top3.iterrows()
                ]

                # Combine the top brands into a single string
                top_brands_str = ', '.join(top_brands)
                final_result_df.loc[premise, category] = top_brands_str

                # Calculate growth rates for top 3 brands
                growth_rate_strings = [
                    f"{row[pivot_column]}({((row[f'{year} {premise_column}'] / row[f'{year - 1} {premise_column}']) - 1) * 100:.2f})"
                    for _, row in category_pivot_sorted_top3.iterrows()
                ]

                # Combine the growth rates into a single string
                growth_rates_str = ', '.join(growth_rate_strings)
                growth_rates_df.loc[premise, category] = growth_rates_str

            else:
                # Skip negative growth rates
                final_result_df.loc[premise, category] = '--'
                growth_rates_df.loc[premise, category] = '--'

    return final_result_df, growth_rates_df

import pandas as pd

def calculate_share_of_subcategory_with_tequila(df, year, quarters, subcategories):
    
    result = {
        'MARKET': ['Off-Prem Share of Sub-Category', '(Chg vs Y.A)', 
                     'On-Prem Share of Sub-Category', '(Chg vs Y.A)']
    }
    
    # Filter data for the given quarters and fiscal year
    current_year_df = df[(df['FISCAL YEAR'] == year) & (df['Quarter'].isin(quarters))]
    previous_year_df = df[(df['FISCAL YEAR'] == year - 1) & (df['Quarter'].isin(quarters))]
    
    # Total values for all TEQUILA (sum of all subcategories)
    current_off_prem_total = current_year_df[current_year_df['New Category'].isin(subcategories)]['Off Prem Value AP2'].sum()
    
    previous_off_prem_total = previous_year_df[previous_year_df['New Category'].isin(subcategories)]['Off Prem Value AP2'].sum()
    
    current_on_prem_total = current_year_df[current_year_df['New Category'].isin(subcategories)]['On Prem Value AP2'].sum()
    
    previous_on_prem_total = previous_year_df[previous_year_df['New Category'].isin(subcategories)]['On Prem Value AP2'].sum()
    
    # Loop through each subcategory
    for subcategory in subcategories:
        if subcategory == 'TEQUILA':
            # Add blank rows for TEQUILA
            result[subcategory] = ["", "", "", ""]
            continue

        # Current and previous values for the subcategory
        current_off_prem_value = current_year_df[current_year_df['New Category'] == subcategory]['Off Prem Value AP2'].sum()
        previous_off_prem_value = previous_year_df[previous_year_df['New Category'] == subcategory]['Off Prem Value AP2'].sum()
        
        current_on_prem_value = current_year_df[current_year_df['New Category'] == subcategory]['On Prem Value AP2'].sum()
        previous_on_prem_value = previous_year_df[previous_year_df['New Category'] == subcategory]['On Prem Value AP2'].sum()

        # Calculate shares
        current_off_prem_share = ((current_off_prem_value / current_off_prem_total * 100)if current_off_prem_total != 0 else 0)
        previous_off_prem_share = ((previous_off_prem_value / previous_off_prem_total * 100)if previous_off_prem_total != 0 else 0)
        
        current_on_prem_share = ((current_on_prem_value / current_on_prem_total * 100)if current_on_prem_total != 0 else 0)
        previous_on_prem_share = ((previous_on_prem_value / previous_on_prem_total * 100)if previous_on_prem_total != 0 else 0)

        # Calculate changes vs Y.A.
        off_prem_chg_vs_ya = current_off_prem_share - previous_off_prem_share
        on_prem_chg_vs_ya = current_on_prem_share - previous_on_prem_share
        
        # Append results
        if subcategory not in result:
            result[subcategory] = []
        
        result[subcategory].extend([
            f"{current_off_prem_share:.1f}%", 
            f"({off_prem_chg_vs_ya:+.1f}pts)", 
            f"{current_on_prem_share:.1f}%", 
            f"({on_prem_chg_vs_ya:+.1f}pts)"
        ])
    
    # Convert result to a DataFrame
    result_df1 = pd.DataFrame(result)
    result_df1.index = result_df1.pop('MARKET')  # Move 'Category' into the index
    
    return result_df1

import pandas as pd

def calculate_market_share(df, year, quarters, subcategories, supplier='PERNOD RICARD'):
    
    result = {
        'PRUSA': ['PRUSA Off-Prem Market Share in sub-category', '(Chg vs Y.A)', 
                   'PRUSA On-Prem Market Share in sub-category', '(Chg vs Y.A)']
    }

    # Filter data for the given quarters and fiscal year
    current_year_df = df[(df['FISCAL YEAR'] == year) & (df['Quarter'].isin(quarters))]
    previous_year_df = df[(df['FISCAL YEAR'] == year - 1) & (df['Quarter'].isin(quarters))]
    
    # Loop through each subcategory
    for subcategory in subcategories:
        if subcategory == 'TEQUILA':
            # For TEQUILA, sum the subcategories: 'ANEJO + OTHERS', 'BLANCO', 'MEZCAL', 'REPOSADO'
            subcategories_list = ['ANEJO + OTHERS', 'BLANCO', 'MEZCAL', 'REPOSADO']
                        
            current_prusa_off_prem_value = current_year_df[(current_year_df['New Category'].isin(subcategories_list)) & (current_year_df['MANUFACTURER_SUPPLIER'] == supplier)]['Off Prem Value AP2'].sum()
            previous_prusa_off_prem_value = previous_year_df[(previous_year_df['New Category'].isin(subcategories_list)) & (previous_year_df['MANUFACTURER_SUPPLIER'] == supplier)]['Off Prem Value AP2'].sum()
            
            current_prusa_on_prem_value = current_year_df[(current_year_df['New Category'].isin(subcategories_list)) & (current_year_df['MANUFACTURER_SUPPLIER'] == supplier)]['On Prem Value AP2'].sum()
            previous_prusa_on_prem_value = previous_year_df[(previous_year_df['New Category'].isin(subcategories_list)) & (previous_year_df['MANUFACTURER_SUPPLIER'] == supplier)]['On Prem Value AP2'].sum()
            
            current_off_prem_all = current_year_df[current_year_df['New Category'].isin(subcategories_list)]['Off Prem Value AP2'].sum()
            previous_off_prem_all = previous_year_df[previous_year_df['New Category'].isin(subcategories_list)]['Off Prem Value AP2'].sum()
            
            current_on_prem_all = current_year_df[current_year_df['New Category'].isin(subcategories_list)]['On Prem Value AP2'].sum()
            previous_on_prem_all = previous_year_df[previous_year_df['New Category'].isin(subcategories_list)]['On Prem Value AP2'].sum()

        else:
            
            current_prusa_off_prem_value = current_year_df[(current_year_df['New Category'] == subcategory) & (current_year_df['MANUFACTURER_SUPPLIER'] == supplier)]['Off Prem Value AP2'].sum()
            previous_prusa_off_prem_value = previous_year_df[(previous_year_df['New Category'] == subcategory) & (previous_year_df['MANUFACTURER_SUPPLIER'] == supplier)]['Off Prem Value AP2'].sum()
            
            current_prusa_on_prem_value = current_year_df[(current_year_df['New Category'] == subcategory) & (current_year_df['MANUFACTURER_SUPPLIER'] == supplier)]['On Prem Value AP2'].sum()
            previous_prusa_on_prem_value = previous_year_df[(previous_year_df['New Category'] == subcategory) & (previous_year_df['MANUFACTURER_SUPPLIER'] == supplier)]['On Prem Value AP2'].sum()
            
            # Calculate market share for PRUSA (PERNOD RICARD)
            current_off_prem_all = current_year_df[current_year_df['New Category'] == subcategory]['Off Prem Value AP2'].sum()
            previous_off_prem_all = previous_year_df[previous_year_df['New Category'] == subcategory]['Off Prem Value AP2'].sum()
            
            current_on_prem_all = current_year_df[current_year_df['New Category'] == subcategory]['On Prem Value AP2'].sum()
            previous_on_prem_all = previous_year_df[previous_year_df['New Category'] == subcategory]['On Prem Value AP2'].sum()
        
        # Calculate PRUSA market share percentage for Off-Prem and On-Prem
        prusa_off_prem_share = (current_prusa_off_prem_value / current_off_prem_all * 100) if current_off_prem_all > 0 else 0
        prusa_on_prem_share = (current_prusa_on_prem_value / current_on_prem_all * 100) if current_on_prem_all > 0 else 0
        
        # Calculate change in market share (Chg vs Y.A.)
        prusa_off_prem_share_change = prusa_off_prem_share - (previous_prusa_off_prem_value / previous_off_prem_all * 100 if previous_off_prem_all > 0 else 0)
        prusa_on_prem_share_change = prusa_on_prem_share - (previous_prusa_on_prem_value / previous_on_prem_all * 100 if previous_on_prem_all > 0 else 0)
        
        # Append results for the subcategory
        result[subcategory] = [
            f"{prusa_off_prem_share:.2f}%", f"({prusa_off_prem_share_change:.1f}pts)",
            f"{prusa_on_prem_share:.1f}%", f"({prusa_on_prem_share_change:.1f}pts)"
        ]
    
    # Convert result to DataFrame
    result_df = pd.DataFrame(result)
    
    return result_df


def Slide23(df,year,quarters,categories):

    # categories = ['TEQUILA', 'ANEJO + OTHERS', 'BLANCO', 'MEZCAL', 'REPOSADO']
    
    result_df_all = calculate_category_growth_rates(df, year, quarters, categories)
    result_df_pr = calculate_category_growth_rates(df, year, quarters, categories, supplier='PERNOD RICARD')

    # Display the results
    # print("All Suppliers Growth Rates:")
    # print(result_df_all)

    # print("\nPernod Ricard Growth Rates:")
    # print(result_df_pr)


    # Call the function for all suppliers and Pernod Ricard
    all_growth_drivers, all_growth_rates = calculate_top_brands_contribution_with_growth_rates(df, year, quarters, result_df_all)
    prusa_growth_drivers, prusa_growth_rates = calculate_top_brands_contribution_with_growth_rates(df, year, quarters, result_df_pr, supplier='PERNOD RICARD')

    # Display the results
    # print("Growth Drivers for All Suppliers:")
    # print(all_growth_drivers)

    # print("\nGrowth Rates for All Suppliers:")
    # print(all_growth_rates)

    # print("\nGrowth Drivers for Pernod Ricard:")
    # print(prusa_growth_drivers)

    # print("\nGrowth Rates for Pernod Ricard:")
    # print(prusa_growth_rates)

    result_df1 = calculate_share_of_subcategory_with_tequila(df, year, quarters, categories)

    # Display the result
    # print(result_df1)

    result_df = calculate_market_share(df, year, quarters, categories)

    # Display the result
    # print(result_df)

  
    output_path = r"C:\Users\danish.shaik.lv\Documents\PRUSA FY24 H2\Insights Deck Automation\Insights_Deck_Automation\Excel_Templates\Slide23\Slide23.xlsx"
    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        result_df_all.to_excel(writer, sheet_name='TequilaValueGrowth')
        result_df_pr.to_excel(writer, sheet_name='PRUSATequilaValueGrowth')
        result_df1.to_excel(writer, sheet_name='MarketShare')
        result_df.to_excel(writer, sheet_name='PRUSAMarketShare',index=False)
        all_growth_drivers.to_excel(writer, sheet_name='TotalMktGrowthDrivers')
        prusa_growth_drivers.to_excel(writer, sheet_name='PRUSAGrowthDrivers')
        all_growth_rates.to_excel(writer, sheet_name='TotalMktGrowthRatesOfDrivers')
        prusa_growth_rates.to_excel(writer, sheet_name='PRUSAGrowthRatesOfDrivers')
        

    print("Sheets exported successfully!")

# year=2024
# quarters=[1,2,3,4]
# categories = ['TEQUILA', 'ANEJO + OTHERS', 'BLANCO', 'MEZCAL', 'REPOSADO']

# df=pd.read_csv(r"C:\Users\danish.shaik.lv\Documents\PRUSA FY24 H2\Insights Deck Automation\FY18-FY24 H2 Sellout.csv")
# Slide23(df,year,quarters,categories)



