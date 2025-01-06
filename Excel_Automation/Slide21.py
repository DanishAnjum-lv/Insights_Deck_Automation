
import pandas as pd

def calculate_total_value(df, year, quarters, category=None, state=None, manufacturer_supplier=None):
    # Base filter conditions: fiscal year and quarters
    filter_conditions = (
        (df['FISCAL YEAR'] == year) &
        (df['Quarter'].isin(quarters))
    )
    
    # Apply category-specific filters only if a category is specified
    if category:
        if category == 'TEQUILA':
            tequila_subcategories = ['MEZCAL', 'REPOSADO', 'BLANCO', 'ANEJO + OTHERS']
            filter_conditions &= df['New Category'].isin(tequila_subcategories)
        elif category == 'NA + IRISH':
            na_irish_subcategories = ['WHISKEY AMERICAN', 'WHISKEY CANADIAN', 'WHISKEY IRISH']
            filter_conditions &= df['New Category'].isin(na_irish_subcategories)
        elif category == 'NA WHISKEY':
            na_whiskey_subcategories = ['WHISKEY AMERICAN', 'WHISKEY CANADIAN']
            filter_conditions &= df['New Category'].isin(na_whiskey_subcategories)
        elif category == 'US WHISKEY':
            filter_conditions &= (df['New Category'] == 'WHISKEY AMERICAN')
        elif category == 'SINGLE MALT':
            filter_conditions &= (df['New Category'] == 'SINGLE MALT SCOTCH')
        else:
            filter_conditions &= (df['New Category'] == category)
    
    # Apply state filter if specified
    if state:
        filter_conditions &= (df['GEOGRAPHY'] == state)
    
    # Apply manufacturer_supplier filter if specified
    if manufacturer_supplier:
        filter_conditions &= (df['MANUFACTURER_SUPPLIER'] == manufacturer_supplier)
    
    # Return the total value for the filtered data
    return df[filter_conditions]['total value'].sum()

def calculate_cdi(df, year, quarters, categories, manufacturer_supplier=None):

    # df_2024 = df[(df['FISCAL YEAR'] == year) & (df['Quarter'].isin(quarters)) & (df['MANUFACTURER_SUPPLIER'] == manufacturer_supplier)]
    if manufacturer_supplier:
        df_2024 = df[(df['FISCAL YEAR'] == year) & (df['Quarter'].isin(quarters)) & (df['MANUFACTURER_SUPPLIER'] == manufacturer_supplier)]
    else:
        df_2024 = df[(df['FISCAL YEAR'] == year) & (df['Quarter'].isin(quarters))]
    states = df_2024.groupby('GEOGRAPHY')['total value'].sum().nlargest(10).index.tolist()
    print(f"Top 10 States: {states}")

    # Prepare results dictionary
    results = {}

    # Calculate total values for all categories in all states (US totals)
    total_us_all_categories = calculate_total_value(df, year, quarters, category=None, manufacturer_supplier=manufacturer_supplier)

    # Iterate through each category
    for category in categories:
        results[category] = {}

        # Calculate US total for the current category
        total_us_category = calculate_total_value(df, year, quarters, category, manufacturer_supplier=manufacturer_supplier)

        # Iterate through each state
        for state in states:
            # Total value for the current category in the current state
            total_state_category = calculate_total_value(df, year, quarters, category, state=state, manufacturer_supplier=manufacturer_supplier)

            # Total value for all categories in the current state
            total_state_all_categories = calculate_total_value(df, year, quarters, category=None, state=state, manufacturer_supplier=manufacturer_supplier)

            # CDI formula
            cdi = (
                (total_state_category / total_state_all_categories) /
                (total_us_category / total_us_all_categories)
                if total_state_all_categories != 0 and total_us_all_categories != 0 else 0
            )

            cdi = cdi * 100

            # Store rounded CDI value in the results
            results[category][state] = round(cdi, 2)

    # Convert results dictionary to DataFrame
    cdi_table = pd.DataFrame(results).T

    # Reset index to ensure clean formatting
    cdi_table.index.name = None  # Remove the "Category" row header
    cdi_table.reset_index(inplace=True)  # Move categories to the first column

    # Rename the first column to "Category"
    cdi_table.rename(columns={'index': 'Category'}, inplace=True)

    # Round numeric columns to integers
    numeric_columns = cdi_table.columns.difference(['Category'])  # Exclude 'Category'
    # cdi_table[numeric_columns] = cdi_table[numeric_columns].round(0).astype(int)
    # Replace NaN or inf values with 0 before rounding and casting to integers
    cdi_table[numeric_columns] = cdi_table[numeric_columns].fillna(0).replace([float('inf'), -float('inf')], 0)
    cdi_table[numeric_columns] = cdi_table[numeric_columns].round(0).astype(int)


    return cdi_table

def Slide21(df,year,quarters,categories):
    # Example usage for all suppliers combined
    cdi_all_suppliers = calculate_cdi(df, year, quarters, categories)
    # print("CDI for All Suppliers:\n", cdi_all_suppliers)

    # cdi_all_suppliers.to_excel('AllSuppliers_CategoriesCDI(Slide21).xlsx',index=False)

    all_categories = df['New Category'].unique()
    cdi_all_categories_all_suppliers = calculate_cdi(df, year, quarters, all_categories)
    # print("CDI for All Categories and All Suppliers:\n", cdi_all_categories_all_suppliers)

    output_path = r"C:\Users\danish.shaik.lv\Documents\PRUSA FY24 H2\Insights Deck Automation\Insights_Deck_Automation\Excel_Templates\Slide21\Slide21.xlsx"
    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        cdi_all_suppliers.to_excel(writer, sheet_name='Table 1', index=False)
        cdi_all_categories_all_suppliers.to_excel(writer, sheet_name='All Categories', index=False)

    print("Sheets exported successfully!")

# categories = ['NA + IRISH', 'VODKA', 'RUM', 'CORDIALS', 'SINGLE MALT', 'COGNAC', 'US WHISKEY', 'TEQUILA']
# year = 2024
# quarters = [1, 2,3,4]
# df=pd.read_csv(r"C:\Users\danish.shaik.lv\Documents\PRUSA FY24 H2\Insights Deck Automation\FY18-FY24 H2 Sellout.csv")
# Slide21(df,year,quarters,categories)
