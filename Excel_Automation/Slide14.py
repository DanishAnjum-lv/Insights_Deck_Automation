import pandas as pd

# Function to calculate supplier metrics
def calculate_supplier_metrics(df,selected_suppliers):
    # Debugging: Ensure dataset is loaded correctly
    print("Dataset Columns:", df.columns)
    
    # Filter the dataset to only include the selected suppliers
    df = df[df['MANUFACTURER_SUPPLIER'].isin(selected_suppliers)]

    # Filter by fiscal year and calculate On-Premise and Off-Premise Split as percentages
    def calculate_split(df, year):
        filtered_df = df[df['FISCAL YEAR'] == year]
        if filtered_df.empty:
            print(f"No data found for fiscal year {year}.")
            return pd.DataFrame(columns=['MANUFACTURER_SUPPLIER', 'On_Prem_Split', 'Off_Prem_Split'])
        split_df = (
            filtered_df.groupby('MANUFACTURER_SUPPLIER')[['On Prem Value AP2', 'Off Prem Value AP2']]
            .sum()
            .reset_index()
        )
        # Calculate the splits as percentages
        split_df['On_Prem_Split'] = (split_df['On Prem Value AP2'] / (split_df['On Prem Value AP2'] + split_df['Off Prem Value AP2'])) * 100
        split_df['Off_Prem_Split'] = (split_df['Off Prem Value AP2'] / (split_df['On Prem Value AP2'] + split_df['Off Prem Value AP2'])) * 100
        return split_df[['MANUFACTURER_SUPPLIER', 'On_Prem_Split', 'Off_Prem_Split']]

    # Calculate splits for FY19 and FY24
    split_fy19 = calculate_split(df, 2019)
    split_fy24 = calculate_split(df, 2024)

    # Merge splits for FY19 and FY24
    merged_splits = split_fy24.merge(split_fy19, on='MANUFACTURER_SUPPLIER', how='left', suffixes=('_FY24', '_FY19'))
    
    # Calculate Off-Premise Split Index
    merged_splits['Off-Premise Split Index'] = merged_splits['Off_Prem_Split_FY24'] / merged_splits['Off_Prem_Split_FY19']* 100

    
    # Optionally round to one decimal place
    merged_splits['Off-Premise Split Index'] = merged_splits['Off-Premise Split Index'].round(1)

    # Calculate Off-Premise Supplier Share for FY24 (as percentage)
    filtered_fy24 = df[df['FISCAL YEAR'] == 2024]
    supplier_share = (
        filtered_fy24.groupby('MANUFACTURER_SUPPLIER')['Off Prem Value AP2']
        .sum()
        .reset_index()
    )
    total_off_prem = supplier_share['Off Prem Value AP2'].sum()
    supplier_share['Off-Premise Supplier Share FY24'] = (
        (supplier_share['Off Prem Value AP2'] / total_off_prem) * 100  # Converted to percentage
    )

    # Calculate Share Point Change vs FY23 for Off-Premise
    filtered_fy23 = df[df['FISCAL YEAR'] == 2023]
    share_fy23 = (
        filtered_fy23.groupby('MANUFACTURER_SUPPLIER')['Off Prem Value AP2']
        .sum()
        .reset_index()
    )
    total_off_prem_fy23 = share_fy23['Off Prem Value AP2'].sum()
    share_fy23['Share FY23'] = share_fy23['Off Prem Value AP2'] / total_off_prem_fy23 * 100

    supplier_share = supplier_share.merge(share_fy23[['MANUFACTURER_SUPPLIER', 'Share FY23']], on='MANUFACTURER_SUPPLIER', how='left')
    supplier_share['Share Point Change vs FY23'] = (
        supplier_share['Off-Premise Supplier Share FY24'] - supplier_share['Share FY23']
    )

    # Combine results
    final_df = supplier_share.merge(merged_splits, on='MANUFACTURER_SUPPLIER', how='left')
    final_df = final_df[[
        'MANUFACTURER_SUPPLIER', 'Off-Premise Supplier Share FY24', 'Share Point Change vs FY23',
        'Off-Premise Split Index', 'Off_Prem_Split_FY19', 'Off_Prem_Split_FY24'
    ]]

    # Rename columns for clarity
    final_df.columns = [
        'Supplier', 'Off-Premise Supplier Share FY24', 'Share Point Change vs FY23',
        'Off-Premise Split Index', 'Off-Premise Split FY19', 'Off-Premise Split FY24'
    ]

    # Add total supplier row for Off-Premise
    total_row = {
        'Supplier': 'Total Supplier',
        'Off-Premise Supplier Share FY24': final_df['Off-Premise Supplier Share FY24'].sum(),
        'Share Point Change vs FY23': None,
        'Off-Premise Split Index': None,
        'Off-Premise Split FY19': None,
        'Off-Premise Split FY24': None
    }
    final_df = pd.concat([final_df, pd.DataFrame([total_row])], ignore_index=True)

    # final_df = final_df.set_index('Supplier')
    # final_df = final_df.reindex(selected_suppliers + ['Total Supplier'], fill_value="N/A").reset_index()

    numeric_cols = final_df.select_dtypes(include=['float64', 'int64']).columns
    final_df[numeric_cols] = final_df[numeric_cols].round(1)

    final_df = final_df.T

    return final_df

# Load dataset
def Slide14(df,suppliers):

    # suppliers = ['DIAGEO', 'PERNOD RICARD', 'BACARDI', 'FIFTH GENERATION', 'SAZERAC', 'BEAM SUNTORY', 'BROWN-FORMAN',
    #      'PROXIMO', 'CAMPARI', 'HEAVEN HILL', 'MOET & HENNESSY', 'E&J GALLO', 'WILLIAM GRANT', 'REMY COINTREAU', 'CONSTELLATION']

    # Process data
    final_df = calculate_supplier_metrics(df,suppliers)
    
    # Save the output to the same folder
    output_path = r"Insights_Deck_Automation\Excel_Templates\Slide14\Slide14.xlsx"
    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        # Write the Gap to Market sheet
        final_df.to_excel(writer, sheet_name='Table 1')
    
    print(f"Output saved to {output_path}")
    
# file_path = "C:\\Users\\divyashish.s.lv\\Downloads\\FY18-FY24 H2 Sellout.csv"
# df = pd.read_csv(file_path)

# Filter specific suppliers

# df = pd.read_csv(r"Insights_Deck_Automation\Sellout_files\Aggregated_sellout.csv")

# Slide14(df)