import pandas as pd

def calculate_total_value(df, year, quarters, category, supplier=None, exclude_brand=None):
    """
    Calculate total value for a given category, supplier, and optional exclusion of a specific brand.
    """
    filter_conditions = ((df['FISCAL YEAR'] == year) & (df['Quarter'].isin(quarters)) & (df['Category'] == category))
    
    if supplier:
        filter_conditions &= (df['MANUFACTURER_SUPPLIER'] == supplier)
    
    if exclude_brand:
        filter_conditions &= (df['Brand'] != exclude_brand)
    
    return df[filter_conditions]['total value'].sum()

def calculate_growth_rate(df, year, quarters, category, supplier=None, exclude_brand=None):
    """
    Calculate growth rate ((FY24 / FY23 - 1) * 100) for the given filters.
    """
    current_value = calculate_total_value(df, year, quarters, category, supplier, exclude_brand)
    previous_value = calculate_total_value(df, year - 1, quarters, category, supplier, exclude_brand)
    if previous_value == 0:  # Avoid division by zero
        return 0
    return ((current_value / previous_value) - 1) * 100

def calculate_growth_rates_for_top_states(df, year, quarters, category):
    """
    Calculate growth rates for Market, PRUSA, and PRUSA (Excl Avion) for the top 10 states.
    """
    # Step 1: Filter for the specified category and year
    df_filtered = df[(df['Category'] == category) & (df['FISCAL YEAR'] == year) & (df['Quarter'].isin(quarters))]
    
    # Step 2: Get the top 10 states by total value
    top_states = (df_filtered.groupby('GEOGRAPHY')['total value'].sum().nlargest(10).index.tolist())
    
    # Step 3: Calculate growth rates for each state
    result = {'Category': ['Market', 'PRUSA', 'PRUSA (Excl Avion)']}
    
    for state in top_states:
        # Market growth
        market_growth = calculate_growth_rate(
            df[df['GEOGRAPHY'] == state], year, quarters, category
        )
        
        # PRUSA growth
        prusa_growth = calculate_growth_rate(
            df[df['GEOGRAPHY'] == state], year, quarters, category, supplier='PERNOD RICARD'
        )
        
        # PRUSA (Excl Avion) growth
        prusa_excl_avion_growth = calculate_growth_rate(
            df[df['GEOGRAPHY'] == state],year,quarters,category,supplier='PERNOD RICARD',exclude_brand='AVION TQLA')
        
        # Append the growth rates for the state
        if state not in result:
            result[state] = []
        result[state].extend([market_growth, prusa_growth, prusa_excl_avion_growth])
    
    # Step 4: Convert the result into a DataFrame
    result_df1 = pd.DataFrame(result)
    result_df1.set_index('Category', inplace=True)
    
    return result_df1

import pandas as pd

def calculate_top_brands_contribution_and_growth(df, year, quarters):
    # Initialize result dictionaries to store top 3 brands for each state and growth rates
    result = {}
    growth_rate_result = {}

    # Filter data for the specific category (TEQUILA), fiscal year, and quarters
    df_filtered = df[(df['Category'] == 'TEQUILA') & (df['FISCAL YEAR'] == year) & (df['Quarter'].isin(quarters))]
    
    # Step 2: Get the top 10 states by total value
    top_states = (df_filtered.groupby('GEOGRAPHY')['total value'].sum().nlargest(10).index.tolist())

    # Loop through each top state
    for state in top_states:
        # Filter data for the state and Tequila category for the current and previous fiscal years
        df_2024 = df[(df['GEOGRAPHY'] == state) &  (df['FISCAL YEAR'] == year) & (df['Quarter'].isin(quarters)) & (df['Category'] == 'TEQUILA')]
        df_2023 = df[(df['GEOGRAPHY'] == state) & (df['FISCAL YEAR'] == (year - 1)) & (df['Quarter'].isin(quarters)) & (df['Category'] == 'TEQUILA')]

        # Filter out zero or null values for both fiscal years
        df_2024 = df_2024[df_2024['total value'].notnull() & (df_2024['total value'] > 0)]
        df_2023 = df_2023[df_2023['total value'].notnull() & (df_2023['total value'] > 0)]

        # Calculate total value jump for Tequila in the state
        tequila_jump_2024 = df_2024['total value'].sum()
        tequila_jump_2023 = df_2023['total value'].sum()
        tequila_value_jump = tequila_jump_2024 - tequila_jump_2023

        # if tequila_value_jump <= 0:  # Only consider positive jumps for growth drivers
        #     result[state] = [("No Growth", 0)]
        #     growth_rate_result[state] = []
        #     continue

        # Calculate value jump for each brand
        brands_2024 = df_2024.groupby('Brand')['total value'].sum()
        brands_2023 = df_2023.groupby('Brand')['total value'].sum()

        # Merge the brand data and calculate value jump
        brand_jump = brands_2024.subtract(brands_2023, fill_value=0).reset_index()
        brand_jump.columns = ['Brand', 'Value Jump']

        # Add 2024 and 2023 values to the DataFrame for filtering
        brand_jump = brand_jump.merge(brands_2024.reset_index().rename(columns={'total value': '2024 Value'}), on='Brand', how='left')
        brand_jump = brand_jump.merge(brands_2023.reset_index().rename(columns={'total value': '2023 Value'}), on='Brand', how='left')

        # Filter out brands with null or zero values in 2023 or 2024
        brand_jump = brand_jump[
            (brand_jump['2024 Value'] > 0) & (brand_jump['2023 Value'] > 0)
        ]

        # Filter for positive value jumps only (Growth Drivers)
        df_positive = brand_jump[brand_jump['Value Jump'] > 0]

        # Calculate total positive jump for the state
        total_positive_jump = df_positive['Value Jump'].sum()

        if total_positive_jump != 0:  # Prevent division by zero
            # Calculate Contribution (%)
            df_positive['Contribution (%)'] = (df_positive['Value Jump'] / total_positive_jump) * 100

            # Sort by Contribution (%) and take top 3
            top_3_drivers = df_positive.sort_values(by='Contribution (%)', ascending=False).head(3)

            # Store the top 3 brands in the result
            result[state] = top_3_drivers[['Brand', 'Contribution (%)']].values.tolist()

            # Calculate Growth Rates for top 3 brands
            growth_rates = []
            for _, row in top_3_drivers.iterrows():
                brand = row['Brand']
                value_2024 = row['2024 Value']
                value_2023 = row['2023 Value']
                if value_2023 > 0:
                    growth_rate = ((value_2024 / value_2023) - 1) * 100
                else:
                    growth_rate = 0  # Avoid division by zero
                growth_rates.append((brand, growth_rate))

            growth_rate_result[state] = growth_rates

    # Create DataFrames for displaying the results
    output = pd.DataFrame()
    growth_rate_output = pd.DataFrame()

    # Add each state's top 3 brands as columns for contributions
    for state, brands in result.items():
        state_data = [f"{brand} ({contribution:.2f}%)" for brand, contribution in brands]
        # Pad with empty strings if fewer than 3 brands
        while len(state_data) < 3:
            state_data.append("")
        output[state] = state_data

    # Add each state's growth rates for the top 3 brands
    for state, growth_rates in growth_rate_result.items():
        growth_rate_data = [f"{brand} ({growth_rate:.2f}%)" for brand, growth_rate in growth_rates]
        # Pad with empty strings if fewer than 3 brands
        while len(growth_rate_data) < 3:
            growth_rate_data.append("")
        growth_rate_output[state] = growth_rate_data

    # Return the resulting DataFrames
    return output, growth_rate_output


def Slide24(df,year,quarters):

    result_df1 = calculate_growth_rates_for_top_states(df, year, quarters, category='TEQUILA')
    # Display the result
    # print(result_df1)

    result_df, growth_rate_df = calculate_top_brands_contribution_and_growth(df, year, quarters)

    # Display the results
    # print("Top Brands and Contributions:")
    # print(result_df)

    # print("\nGrowth Rates of Top Brands:")
    # print(growth_rate_df)

    output_path = r"C:\Users\danish.shaik.lv\Documents\PRUSA FY24 H2\Insights Deck Automation\Insights_Deck_Automation\Excel_Templates\Slide24\Slide24.xlsx"
    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        result_df1.to_excel(writer, sheet_name='Chart 1')
        result_df.to_excel(writer, sheet_name='Growth Drivers', index=False)
        growth_rate_df.to_excel(writer, sheet_name='Growth rates of growth drivers', index=False)

    print("Sheets exported successfully!")

# year=2024
# quarters=[1,2,3,4]
# df=pd.read_csv(r"C:\Users\danish.shaik.lv\Documents\PRUSA FY24 H2\Insights Deck Automation\FY18-FY24 H2 Sellout.csv")

# Slide24(df,year,quarters)
