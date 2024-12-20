import pandas as pd
import numpy as np

def calculate_state_growth(df, year_fy23, year_fy24, supplier_name="PERNOD RICARD"):
    """
    Calculate growth percentages between FY23 and FY24, grouped by states, 
    for the market and PRUSA (Pernod Ricard) supplier.

    Parameters:
    - df: DataFrame containing the data.
    - year_fy23: Fiscal year 2023.
    - year_fy24: Fiscal year 2024.
    - supplier_name: Name of the supplier to filter data (default: 'PERNOD RICARD').

    Returns:
    - DataFrame in the specified format with rows for market and PRUSA growth percentages by state.

    """
    # Define the list of states to include
    # required_states = ['CA', 'TX', 'FL', 'NY', 'IL', 'NJ', 'MI', 'GA', 'PA', 'CO', 'OH', 'MA']
        # Step 2: Get the top 10 states by total value
    required_states = (df.groupby('GEOGRAPHY')['total value'].sum().nlargest(12).index.tolist())

    
    # Filter data for the relevant years
    df_fy23 = df[df['FISCAL YEAR'] == year_fy23]
    df_fy24 = df[df['FISCAL YEAR'] == year_fy24]

    # Group by state and sum the values for both years
    state_values_fy23 = df_fy23.groupby('GEOGRAPHY')['total value'].sum().reset_index()
    state_values_fy24 = df_fy24.groupby('GEOGRAPHY')['total value'].sum().reset_index()

    # Filter data for PRUSA
    df_fy23_prusa = df_fy23[df_fy23['MANUFACTURER_SUPPLIER'] == supplier_name]
    df_fy24_prusa = df_fy24[df_fy24['MANUFACTURER_SUPPLIER'] == supplier_name]

    # Group by state and sum the values for PRUSA
    prusa_values_fy23 = df_fy23_prusa.groupby('GEOGRAPHY')['total value'].sum().reset_index()
    prusa_values_fy24 = df_fy24_prusa.groupby('GEOGRAPHY')['total value'].sum().reset_index()

    # Merge FY23 and FY24 data for the market
    merged_state_values = pd.merge(
        state_values_fy23, state_values_fy24, on='GEOGRAPHY', suffixes=('_FY23', '_FY24')
    )
    
    # Merge FY23 and FY24 data for PRUSA
    merged_prusa_values = pd.merge(
        prusa_values_fy23, prusa_values_fy24, on='GEOGRAPHY', suffixes=('_PRUSA_FY23', '_PRUSA_FY24')
    )

    # Calculate growth percentages for the market and PRUSA
    merged_state_values['MKT Growth %'] = (
        (merged_state_values['total value_FY24'] / merged_state_values['total value_FY23'].replace(0, np.nan)) - 1
    ) * 100
    merged_prusa_values['PRUSA Growth %'] = (
        (merged_prusa_values['total value_PRUSA_FY24'] / merged_prusa_values['total value_PRUSA_FY23'].replace(0, np.nan)) - 1
    ) * 100

    # Fill missing states with 0 for PRUSA
    all_states = merged_state_values['GEOGRAPHY']
    merged_prusa_values = pd.merge(
        pd.DataFrame({'GEOGRAPHY': all_states}),
        merged_prusa_values,
        on='GEOGRAPHY',
        how='left'
    ).fillna(0)

    # Filter only the required states
    merged_state_values = merged_state_values[merged_state_values['GEOGRAPHY'].isin(required_states)]
    merged_prusa_values = merged_prusa_values[merged_prusa_values['GEOGRAPHY'].isin(required_states)]


    # Pivot the data for the desired format
    market_row = pd.DataFrame(
        merged_state_values[['GEOGRAPHY', 'MKT Growth %']].set_index('GEOGRAPHY').T
    )
    market_row['Category'] = 'MKT'
    
    prusa_row = pd.DataFrame(
        merged_prusa_values[['GEOGRAPHY', 'PRUSA Growth %']].set_index('GEOGRAPHY').T
    )
    prusa_row['Category'] = 'PRUSA'

    # Combine rows
    result = pd.concat([market_row, prusa_row], axis=0)
    result = result.rename_axis(None, axis=1).reset_index(drop=True)
    
    # Add total US growth for market and PRUSA
    total_us_growth_market = (
        (merged_state_values['total value_FY24'].sum() / merged_state_values['total value_FY23'].sum() - 1) * 100
    )
    total_us_growth_prusa = (
    ((merged_prusa_values['total value_PRUSA_FY24'].sum()) / (merged_prusa_values['total value_PRUSA_FY23'].sum()) - 1) * 100
    )
    
    result['Total US'] = [total_us_growth_market, total_us_growth_prusa]
    result = result.rename_axis(None, axis=1).reset_index(drop=True)
    
    return result


import pandas as pd

def calculate_top_brands_contribution_with_decline(df, year, quarters, supplier_name="PERNOD RICARD"):
    # Initialize dictionaries to store top growth and decline brands for each state
    growth_result = {}
    decline_result = {}

    df_filtered = df[(df['MANUFACTURER_SUPPLIER'] == supplier_name) & (df['FISCAL YEAR'] == year) & (df['Quarter'].isin(quarters))]
    
    # Step 2: Get the top 10 states by total value
    top_states = (df_filtered.groupby('GEOGRAPHY')['total value'].sum().nlargest(12).index.tolist())

    # Loop through each top state
    for state in top_states:
        # Filter data for the state and supplier for FY24 and FY23
        df_2024 = df[(df['GEOGRAPHY'] == state) &  (df['FISCAL YEAR'] == year) & (df['Quarter'].isin(quarters)) & (df['MANUFACTURER_SUPPLIER'] == supplier_name)]
        df_2023 = df[(df['GEOGRAPHY'] == state) & (df['FISCAL YEAR'] == (year - 1)) & (df['Quarter'].isin(quarters)) & (df['MANUFACTURER_SUPPLIER'] == supplier_name)]

        # Calculate total value jump for the state
        total_jump_2024 = df_2024['total value'].sum()
        total_jump_2023 = df_2023['total value'].sum()
        total_value_jump = total_jump_2024 - total_jump_2023

        if total_value_jump == 0:
            growth_result[state] = ["No Growth"]
            decline_result[state] = ["No Decline"]
            continue

        # Calculate value jump for each brand
        brands_2024 = df_2024.groupby('Brand')['total value'].sum()
        brands_2023 = df_2023.groupby('Brand')['total value'].sum()

        # Merge the brand data and calculate value jump
        brand_jump = brands_2024.subtract(brands_2023, fill_value=0).reset_index()
        brand_jump.columns = ['Brand', 'Value Jump']

        # Add 2024 and 2023 values to the DataFrame for filtering
        brand_jump = brand_jump.merge(brands_2024.reset_index().rename(columns={'total value': '2024 Value'}), on='Brand', how='left')
        brand_jump = brand_jump.merge(brands_2023.reset_index().rename(columns={'total value': '2023 Value'}),on='Brand',how='left')

        # Filter brands with valid values in 2023 and 2024
        brand_jump = brand_jump[
            (brand_jump['2024 Value'] > 0) | (brand_jump['2023 Value'] > 0)
        ]

        # Calculate growth and decline contributions
        brand_jump['Contribution'] = brand_jump['Value Jump'] / total_value_jump

        # Sort for growth and decline
        growth_brands = brand_jump[brand_jump['Value Jump'] > 0].sort_values(by='Contribution', ascending=False).head(3)
        decline_brands = brand_jump[brand_jump['Value Jump'] < 0].sort_values(by='Contribution').head(3)

        growth_result[state] = growth_brands['Brand'].tolist() if not growth_brands.empty else ["No Growth"]
        decline_result[state] = decline_brands['Brand'].tolist() if not decline_brands.empty else ["No Decline"]

    # Create a DataFrame to display the results
    output = pd.DataFrame(columns=['Metric'] + top_states)

    # Add "Growth Brands" row
    growth_brands_row = ['Growth Brands']
    for state in top_states:
        if state in growth_result:
            brands = growth_result[state]
            growth_brands_row.append(", ".join(brands))
        else:
            growth_brands_row.append("No Growth")
    output.loc[0] = growth_brands_row

    # Add "Declining Brands" row
    declining_brands_row = ['Declining Brands']
    for state in top_states:
        if state in decline_result:
            brands = decline_result[state]
            declining_brands_row.append(" ,".join(brands))
        else:
            declining_brands_row.append("No Decline")
    output.loc[1] = declining_brands_row

    # Return the resulting DataFrame
    return output

def calculate_supplier_share_ratio_table(df, supplier_col, state_col, value_col, supplier_name="PERNOD RICARD"):
    """
    Calculate the supplier share ratio for each state and format it in a structured table.

    Parameters:
    df (pd.DataFrame): Input DataFrame with relevant data.
    supplier_col (str): Column name for suppliers.
    state_col (str): Column name for states.
    value_col (str): Column name for sales values.
    supplier_name (str): Name of the supplier to calculate the ratio for.

    Returns:
    pd.DataFrame: A DataFrame formatted with states as columns and the share ratio as rows.
    """

        # Identify the top 12 states by total value
    top_states = (
        df.groupby(state_col)[value_col]
        .sum()
        .nlargest(12)
        .index.tolist()
    )

    # Filter the DataFrame for top states
    df_filtered = df[df[state_col].isin(top_states)]

    
    # Calculate total value by state for all suppliers
    state_totals = df.groupby(state_col)[value_col].sum().rename("State Total").reset_index()

    # Calculate total value for the entire US for all suppliers
    us_total = df[value_col].sum()

    # Calculate the supplier's total value by state
    supplier_state_totals = (
        df[df[supplier_col] == supplier_name]
        .groupby(state_col)[value_col]
        .sum()
        .rename("Supplier State Total")
        .reset_index()
    )

    # Calculate the supplier's total value for the entire US
    supplier_us_total = df[df[supplier_col] == supplier_name][value_col].sum()

    # Merge state totals with supplier totals
    merged_df = state_totals.merge(supplier_state_totals, on=state_col, how="left").fillna(0)

    # Calculate state-level share for the supplier
    merged_df["Supplier Share in State"] = merged_df["Supplier State Total"] / merged_df["State Total"]

    # Calculate US-level share for the supplier
    us_share = supplier_us_total / us_total

    # Calculate the ratio
    merged_df["Share Ratio"] = (merged_df["Supplier Share in State"] / us_share)*100

    # Pivot to restructure the table
    result_df = merged_df.pivot_table(
        index=None, columns=state_col, values="Share Ratio", aggfunc="first"
    ).reset_index(drop=True)

    # Add a row heading for the share ratio
    result_df.insert(0, "Share Ratio", ["Supplier Share Ratio"])

    return result_df

def calculate_gap_to_market_percentage(df, supplier_col, state_col, value_col, supplier_name="PERNOD RICARD"):
    """
    Calculate the gap to market in percentage for a specific supplier in the top 12 states.

    Parameters:
    df (pd.DataFrame): Input DataFrame with relevant data.
    supplier_col (str): Column name for suppliers.
    state_col (str): Column name for states (e.g., 'GEOGRAPHY').
    value_col (str): Column name for sales values (e.g., 'total value').
    supplier_name (str): Name of the supplier to calculate the gap for.

    Returns:
    pd.DataFrame: A DataFrame formatted with top states as columns and the gap to market as rows in percentage.
    """
    # Identify the top 12 states by total value
    top_states = (
        df.groupby(state_col)[value_col]
        .sum()
        .nlargest(12)
        .index.tolist()
    )

    # Filter the DataFrame for top states
    df_filtered = df[df[state_col].isin(top_states)]

    # Calculate total value by state for all suppliers in top states
    state_totals = df_filtered.groupby(state_col)[value_col].sum().rename("State Total").reset_index()

    # Calculate total value for the entire US for all suppliers
    us_total = df[value_col].sum()

    # Calculate the supplier's total value by state in top states
    supplier_state_totals = (
        df_filtered[df_filtered[supplier_col] == supplier_name]
        .groupby(state_col)[value_col]
        .sum()
        .rename("Supplier State Total")
        .reset_index()
    )

    # Calculate the supplier's total value for the entire US
    supplier_us_total = df[df[supplier_col] == supplier_name][value_col].sum()

    # Merge state totals with supplier totals
    merged_df = state_totals.merge(supplier_state_totals, on=state_col, how="left").fillna(0)

    # Calculate state-level share for the supplier
    merged_df["Supplier Share in State"] = merged_df["Supplier State Total"] / merged_df["State Total"]

    # Calculate US-level share for the supplier
    us_share = supplier_us_total / us_total

    # Calculate the gap to market in percentage
    merged_df["Gap to Market (%)"] = (merged_df["Supplier Share in State"] - us_share) * 100

    # Pivot to restructure the table
    result_df = merged_df.pivot_table(
        index=None, columns=state_col, values="Gap to Market (%)", aggfunc="first"
    ).reset_index(drop=True)

    # Add a row heading for the gap to market
    result_df.insert(0, "Metric", ["Gap to Market (%)"])

    return result_df

# Combine the outputs into a single DataFrame with proper formatting
def combine_metrics(shares_and_growth, supplier_share_ratio, gap_to_market_percentage_table, top_states):
    # Create a new DataFrame with column headers
    combined_df = pd.DataFrame(columns=['Metric'] + top_states)

    # Add "Supplier Share Ratio" row
    supplier_share_ratio_row = ['PRUSA Index']
    for state in top_states:
        if state in supplier_share_ratio.columns:
            ratio = supplier_share_ratio[state].values[0]
            supplier_share_ratio_row.append(ratio)
        else:
            supplier_share_ratio_row.append("N/A")
    combined_df.loc[len(combined_df)] = supplier_share_ratio_row
    
    # Add "Growth Brands" row
    growth_brands_row = ['Growth Brands']
    for state in top_states:
        if state in shares_and_growth.loc[shares_and_growth['Metric'] == 'Growth Brands'].columns:
            brands = shares_and_growth.loc[shares_and_growth['Metric'] == 'Growth Brands', state].values[0]
            growth_brands_row.append(brands)
        else:
            growth_brands_row.append("No Growth")
    combined_df.loc[len(combined_df)] = growth_brands_row
    
    # Add "Declining Brands" row
    declining_brands_row = ['Declining Brands']
    for state in top_states:
        if state in shares_and_growth.loc[shares_and_growth['Metric'] == 'Declining Brands'].columns:
            brands = shares_and_growth.loc[shares_and_growth['Metric'] == 'Declining Brands', state].values[0]
            declining_brands_row.append(brands)
        else:
            declining_brands_row.append("No Decline")
    combined_df.loc[len(combined_df)] = declining_brands_row
    

    
    # Add "Gap to Market (%)" row
    gap_to_market_row = ['Gap to Market (%)']
    for state in top_states:
        if state in gap_to_market_percentage_table.columns:
            gap = gap_to_market_percentage_table[state].values[0]
            gap_to_market_row.append(gap)
        else:
            gap_to_market_row.append("N/A")
    combined_df.loc[len(combined_df)] = gap_to_market_row
    
    return combined_df


def Slide17(df,precovid_year,current_year,quarters,categories):
    
    # Calculate the Off-Premise Gap to Market for CY23 and CY22
    gap_to_market = calculate_state_growth(df, 2023, 2024,supplier_name="PERNOD RICARD")
    
    # Calculate the Share and Growth metrics for CY23, CY22, and Pernod Ricard (PRUSA)
    shares_and_growth = calculate_top_brands_contribution_with_decline(df, year, quarters,supplier_name="PERNOD RICARD")
    
    supplier_share_ratio = calculate_supplier_share_ratio_table(
        df,
        supplier_col="MANUFACTURER_SUPPLIER",
        state_col="GEOGRAPHY",
        value_col="total value",
        supplier_name="PERNOD RICARD"
    )
    
    # Assuming 'df' is your DataFrame
    gap_to_market_percentage_table = calculate_gap_to_market_percentage(
        df,
        supplier_col="MANUFACTURER_SUPPLIER",
        state_col="GEOGRAPHY",
        value_col="total value",
        supplier_name="PERNOD RICARD"
    )
    top_states = (df.groupby('GEOGRAPHY')['total value'].sum().nlargest(12).index.tolist())
        
    # Generate the combined DataFrame
    combined_df = combine_metrics(
        shares_and_growth=shares_and_growth,
        supplier_share_ratio=supplier_share_ratio,
        gap_to_market_percentage_table=gap_to_market_percentage_table,
        top_states=top_states
    )
    
    # Save the combined DataFrame to Excel
    output_path = r"Excel_Templates\\Slide17\\Slide17.xlsx"
    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        gap_to_market.to_excel(writer, sheet_name='Value growth')
        combined_df.to_excel(writer, sheet_name='brands', index=False)
    
    print(f"Excel file has been saved at: {output_path}")


# Load the dataset
# file_path = "C:\\Users\\divyashish.s.lv\\Downloads\\FY18-FY24 H2 Sellout.csv"
# df = pd.read_csv(file_path)
curre_year=2024
prec_year = 2023
quarters=[1,2,3,4]
Slide17(df,curre_year,prev_year,quarters)