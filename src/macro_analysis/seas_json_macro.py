import pandas as pd
import json

# File paths
file_path = './algo/macro_monthly.csv'
output_file = './json/seasonality_macro.json'

# Load CSV file and standardize headers
data = pd.read_csv(file_path)
data.columns = [col.strip().lower() for col in data.columns]

# Verify the presence of 'year' and 'month' columns
if 'year' not in data.columns or 'month' not in data.columns:
    raise KeyError("The 'Year' or 'Month' column is missing from the CSV file. Please check the file headers.")

# Define year offsets and colors
years_offsets = [3, 5, 7, 10, 15, 20]
colors = {
    "negative_high": "#F97BFF",
    "negative_medium": "#D59CEB",
    "negative_low": "#E6C1F2",
    "positive_high": "#50F7AD",
    "positive_medium": "#89CEC9",
    "positive_low": "#CDFBF1"
}

# Function to determine color based on return and indicator average
def determine_color(value, avg_abs_value):
    if value >= 0:
        if abs(value) >= avg_abs_value:
            return colors["positive_high"] if value > 0 else colors["negative_high"]
        elif abs(value) >= 0.75*avg_abs_value:
            return colors["positive_medium"] if value > 0 else colors["negative_medium"]
        else:
            return colors["positive_low"] if value > 0 else colors["negative_low"]
    else:
        if abs(value) >= 0.50*avg_abs_value:
            return colors["positive_high"] if value > 0 else colors["negative_high"]
        elif abs(value) >= 0.25*avg_abs_value:
            return colors["positive_medium"] if value > 0 else colors["negative_medium"]
        else:
            return colors["positive_low"] if value > 0 else colors["negative_low"]

# Prepare JSON structure
output_data = {}

# Process each year offset
for years in years_offsets:
    period_key = f"{years}_years"
    output_data[period_key] = {}

    # Filter data for the last `years` years
    max_year = data['year'].max()
    filtered_data = data[data['year'] >= max_year - years + 1]

    # Loop through each indicator to calculate monthly averages
    for indicator in data.columns[2:]:  # Exclude 'year' and 'month' columns
        indicator_data = {}

        # Calculate the average absolute value for color determination
        avg_abs_value = filtered_data[indicator].abs().mean()

        # Calculate the monthly average for each month
        for month in range(1, 13):
            monthly_data = filtered_data[filtered_data['month'] == month][indicator]
            avg_return = monthly_data.mean()

            # Determine color
            color = determine_color(avg_return, avg_abs_value)

            positive_periods = (monthly_data > 0).sum()
            negative_periods = (monthly_data < 0).sum()
            total_periods = len(monthly_data)

            if total_periods > 0:
                positive_percentage = (positive_periods / total_periods) * 100
                negative_percentage = (negative_periods / total_periods) * 100
            else:
                positive_percentage = negative_percentage = 0

            dominant_percentage = positive_percentage if positive_percentage > negative_percentage else -negative_percentage

            # Format month name as Jan, Feb, etc.
            month_name = pd.to_datetime(f"2000-{month}-01").strftime('%b').lower()

            indicator_data[month_name] = f"{avg_return:+.2f}%"
            indicator_data[f"{month_name}_color"] = color
            indicator_data[f"{month_name}_perc"] = f"{dominant_percentage:+.2f}"

        # Add this indicator's monthly data to the current year offset section
        output_data[period_key][indicator] = indicator_data

# Save to JSON
with open(output_file, 'w') as json_file:
    json.dump(output_data, json_file, indent=4)

print(f"JSON data saved to {output_file}")
