import pandas as pd

def calculate_growth_rates(df, fiscal_year, quarters):
    # Filter data for the specified quarters and fiscal years
    df_filtered = df[df['Quarter'].isin(quarters)]

    # Calculate total values for FY24 and FY23
    fy24 = df_filtered[df_filtered['FISCAL YEAR'] == fiscal_year]
    fy23 = df_filtered[df_filtered['FISCAL YEAR'] == fiscal_year - 1]

    # Calculate total value and volume for FY24 and FY23 by geography
    fy24_values = fy24.groupby('GEOGRAPHY').agg({'On Prem Value AP2': 'sum', 'Sellout on 12-04': 'sum', 'total value': 'sum'})
    fy23_values = fy23.groupby('GEOGRAPHY').agg({'On Prem Value AP2': 'sum', 'Sellout on 12-04': 'sum'})

    # Combine FY23 and FY24 data
    combined = fy24_values.join(fy23_values, lsuffix='_FY24', rsuffix='_FY23', how='outer').fillna(0)

    # Calculate growth rates
    combined['On Prem Value Growth'] = ((combined['On Prem Value AP2_FY24'] / combined['On Prem Value AP2_FY23']) - 1) * 100
    combined['On Prem Volume Growth'] = ((combined['Sellout on 12-04_FY24'] / combined['Sellout on 12-04_FY23']) - 1) * 100

    # Add Total US (sum of all geographies)
    total_us_row = pd.DataFrame({
        'On Prem Value Growth': [(combined['On Prem Value AP2_FY24'].sum() / combined['On Prem Value AP2_FY23'].sum() - 1) * 100],
        'On Prem Volume Growth': [(combined['Sellout on 12-04_FY24'].sum() / combined['Sellout on 12-04_FY23'].sum() - 1) * 100]
    }, index=['Total US'])

    # Append Total US to the combined DataFrame
    combined = pd.concat([total_us_row, combined])

    # Calculate top states based on FY24 total value
    df_2024 = df[(df['FISCAL YEAR'] == fiscal_year) & (df['Quarter'].isin(quarters))]
    top_states = df_2024.groupby('GEOGRAPHY')['total value'].sum().nlargest(10).index.tolist()

    # Filter only the relevant rows (Total US + top states)
    relevant_rows = ['Total US'] + top_states
    output = combined.loc[relevant_rows]

    # Prepare the final DataFrame in the desired format
    result = pd.DataFrame({
        'Category': ['On-prem value growth', 'On-prem volume growth'],
        'Total US': [output.loc['Total US', 'On Prem Value Growth'], output.loc['Total US', 'On Prem Volume Growth']]
    })

    for state in top_states:
        result[state] = [output.loc[state, 'On Prem Value Growth'], output.loc[state, 'On Prem Volume Growth']]

    return result.reset_index(drop=True)

import pandas as pd

def calculate_growth_drivers_decliners_v3(df, result_df, fiscal_year, quarters):
    # Get states with positive and negative growth rates (excluding Total US)
    positive_growth_states = result_df[result_df['Category'] == 'On-prem value growth'].T.iloc[1:]
    positive_growth_states = positive_growth_states[positive_growth_states[0] > 0].index.tolist()
    negative_growth_states = result_df[result_df['Category'] == 'On-prem value growth'].T.iloc[1:]
    negative_growth_states = negative_growth_states[negative_growth_states[0] < 0].index.tolist()

    # Filter the data for the specified fiscal year and quarters
    df_filtered = df[df['Quarter'].isin(quarters)]
    fy_current = df_filtered[df_filtered['FISCAL YEAR'] == fiscal_year]
    fy_previous = df_filtered[df_filtered['FISCAL YEAR'] == fiscal_year - 1]

    # Pivot the data to calculate the 'Jump' for each brand and state
    df_pivot_current = fy_current.pivot_table(index=['GEOGRAPHY', 'New Brand'], values='On Prem Value AP2', aggfunc='sum')
    df_pivot_previous = fy_previous.pivot_table(index=['GEOGRAPHY', 'New Brand'], values='On Prem Value AP2', aggfunc='sum')

    # Merge current and previous fiscal year data
    df_pivot = pd.merge(df_pivot_current, df_pivot_previous, on=['GEOGRAPHY', 'New Brand'], how='inner', suffixes=('_current', '_previous'))

   

    # Calculate Jump
    df_pivot['Jump'] = df_pivot['On Prem Value AP2_current'] - df_pivot['On Prem Value AP2_previous']

    df_pivot = df_pivot[(df_pivot['On Prem Value AP2_current'] != 0) & 
                    (df_pivot['On Prem Value AP2_current'].notnull()) & 
                    (df_pivot['On Prem Value AP2_previous'] != 0) &
                    (df_pivot['On Prem Value AP2_previous'].notnull()) & 
                    (df_pivot['Jump'].notnull())]

    # Create empty DataFrames for storing results
    growth_drivers = pd.DataFrame(columns=['State', 'New Brand', 'Jump', 'Contribution (%)'])
    growth_decliners = pd.DataFrame(columns=['State', 'New Brand', 'Jump', 'Contribution (%)'])

    # Process each state (positive and negative growth separately)
    for state in positive_growth_states + negative_growth_states:
        # Filter the pivot table for the current state
        df_state = df_pivot[df_pivot.index.get_level_values('GEOGRAPHY') == state]

        if state in positive_growth_states:  # Positive growth: Growth Drivers
            # Filter for positive jumps only
            df_positive = df_state[df_state['Jump'] > 0]

            # Calculate total positive jump for the state
            total_positive_jump = df_positive['Jump'].sum()

            if total_positive_jump != 0:  # Prevent division by zero
                # Calculate Contribution (%)
                df_positive['Contribution (%)'] = (df_positive['Jump'] / total_positive_jump) * 100

                # Sort by Contribution (%) and take top 3
                top_3_drivers = df_positive.sort_values(by='Contribution (%)', ascending=False).head(3)

                # Append results to growth_drivers DataFrame
                for _, row in top_3_drivers.iterrows():
                    growth_drivers = pd.concat([growth_drivers, pd.DataFrame([{
                        'State': state,
                        'New Brand': row.name[1],  # Get the New Brand from the multi-index
                        'Jump': row['Jump'],
                        'Contribution (%)': row['Contribution (%)']
                    }])], ignore_index=True)

        

    return growth_drivers


def Slide16(df,year,quarters):

    result_df = calculate_growth_rates(df, year, quarters)
    # print(result_df)
    
    growth_drivers = calculate_growth_drivers_decliners_v3(df, result_df, year, quarters)
    # Display or save the results
    # print("Growth Drivers:")
    # print(growth_drivers)
    header_text = "On-Premise Growth by State – Top 10 by Value" 
    subheader_text = "FY24 value and volume growth rates"

    output_path = r"Excel_Templates\Slide16\Slide16.xlsx"
    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        result_df.to_excel(writer, sheet_name='Chart 1', index=False)
        growth_drivers.to_excel(writer, sheet_name='Growth drivers on-prem value', index=False)
        pd.DataFrame({
            "HEADER_TEXT": [header_text],
            "SUBHEADER_TEXT": [subheader_text]
        }).to_excel(writer, sheet_name='Headers', index=False)
        
    print("Sheets exported successfully!")

# year=2024
# quarters=[1,2,3,4]

# df=pd.read_csv(r"C:\Users\danish.shaik.lv\Documents\PRUSA FY24 H2\Insights Deck Automation\FY18-FY24 H2 Sellout.csv")
# Slide16(df,year,quarters)
