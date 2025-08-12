import pandas as pd

def calculate_totals_by_segment(df, year, quarters, column_name):
    """Calculate total values and jumps for the specified year and segment (Off/On Premise)."""
    filtered_df = df[df['FISCAL YEAR'].isin([year, year - 1]) & df['Quarter'].isin(quarters)]
    
    totals = {
        f'FY{year - 1}': filtered_df[filtered_df['FISCAL YEAR'] == year - 1][column_name].sum(),
        f'FY{year}': filtered_df[filtered_df['FISCAL YEAR'] == year][column_name].sum()
    }
    totals['Jump'] = totals[f'FY{year}'] - totals[f'FY{year - 1}']
    return filtered_df, totals

def calculate_brand_jumps_by_segment(filtered_df, year, column_name):
    """Calculate jumps for each brand for the given segment."""
    brand_totals = filtered_df.groupby(['Brand', 'FISCAL YEAR'])[column_name].sum().unstack(fill_value=0)
    brand_totals['Jump'] = brand_totals.get(year, 0) - brand_totals.get(year - 1, 0)
    return brand_totals[(brand_totals.get(year - 1, 0) > 0) & (brand_totals.get(year, 0) > 0)]

def prepare_segment_output(brand_totals, totals, year):
    """Prepare the output table with top 10 winning brands and 'ALL OTHERS' for the segment."""
    top_brands = (
        brand_totals[~brand_totals.index.str.contains('PL')]
        .sort_values(by='Jump', ascending=False)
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
    return pd.DataFrame(output)

def calculate_top_winning_brands(df, year, quarters, column_name):
    """Main function to calculate the top winning brands for a segment."""
    filtered_df, totals = calculate_totals_by_segment(df, year, quarters, column_name)
    brand_totals = calculate_brand_jumps_by_segment(filtered_df, year, column_name)
    return prepare_segment_output(brand_totals, totals, year)

def Slide7(df,year,quarters):
    # Top 10 Winning Brands for Off Premise
    off_premise_table = calculate_top_winning_brands(df, year, quarters, column_name='Off Prem Value AP2')

    # Top 10 Winning Brands for On Premise
    on_premise_table = calculate_top_winning_brands(df, year, quarters, column_name='On Prem Value AP2')

    # Print the outputs
    # print("Top 10 Winning Brands for Off Premise:")
    # print(off_premise_table)

    # print("\nTop 10 Winning Brands for On Premise:")
    # print(on_premise_table)
    #New sheet for header & subheader
    header_text = "Top 10 Winning Brands by Premise ($M)" 
    subheader_text = "FY23-FY24 on-premise and off-premise brand leaders"

    output_path = r"Excel_Templates\Slide7\Slide7.xlsx"
    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        off_premise_table.to_excel(writer, sheet_name='Chart 1', index=False)
        on_premise_table.to_excel(writer, sheet_name='Chart 2', index=False)
        pd.DataFrame({
            "HEADER_TEXT": [header_text],
            "SUBHEADER_TEXT": [subheader_text]
        }).to_excel(writer, sheet_name='Headers', index=False)

    print("Sheets exported successfully!")

# year = 2024
# quarters = [1, 2, 3, 4]

# df=pd.read_csv(r"C:\Users\danish.shaik.lv\Documents\PRUSA FY24 H2\Insights Deck Automation\FY18-FY24 H2 Sellout.csv")
# Slide7(df,year,quarters)
