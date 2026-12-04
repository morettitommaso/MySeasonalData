import pandas_datareader.data as web
from datetime import datetime
import pandas as pd

def fetch_and_transform_data(start, end):
    indicators = {
        'cpi': 'CPIAUCSL',
        'Producer Price Index': 'PPIACO',
        'unemployment_rate': 'UNRATE',
        'Industrial Production': 'INDPRO',
        'Manufacturers New Orders: Durable Goods': 'DGORDER',
        'Retail Sales': 'RSAFS',
        'trade_balance': 'BOPGSTB',
        'Personal Consumption Expenditures': 'PCEPI', 
        'National Home Price Index': 'CSUSHPISA',           
        'All Employees, Total Nonfarm': 'PAYEMS',
        'Federal Funds Effective Rate': 'DFF',
        'Building Permits': 'PERMIT',
        'Consumer Confidence': 'UMCSENT',
        'money_supply_m2': 'M2SL',                   
        'personal_income': 'PI',                     
    }

    negative_indicators = {'Trade_Balance'}

    macro_data = pd.DataFrame()

    # Adjust the start date to ensure data for one period before the target start date
    adjusted_start = start.replace(year=start.year - 1)
    
    for key, fred_code in indicators.items():
        macro_data[key] = web.DataReader(fred_code, 'fred', adjusted_start, end)

    # Resample the data to quarterly frequency, taking the last value of each quarter
    macro_data = macro_data.resample('QE').last()

    # Initialize the DataFrame for rate of change
    rate_of_change = macro_data.copy()

    for indicator in indicators.keys():
        if indicator == 'Federal Funds Effective Rate':
            # Calcolo della differenza assoluta (trimestre attuale - trimestre precedente)
            rate_of_change[indicator] = macro_data[indicator].diff()

        elif indicator in negative_indicators:
            # Calcolo del cambio percentuale per tutti gli altri indicatori
            rate_of_change[indicator] = macro_data[indicator].diff() / macro_data[indicator].abs().shift(1) * 100
        
        else:
            # Calculate percentage change for all other indicators
            rate_of_change[indicator] = macro_data[indicator].pct_change(fill_method=None) * 100

    # Filtro per ottenere solo i dati a partire dal primo trimestre 2004
    rate_of_change = rate_of_change[(rate_of_change.index >= start) & (rate_of_change.index <= end)]
    
    # Aggiungi le colonne "Anno" e "Quarter"
    rate_of_change['Anno'] = rate_of_change.index.year
    rate_of_change['Quarter'] = rate_of_change.index.quarter

    # Reindex per avere "Anno" e "Quarter" come prime colonne
    columns_order = ['Anno', 'Quarter'] + list(rate_of_change.columns[:-2])
    rate_of_change = rate_of_change[columns_order]
    
    return rate_of_change

# Imposta le date di inizio e fine
start = datetime(2005, 1, 1)
end = datetime(2025, 1, 1)  # Fino al primo giorno di gennaio 2024

# Ottieni i dati e calcola il rate of change trimestrale
rate_of_change_data = fetch_and_transform_data(start, end)

# Salva i dati in un file CSV
rate_of_change_data.to_csv('./algo/macro_quarterly.csv', index=False, float_format='%.2f')
