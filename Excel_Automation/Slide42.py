import pandas as pd

def calculate_growth_rate(df, year, quarters, categories, value_column):
    # Filter data for the given year and quarters
    filtered_df = df[(df['FISCAL YEAR'] == year) & (df['Quarter'].isin(quarters))]

    # Find the top 5 states based on total value
    # top_states = (
    #     filtered_df.groupby('GEOGRAPHY')['total value']
    #     .sum()
    #     .sort_values(ascending=False)
    #     .head(5)
    #     .index.tolist()
    # )
    top_states=['CA','FL','TX','NY','IL']

    # Add 'Total US' to the list of geographies
    geographies = ['Total US'] + top_states

    # Prepare an empty dictionary to store pivot results
    results = {}

    # Calculate growth rates for each geography
    for geography in geographies:
        if geography == 'Total US':
            geo_df = df[(df['FISCAL YEAR'].isin([year, year - 1])) & (df['Quarter'].isin(quarters)) & (df['New Category'].isin(categories))]
        else:
            geo_df = df[
                (df['GEOGRAPHY'] == geography) &
                (df['FISCAL YEAR'].isin([year, year - 1])) &
                (df['Quarter'].isin(quarters)) & (df['New Category'].isin(categories))
            ]

        # Create pivot table
        pivot = geo_df.pivot_table(
            index='Nielsen Syndicated Price Tier',
            columns='FISCAL YEAR',
            values=value_column,
            aggfunc='sum',
            fill_value=0
        )

        # Calculate growth rate
        if year in pivot.columns and (year - 1) in pivot.columns:
            pivot['Growth Rate (%)'] = ((pivot[year] / pivot[year - 1]) - 1) * 100

        # Rename the index to 'Category'
        pivot.index.name = 'Category'

        # Define the desired order
        category_order = ['VALUE', 'MID', 'PREMIUM', 'SUPER', 'ULTRA']

        # Reindex the DataFrame to match the desired order
        pivot = pivot.reindex(category_order)


        # Store the pivot for the geography
        results[geography] = pivot[['Growth Rate (%)']]

    # Prepare the final DataFrame for output
    final_result = pd.DataFrame()

    # Add geographies as columns and growth rate values
    for geography in geographies:
        if geography in results:
            final_result[geography] = results[geography]['Growth Rate (%)'].apply(lambda x: format(x, '.2f'))

    # Transpose the result to match your desired format
    # final_result = final_result.T

    # Display the results
    return final_result

def Slide42(df,year,quarters,categories):
    # Call the function for Off Prem Value AP2
    off_prem_growth_rates=calculate_growth_rate(df, year, quarters, categories, 'Off Prem Value AP2')

    # Call the function for On Prem Value AP2
    on_prem_growth_rates=calculate_growth_rate(df, year, quarters, categories, 'On Prem Value AP2')

    # print(off_prem_growth_rates)
    # print(on_prem_growth_rates)

    output_path = r"Excel_Templates\Slide42\Slide42.xlsx"
    with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
        off_prem_growth_rates.to_excel(writer, sheet_name='Chart 1')
        on_prem_growth_rates.to_excel(writer, sheet_name='Chart 2')
    
    print("Sheets exported successfully!")

# # Example usage
# year = 2024
# quarters = [1, 2, 3, 4]
# categories = ['RUM']



