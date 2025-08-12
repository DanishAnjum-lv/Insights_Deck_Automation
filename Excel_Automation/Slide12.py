import pandas as pd

def calculate_category_index(df, fiscal_year, quarters, value_column, categories):
    """
    Calculate indices for the specified categories, including special cases like 'NA WHISKEY' and 'TEQUILA'.
    """
    # Filter the data for the given fiscal year and quarters
    df_filtered = df[(df['FISCAL YEAR'] == fiscal_year) & (df['Quarter'].isin(quarters))]

    # Initialize an empty dictionary to store category indices
    category_totals = {}

    for category in categories:
        if category == 'TEQUILA':
            # Sum up values for the subcategories of Tequila
            tequila_subcategories = ['MEZCAL', 'REPOSADO', 'BLANCO', 'ANEJO + OTHERS']
            category_total = df_filtered[df_filtered['New Category'].isin(tequila_subcategories)][value_column].sum()
            total_value = df_filtered[df_filtered['New Category'].isin(tequila_subcategories)]['total value'].sum()

        elif category == 'NA WHISKEY':
            # Sum up values for Whiskey American and Whiskey Canadian
            na_whiskey_subcategories = ['WHISKEY AMERICAN', 'WHISKEY CANADIAN']
            category_total = df_filtered[df_filtered['New Category'].isin(na_whiskey_subcategories)][value_column].sum()
            total_value = df_filtered[df_filtered['New Category'].isin(na_whiskey_subcategories)]['total value'].sum()

        else:
            # Regular categories
            category_total = df_filtered[df_filtered['New Category'] == category][value_column].sum()
            total_value = df_filtered[df_filtered['New Category'] == category]['total value'].sum()

        # Calculate index (if total_value is non-zero to avoid division by zero)
        category_totals[category] = category_total / total_value if total_value != 0 else 0

    return category_totals


def calculate_total_spirits_index(df, fiscal_year, quarters, value_column):
    """
    Calculate the Total Spirits index.
    """
    df_filtered = df[(df['FISCAL YEAR'] == fiscal_year) & (df['Quarter'].isin(quarters))]
    total_value_column = df_filtered[value_column].sum()
    total_total_value = df_filtered['total value'].sum()

    return total_value_column / total_total_value if total_total_value != 0 else 0


def generate_index_comparison(df, quarters, value_column, categories,precovid_year,current_year):
    """
    Generate the final index comparison for the market and PRUSA.
    """
    # Calculate market indices for 2019 and 2024
    market_index_2019 = calculate_category_index(df, precovid_year, quarters, value_column, categories)
    market_index_2024 = calculate_category_index(df, current_year, quarters, value_column, categories)

    # Calculate Total Spirits for the market
    total_spirits_2019 = calculate_total_spirits_index(df, precovid_year, quarters, value_column)
    total_spirits_2024 = calculate_total_spirits_index(df, current_year, quarters, value_column)

    # Calculate PRUSA indices for 2019 and 2024
    df_prusa = df[df['MANUFACTURER_SUPPLIER'] == 'PERNOD RICARD']
    prusa_index_2019 = calculate_category_index(df_prusa, precovid_year, quarters, value_column, categories)
    prusa_index_2024 = calculate_category_index(df_prusa, current_year, quarters, value_column, categories)

    # Calculate Total Spirits for PRUSA
    total_spirits_prusa_2019 = calculate_total_spirits_index(df_prusa, precovid_year, quarters, value_column)
    total_spirits_prusa_2024 = calculate_total_spirits_index(df_prusa, current_year, quarters, value_column)

    # Calculate growth indices
    market_growth = {cat: (market_index_2024[cat] / market_index_2019[cat]) * 100 for cat in categories}
    prusa_growth = {cat: (prusa_index_2024[cat] / prusa_index_2019[cat]) * 100 for cat in categories}

    # Include Total Spirits in the results
    market_growth['Total Spirits'] = (total_spirits_2024 / total_spirits_2019) * 100
    prusa_growth['Total Spirits'] = (total_spirits_prusa_2024 / total_spirits_prusa_2019) * 100

    # Prepare output DataFrame
    final_df = pd.DataFrame([market_growth, prusa_growth], index=['Market', 'PRUSA']).reset_index()
    final_df.rename(columns={'index': 'Category'}, inplace=True)

    # Ensure "Total Spirits" appears as the second column
    columns_order = ['Category', 'Total Spirits'] + [cat for cat in categories if cat != 'Total Spirits']
    final_df = final_df[columns_order]

    return final_df


def Slide12(df,precovid_year,current_year,quarters,categories):
    value_column = 'On Prem Value AP2'

    final_index_comparison = generate_index_comparison(df, quarters, value_column, categories,precovid_year,current_year)

    # Save or display the result
    #New sheet for header & subheader
    header_text = "On-Premise Split by Category – PRUSA vs Market" 
    subheader_text = "FY24 share indexed to FY19 baseline"

    output_path = r"Excel_Templates\Slide12\Slide12.xlsx"

    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        final_index_comparison.to_excel(writer, sheet_name='Sheet1', index=False)
        pd.DataFrame({
            "HEADER_TEXT": [header_text],
            "SUBHEADER_TEXT": [subheader_text]
        }).to_excel(writer, sheet_name='Headers', index=False)
    # print(final_index_comparison)
    print("Sheets exported successfully")

# categories = ['TEQUILA', 'GIN', 'WHISKEY IRISH', 'CORDIALS', 'VODKA', 'SINGLE MALT SCOTCH',
#               'RUM', 'NA WHISKEY', 'COGNAC', 'BLENDED SCOTCH']
# precovid_year=2019
# current_year=2024
# quarters = [1, 2, 3, 4]
# df=pd.read_csv(r"C:\Users\danish.shaik.lv\Documents\PRUSA FY24 H2\Insights Deck Automation\FY18-FY24 H2 Sellout.csv")

# Slide12(df,precovid_year,current_year,quarters,categories)
