import pandas as pd

# Step 1: Get top 40 brands based on total value
def get_top_40_brands(df, year, quarters):
    fy_current = df[(df['FISCAL YEAR'] == year) & (df['Quarter'].isin(quarters))]
    top_40_brands = (
        fy_current
        .groupby('Brand', as_index=False)['total value']
        .sum()
        .sort_values(by='total value', ascending=False)
        .head(40)
    )
    return top_40_brands['Brand'].tolist()  # Return as a list to preserve order

# Step 2: Find the most contributing price tier for a brand
def get_top_price_tier(df, brand, year, quarters):
    filtered_data = df[
        (df['FISCAL YEAR'] == year) & 
        (df['Quarter'].isin(quarters)) & 
        (df['Brand'] == brand)
    ]
    top_price_tier = (
        filtered_data
        .groupby('Nielsen Syndicated Price Tier', as_index=False)['total value']
        .sum()
        .sort_values(by='total value', ascending=False)
        .iloc[0]['Nielsen Syndicated Price Tier']
    )
    return top_price_tier

# Step 3: Calculate X-axis and Y-axis for a brand and its top price tier
def calculate_x_y_values(df, brand, price_tier, year, quarters):
    # Filter data for the specific brand and price tier
    fy_current = df[
        (df['FISCAL YEAR'] == year) & 
        (df['Quarter'].isin(quarters)) & 
        (df['Brand'] == brand) & 
        (df['Nielsen Syndicated Price Tier'] == price_tier)
    ]
    fy_previous = df[
        (df['FISCAL YEAR'] == year - 1) & 
        (df['Quarter'].isin(quarters)) & 
        (df['Brand'] == brand) & 
        (df['Nielsen Syndicated Price Tier'] == price_tier)
    ]
    
    # Calculate X-axis (total value) and Y-axis (growth rate)
    total_value_current = fy_current['total value'].sum()
    total_value_previous = fy_previous['total value'].sum()
    growth_rate = ((total_value_current / total_value_previous) - 1) * 100 if total_value_previous != 0 else 0
    
    return total_value_current, growth_rate

# Step 4: Combine everything
def Slide8(df, year, quarters):
    # Step 4.1: Get the ordered top 40 brands
    top_40_brands = get_top_40_brands(df, year, quarters)
    results = []

    for brand in top_40_brands:
        # Find the most contributing price tier
        top_price_tier = get_top_price_tier(df, brand, year, quarters)
        
        # Calculate X-axis and Y-axis values
        x_value, y_value = calculate_x_y_values(df, brand, top_price_tier, year, quarters)
        
        # Append the result
        results.append({
            'Brand': brand,
            'X Axis': x_value,
            'Y Axis': y_value,
            'Size': 0.01,
            'Group': top_price_tier
        })
    
    # Create the final DataFrame
    final_output = pd.DataFrame(results)
    
    # Sort the final DataFrame to ensure top brands are in order
    final_output['Brand'] = pd.Categorical(final_output['Brand'], categories=top_40_brands, ordered=True)
    final_output = final_output.sort_values(by='Brand').reset_index(drop=True)
    
    # Save to Excel
    header_text = "Brand Size vs Growth – Top 40 Brands" 
    subheader_text = "FY24 total market value ($M) and growth rate"

    output_path = r"Excel_Templates\Slide8\Slide8.xlsx"

    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        final_output.to_excel(writer, sheet_name='Sheet1', index=False)
        pd.DataFrame({
            "HEADER_TEXT": [header_text],
            "SUBHEADER_TEXT": [subheader_text]
        }).to_excel(writer, sheet_name='Headers', index=False)

    print('Sheets exported successfully!')

    # print(final_output) 

# Example usage
# quarters = [1, 2,3,4]  # Quarters to analyze (Q1, Q2)
# year = 2023  # Current fiscal year

# df=pd.read_csv(r"C:\Users\danish.shaik.lv\Documents\PRUSA FY24 H2\Insights Deck Automation\FY18-FY24 H2 Sellout.csv")
# Slide8(df, year, quarters)




