import pandas_datareader.data as web
from datetime import datetime
import pandas as pd

def fetch_and_transform_data(start, end):

    indicators = {
        'Industrial_Production': 'INDPRO',
        'Manufacturers_New_Orders: Durable Goods': 'DGORDER',
        'Consumer_Price Index': 'CPIAUCSL',           
        'Unemployment_Rate': 'UNRATE',
        'Retail_Sales': 'RSAFS',
        'Producer_Price_Index': 'PPIACO',
        'Personal_Consumption_Expenditures': 'PCEPI',
        'National_Home_Price_Index': 'CSUSHPISA',
        'All_Employees(Total_Nonfarm)': 'PAYEMS',
        'Labor_Force_Participation_Rate': 'CIVPART',
        'Federal_Funds_Effective_Rate': 'DFF',    
        'Building_Permits': 'PERMIT',                
        'Money_Supply_(M2)': 'M2SL',                 
        'Personal_Income': 'PI',
        'Trade_Balance':'BOPGSTB',
        'Consumer_Sentiment':'UMCSENT',
        'Consumer_Confidence': 'UMCSENT'
    }

    negative_indicators = {'Trade_Balance'}

    macro_data = pd.DataFrame()

    adjusted_start = start.replace(year=start.year - 1)
    
    for key, fred_code in indicators.items():
        macro_data[key] = web.DataReader(fred_code, 'fred', adjusted_start, end)

    macro_data = macro_data.resample('ME').last()

    rate_of_change = macro_data.copy()

    for indicator in indicators.keys():
        if indicator == 'Federal_Funds_Effective_Rate':
            # Calculate absolute difference (current month - previous month)
            rate_of_change[indicator] = macro_data[indicator].diff()
        
        elif indicator in negative_indicators:
            # Use signed percentage change for indicators that can be negative
            rate_of_change[indicator] = macro_data[indicator].diff() / macro_data[indicator].abs().shift(1) * 100

        else:
            # Calculate percentage change for all other indicators
            rate_of_change[indicator] = macro_data[indicator].pct_change(fill_method=None) * 100

    # Filter to get only data starting from the specified start date and ending at the specified end date
    rate_of_change = rate_of_change[(rate_of_change.index >= start) & (rate_of_change.index <= end)]
    

    rate_of_change['Year'] = rate_of_change.index.year
    rate_of_change['Month'] = rate_of_change.index.month

    columns_order = ['Year', 'Month'] + list(rate_of_change.columns[:-2])
    rate_of_change = rate_of_change[columns_order]
    
    return rate_of_change

start = datetime(2005, 1, 1)
end = datetime(2025, 1, 1)  # Up to January 1, 2025


rate_of_change_data = fetch_and_transform_data(start, end)

rate_of_change_data.to_csv('./algo/macro_monthly.csv', index=False, float_format='%.2f')
