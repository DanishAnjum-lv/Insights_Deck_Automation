import pandas as pd
from itertools import product



# Helper function to calculate growth rate with special cases for TEQUILA and NA WHISKEY
def calculate_growth_rate(df, year, quarters,categories, manufacturer_supplier=None):
    filtered_df = df[(df['FISCAL YEAR'] == year) & (df['Quarter'].isin(quarters))]
    if manufacturer_supplier:
        filtered_df = filtered_df[filtered_df['MANUFACTURER_SUPPLIER'] == manufacturer_supplier]
    
    category_totals = filtered_df.groupby('New Category')['total value'].sum()

    tequila_value = category_totals.get('MEZCAL', 0) + category_totals.get('REPOSADO', 0) + \
                    category_totals.get('BLANCO', 0) + category_totals.get('ANEJO + OTHERS', 0)
    na_whiskey_value = category_totals.get('WHISKEY AMERICAN', 0) + category_totals.get('WHISKEY CANADIAN', 0)

    result = pd.Series(index=categories, dtype=float)
    result.update(category_totals)  # Update with existing category values
    result['TEQUILA'] = tequila_value
    result['NA WHISKEY'] = na_whiskey_value
    result['Total Spirits'] = filtered_df['total value'].sum()

    result = result.fillna(0)
    return result

def calculate_growth_for_years(df, year, quarters,categories):
    growth_results = []
    
    for year in [year-1, year]:
        all_totals_prev = calculate_growth_rate(df, year=year - 1, quarters=quarters,categories=categories)
        all_totals_curr = calculate_growth_rate(df, year=year, quarters=quarters,categories=categories)
        all_gr = ((all_totals_curr - all_totals_prev) / all_totals_prev).fillna(0) * 100

        prusa_totals_prev = calculate_growth_rate(df, year=year - 1, quarters=quarters, manufacturer_supplier='PERNOD RICARD',categories=categories)
        prusa_totals_curr = calculate_growth_rate(df, year=year, quarters=quarters, manufacturer_supplier='PERNOD RICARD',categories=categories)
        prusa_gr = ((prusa_totals_curr - prusa_totals_prev) / prusa_totals_prev).fillna(0) * 100

        gtm = prusa_gr - all_gr
        growth_results.append(gtm)

    final_output_formatted = pd.DataFrame({
        # 'Category': ['FY22', 'FY23'],
        'Category': [f'FY{str(year-1)[-2:]}', f'FY{str(year)[-2:]}'],
        'Total Spirits': [
            growth_results[0]['Total Spirits'],
            growth_results[1]['Total Spirits']
        ]
    })

    for category in categories:
        final_output_formatted[category] = [
            growth_results[0][category],
            growth_results[1][category]
        ]
    
    return final_output_formatted

def calculate_category_metrics(df, year, quarters, category):
    metrics = {}

    metrics['Share of PRUSA (TOTAL)'] = calculate_share_of_prusa(df, year, quarters, category)
    metrics[f'FY{str(year)[-2:]} MKT Growth'] = calculate_growth_rate1(df, year, quarters, category)
    metrics[f'FY{str(year)[-2:]} PRUSA Growth'] = calculate_growth_rate1(df, year, quarters, category, manufacturer_supplier='PERNOD RICARD')
    metrics['PRUSA Market Share (TOTAL)'] = calculate_prusa_market_share(df, year, quarters, category)
    
    return metrics

# Helper function to calculate Growth Rate for a given category, year, and quarters
def calculate_growth_rate1(df, year, quarters, category, manufacturer_supplier=None):
    current_value = calculate_total_value(df, year, quarters, category, manufacturer_supplier)
    previous_value = calculate_total_value(df, year - 1, quarters, category, manufacturer_supplier)
    growth_rate1 = ((current_value / previous_value - 1) * 100) if previous_value != 0 else 0
    return f"{growth_rate1:.1f}%" 

def calculate_share_of_prusa(df, year, quarters, category):
    prusa_value = calculate_total_value(df, year, quarters, category, manufacturer_supplier='PERNOD RICARD')
    all_value = df[
        (df['FISCAL YEAR'] == year) & 
        (df['Quarter'].isin(quarters)) & 
        (df['MANUFACTURER_SUPPLIER'] == 'PERNOD RICARD')
    ]['total value'].sum()
    prusa_share = (prusa_value / all_value) if all_value != 0 else 0
    return f"{prusa_share:.1f}%" 

def calculate_total_value(df, year, quarters, category, manufacturer_supplier=None):
    filter_conditions = (
        (df['FISCAL YEAR'] == year) & 
        (df['Quarter'].isin(quarters))
    )
    
    if category == 'TEQUILA':
        tequila_subcategories = ['MEZCAL', 'REPOSADO', 'BLANCO', 'ANEJO + OTHERS']
        filter_conditions &= (df['New Category'].isin(tequila_subcategories))
    elif category == 'NA WHISKEY':
        na_whiskey_subcategories = ['WHISKEY AMERICAN', 'WHISKEY CANADIAN']
        filter_conditions &= (df['New Category'].isin(na_whiskey_subcategories))
    else:
        filter_conditions &= (df['New Category'] == category)
    
    if manufacturer_supplier:
        filter_conditions &= (df['MANUFACTURER_SUPPLIER'] == manufacturer_supplier)

    return df[filter_conditions]['total value'].sum() * 100  

def calculate_prusa_market_share(df, year, quarters, category):
    prusa_value = calculate_total_value(df, year, quarters, category, manufacturer_supplier='PERNOD RICARD')
    total_value = calculate_total_value(df, year, quarters, category)
    market_share = (prusa_value / total_value) * 100 if total_value != 0 else 0
    return f"{market_share:.1f}%" 

def calculate_jameson_growth(df, year, quarters, brand='JAMESON'):
    jameson_categories = ['WHISKEY AMERICAN', 'WHISKEY CANADIAN', 'WHISKEY IRISH']

    jameson_totals_prev = df[(df['FISCAL YEAR'] == year-1) & (df['New Brand'] == brand)]['total value'].sum()
    jameson_totals_curr = df[(df['FISCAL YEAR'] == year) & (df['New Brand'] == brand)]['total value'].sum()
    jameson_gr = ((jameson_totals_curr - jameson_totals_prev) / jameson_totals_prev) * 100 if jameson_totals_prev else 0

    na_irish_totals_prev = df[(df['FISCAL YEAR'] == year-1) & 
                              (df['New Category'].isin(jameson_categories))]['total value'].sum()
    na_irish_totals_curr = df[(df['FISCAL YEAR'] == year) & 
                              (df['New Category'].isin(jameson_categories))]['total value'].sum()
    na_irish_gr = ((na_irish_totals_curr - na_irish_totals_prev) / na_irish_totals_prev) * 100 if na_irish_totals_prev else 0

    growth_rate_difference = jameson_gr - na_irish_gr

    jameson_output = pd.DataFrame({
        'Category': ['JAMESON', 'NA+Irish', 'Difference'],
        'Growth Rate (%)': [jameson_gr, na_irish_gr, growth_rate_difference]
    })

    return jameson_output

# Main function to execute all calculations and export results
def Slide5(df, year, quarters,categories):
    final_output_formatted = calculate_growth_for_years(df, year, quarters,categories)
    # final_output = pd.DataFrame(columns=[ 
    #     'Category', 'Share of PRUSA (TOTAL)', 'FY23 MKT Growth',
    #     'FY23 PRUSA Growth', 'PRUSA Market Share (TOTAL)'
    # ])
    final_output = pd.DataFrame(columns=[
    'Category',
    'Share of PRUSA (TOTAL)',
    f'FY{str(year)[-2:]} MKT Growth',
    f'FY{str(year)[-2:]} PRUSA Growth',
    'PRUSA Market Share (TOTAL)'
    ])

    for category in categories:
        if category == 'Total Spirits':
            continue
        metrics = calculate_category_metrics(df, year, quarters, category)
        metrics['Category'] = category
        final_output = pd.concat([final_output, pd.DataFrame([metrics])], ignore_index=True)

    final_output.set_index('Category', inplace=True)
    final_output = final_output.T
    final_output.reset_index(inplace=True)

    jameson_output = calculate_jameson_growth(df, year, quarters)

    #New sheet for header & subheader
    header_text = "PRUSA vs Market: Category Growth & Share" 
    subheader_text = "FY23–FY24 market share, growth, and value gap by category"

    # Export to Excel
    output_path = r"Excel_Templates\Slide5\Slide5.xlsx"
    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        final_output_formatted.to_excel(writer, sheet_name='Chart 1', index=False)
        final_output.to_excel(writer, sheet_name='Table 1', index=False)
        jameson_output.to_excel(writer, sheet_name='Jameson Callout', index=False)
        pd.DataFrame({
            "HEADER_TEXT": [header_text],
            "SUBHEADER_TEXT": [subheader_text]
        }).to_excel(writer, sheet_name='Headers', index=False)

    # print(final_output_formatted)
    # print(final_output)
    # print(jameson_output)



    print("Sheets exported successfully!")


# Call main function with your dataframe (df), year, and quarters
# year = 2023
# quarters = [1, 2, 3, 4]
# # Define the categories list
# categories = ['Total Spirits','WHISKEY IRISH', 'VODKA', 'CORDIALS', 'RUM', 'SINGLE MALT SCOTCH', 
#               'GIN', 'NA WHISKEY', 'TEQUILA', 'BLENDED SCOTCH', 'COGNAC', 'RTD']

# df=pd.read_csv(r"C:\Users\danish.shaik.lv\Documents\PRUSA FY24 H2\Insights Deck Automation\FY18-FY24 H2 Sellout.csv")

# Slide5(df, year, quarters,categories)  # Uncomment and pass actual df when executing

