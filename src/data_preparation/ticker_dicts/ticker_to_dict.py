import pandas as pd

# URL della tabella Wikipedia dell'S&P 500
url = 'https://en.wikipedia.org/wiki/List_of_S%26P_500_companies'

# Leggi la tabella
df = pd.read_html(url)[0]

# Sostituisci i '.' nei ticker con '-' per compatibilità con yfinance
df['Symbol'] = df['Symbol'].str.replace('.', '-', regex=False)

# Crea il dizionario: {"AAPL": "Apple", ...}
ticker_dict = dict(zip(df['Symbol'], df['Security']))

# Salva in un file .txt (opzionale)
with open('sp500_dict.txt', 'w') as f:
    for ticker, name in ticker_dict.items():
        f.write(f'"{ticker}": "{name}",\n')