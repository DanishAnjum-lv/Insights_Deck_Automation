import pandas as pd
import numpy as np
def calculate_totals(df, year, quarters):
    """Calculate total values and jumps for the specified year and the year before."""
    filtered_df = df[df['FISCAL YEAR'].isin([year, year - 1]) & df['Quarter'].isin(quarters)]
    
    totals = {
        f'FY{year - 1}': filtered_df[filtered_df['FISCAL YEAR'] == year - 1]['total value'].sum(),
        f'FY{year}': filtered_df[filtered_df['FISCAL YEAR'] == year]['total value'].sum()
    }
    totals['Jump'] = totals[f'FY{year}'] - totals[f'FY{year - 1}']
    return filtered_df, totals

def calculate_brand_jumps(filtered_df, year):
    """Calculate jumps for each brand."""
    brand_totals = filtered_df.groupby(['Brand', 'FISCAL YEAR'])['total value'].sum().unstack(fill_value=0)
    brand_totals['Jump'] = brand_totals.get(year, 0) - brand_totals.get(year - 1, 0)
    return brand_totals[(brand_totals.get(year - 1, 0) > 0) & (brand_totals.get(year, 0) > 0)]

def prepare_output(brand_totals, totals, year, sort_order):
    """Prepare the output table with top 10 brands and 'ALL OTHERS'."""
    top_brands = (
        brand_totals[~brand_totals.index.str.contains('PL')]
        .sort_values(by='Jump', ascending=(sort_order == 'ascending'))
        .head(10)
    )
    all_others_jump = totals['Jump'] - top_brands['Jump'].sum()
    
    output = {
        'Category': [' '],
        f'FY{year - 1}': [totals[f'FY{year - 1}']],
        **{brand: [jump] for brand, jump in top_brands['Jump'].items()},
        'ALL OTHERS': [all_others_jump],
        f'FY{year}': [totals[f'FY{year}']]
    }



    

    # output = {
    #     'Category': [' '],
    #     f'FY{year - 1}': [int(totals[f'FY{year - 1}'] // 1_000_000)],
    #     **{brand: [int(jump // 1_000_000)] for brand, jump in top_brands['Jump'].items()},
    #     'ALL OTHERS': [int(all_others_jump // 1_000_000)],
    #     f'FY{year}': [int(totals[f'FY{year}'] // 1_000_000)]
    # }


    

    return pd.DataFrame(output)

def calculate_top_jumps(df, year, quarters, sort_order):
    """Main function to calculate the top jumps table."""
    filtered_df, totals = calculate_totals(df, year, quarters)
    brand_totals = calculate_brand_jumps(filtered_df, year)
    return prepare_output(brand_totals, totals, year, sort_order)

def Slide6(df,year,quarters):
    # Top 10 Brands by Descending Jump
    winning_brands = calculate_top_jumps(df, year, quarters, sort_order='descending')

    # Top 10 Brands by Ascending Jump
    losing_brands = calculate_top_jumps(df, year, quarters, sort_order='ascending')

    # Print the outputs
    # print("Top 10 Winning Brands:")
    # print(winning_brands)

    # print("\nTop 10 Losing Brands:")
    # print(losing_brands)
    #New sheet for header & subheader
    header_text = "Top 10 Winning & Losing Brands ($M)" 
    subheader_text = "FY23-FY24 brand performance leaders and decliners"

    output_path = r"Excel_Templates\Slide6\Slide6.xlsx"
    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        winning_brands.to_excel(writer, sheet_name='Chart 1', index=False)
        losing_brands.to_excel(writer, sheet_name='Chart 2', index=False)
        pd.DataFrame({
            "HEADER_TEXT": [header_text],
            "SUBHEADER_TEXT": [subheader_text]
        }).to_excel(writer, sheet_name='Headers', index=False)

    print("Sheets exported successfully!")

# year = 2024
# quarters = [1, 2, 3, 4]

# df=pd.read_csv(r"C:\Users\danish.shaik.lv\Documents\PRUSA FY24 H2\Insights Deck Automation\FY18-FY24 H2 Sellout.csv")
# Slide6(df,year,quarters)
