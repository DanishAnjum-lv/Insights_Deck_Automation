import pandas as pd
import numpy as np

def calculate_bdi(df, year, quarters, brands, manufacturer_supplier):
    # Prepare results dictionary
    results = {}

    # Filter data for fiscal year, quarters, and manufacturer supplier
    filtered_df = df[
        (df['FISCAL YEAR'] == year) &
        (df['Quarter'].isin(quarters)) &
        (df['MANUFACTURER_SUPPLIER'] == manufacturer_supplier)
    ]

    
    df_2024 = df[(df['FISCAL YEAR'] == year) & (df['Quarter'].isin(quarters)) & (df['MANUFACTURER_SUPPLIER'] == manufacturer_supplier)]
    states = df_2024.groupby('GEOGRAPHY')['total value'].sum().nlargest(10).index.tolist()

    # Map to store brand and associated category dynamically
    brand_category_mapping = {}

    for brand in brands:
        # Skip PRUSA TEQUILA and PRUSA RTDS
        if brand in ["PRUSA TEQUILA", "PRUSA RTDS"]:
            continue

        # Identify the category for the brand
        if brand == "JAMESON":
            category = ['WHISKEY AMERICAN', 'WHISKEY CANADIAN', 'WHISKEY IRISH']
            brand_category_mapping[brand] = "NA + IRISH"
        else:
            category = filtered_df.loc[filtered_df['New Brand'] == brand, 'New Category'].unique()
            if len(category) > 0:
                brand_category_mapping[brand] = category[0]  # Take the first category found
            else:
                continue  # Skip brands with no category found

        # Initialize a dictionary for the brand
        results[brand] = {}

        # Calculate total value of the brand and category in the US
        brand_us_value = filtered_df[(filtered_df['New Brand'] == brand)]['total value'].sum()
        category_us_value = filtered_df[filtered_df['New Category'].isin(category)]['total value'].sum()

        for state in states:
            # Total value of the brand and category in the state
            brand_state_value = filtered_df[
                (filtered_df['New Brand'] == brand) & (filtered_df['GEOGRAPHY'] == state)
            ]['total value'].sum()

            category_state_value = filtered_df[
                (filtered_df['New Category'].isin(category)) & (filtered_df['GEOGRAPHY'] == state)
            ]['total value'].sum()

            # Calculate BDI
            if category_state_value != 0 and category_us_value != 0:
                bdi = (
                    (brand_state_value / category_state_value) /
                    (brand_us_value / category_us_value)
                ) * 100
            else:
                bdi = 0

            # Round and store the BDI value
            results[brand][state] = round(bdi, 2)

    # Convert results dictionary to DataFrame
    bdi_table = pd.DataFrame(results).T

    # Reset index to ensure clean formatting
    bdi_table.index.name = None
    bdi_table.reset_index(inplace=True)

    # Rename the first column to "Brand"
    bdi_table.rename(columns={'index': 'PRUSA Brands'}, inplace=True)

    # Add the category dynamically to the "Brand" column
    bdi_table['PRUSA Brands'] = bdi_table['PRUSA Brands'].apply(
        lambda brand: f"{brand}\n({brand_category_mapping[brand].upper()})"
    )

    # Round numeric columns to integers and ensure no decimals
    numeric_columns = bdi_table.columns.difference(['PRUSA Brands'])
    bdi_table[numeric_columns] = bdi_table[numeric_columns].round(0).astype(int)

    return bdi_table


def calculate_bdi_combined2(df, year, quarters, brands, manufacturer_supplier):
    # Prepare results dictionary
    results = {}

    # Filter data for fiscal year and quarters
    filtered_df = df[
        (df['FISCAL YEAR'] == year) & 
        (df['Quarter'].isin(quarters))
    ]

    df_2024 = df[(df['FISCAL YEAR'] == year) & (df['Quarter'].isin(quarters)) & (df['MANUFACTURER_SUPPLIER'] == manufacturer_supplier)]
    states = df_2024.groupby('GEOGRAPHY')['total value'].sum().nlargest(10).index.tolist()

    # Map to store brand and associated category dynamically
    brand_category_mapping = {
        "PRUSA TEQUILA": "TEQUILA",
        "PRUSA RTDS": "RTD"
    }

    # Process only PRUSA TEQUILA and PRUSA RTDS
    for brand in ["PRUSA TEQUILA", "PRUSA RTDS"]:
        # Skip if brand is not in the provided brand list
        if brand not in brands:
            continue

        # Assign appropriate categories
        if brand == "PRUSA TEQUILA":
            category = ['MEZCAL', 'BLANCO', 'REPOSADO', 'ANEJO + OTHERS']
        elif brand == "PRUSA RTDS":
            category = ['RTD']

        # Initialize a dictionary for the brand
        results[brand] = {}

        # Calculate PRUSA Brand Total Value (numerator)
        brand_us_value = filtered_df[
            (filtered_df['New Category'].isin(category)) &
            (filtered_df['MANUFACTURER_SUPPLIER'] == manufacturer_supplier)
        ]['total value'].sum()

        # Calculate Category Total Value (denominator, all suppliers)
        category_us_value = filtered_df[
            (filtered_df['New Category'].isin(category))
        ]['total value'].sum()

        for state in states:
            # State-level PRUSA Brand Total Value
            brand_state_value = filtered_df[
                (filtered_df['New Category'].isin(category)) &
                (filtered_df['GEOGRAPHY'] == state) &
                (filtered_df['MANUFACTURER_SUPPLIER'] == manufacturer_supplier)
            ]['total value'].sum()

            # State-level Category Total Value (all suppliers)
            category_state_value = filtered_df[
                (filtered_df['New Category'].isin(category)) & 
                (filtered_df['GEOGRAPHY'] == state)
            ]['total value'].sum()

            # Calculate BDI
            if category_state_value != 0 and category_us_value != 0:
                bdi = (
                    (brand_state_value / category_state_value) /
                    (brand_us_value / category_us_value)
                ) * 100
            else:
                bdi = 0

            # Round and store the BDI value
            results[brand][state] = round(bdi, 2)

    # Convert results dictionary to DataFrame
    bdi_table = pd.DataFrame(results).T

    # Reset index to ensure clean formatting
    bdi_table.index.name = None
    bdi_table.reset_index(inplace=True)

    # Rename the first column to "Brand"
    bdi_table.rename(columns={'index': 'PRUSA Brands'}, inplace=True)

    # Add the category dynamically to the "Brand" column
    bdi_table['PRUSA Brands'] = bdi_table['PRUSA Brands'].apply(
        lambda brand: f"{brand}\n({brand_category_mapping[brand].upper()})"
    )

    # Handle NaN/Inf values in numeric columns before rounding and casting
    numeric_columns = bdi_table.columns.difference(['PRUSA Brands'])
    bdi_table[numeric_columns] = bdi_table[numeric_columns].fillna(0)  # Replace NaN with 0
    bdi_table[numeric_columns] = bdi_table[numeric_columns].replace([np.inf, -np.inf], 0)  # Replace Inf/-Inf with 0
    bdi_table[numeric_columns] = bdi_table[numeric_columns].round(0).astype(int)  # Round and convert to integers

    return bdi_table

def Slide20(df,year,quarters,brands):
    manufacturer_supplier = 'PERNOD RICARD'

    # Final BDI table calculation
    bdi_table1 = calculate_bdi(df, year, quarters, brands, manufacturer_supplier)
    bdi_table2 = calculate_bdi_combined2(df, year, quarters, brands, manufacturer_supplier)

    # Remove duplicate "PRUSA TEQUILA" and "PRUSA RTDS" rows from bdi_table1
    bdi_table1 = bdi_table1[~bdi_table1['PRUSA Brands'].str.contains('PRUSA TEQUILA|PRUSA RTDS')]

    # Combine and return
    final_bdi_table = pd.concat([bdi_table1, bdi_table2], ignore_index=True)

    # print("Final BDI Table:\n", final_bdi_table)

    output_path = r"C:\Users\danish.shaik.lv\Documents\PRUSA FY24 H2\Insights Deck Automation\Insights_Deck_Automation\Excel_Templates\Slide20\Slide20.xlsx"
    final_bdi_table.to_excel(output_path,index=False)
    print("Sheets exported successfully")

# year = 2024
# quarters = [1, 2, 3, 4]
# brands = ["JAMESON", "ABSOLUT", "MALIBU", "KAHLUA", "GLENLIVET", "MARTELL", "JEFFERSON'S WSKY","CHIVAS REGAL", "PRUSA TEQUILA", "PRUSA RTDS"]
# df=pd.read_csv(r"C:\Users\danish.shaik.lv\Documents\PRUSA FY24 H2\Insights Deck Automation\FY18-FY24 H2 Sellout.csv")

# Slide20(df,year,quarters,brands)
