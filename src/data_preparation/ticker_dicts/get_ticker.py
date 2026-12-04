import pandas as pd

"""

link vari

spx = https://en.wikipedia.org/wiki/List_of_S%26P_500_companies
dow = https://en.wikipedia.org/wiki/Dow_Jones_Industrial_Average
euro = https://en.wikipedia.org/wiki/Euronext_100
dax = https://en.wikipedia.org/wiki/DAX
uk 100 = 	https://en.wikipedia.org/wiki/FTSE_100_Index
cac 40 = https://en.wikipedia.org/wiki/CAC_40
euro 50 =	https://en.wikipedia.org/wiki/EURO_STOXX_50
nikkei 225 = 	https://en.wikipedia.org/wiki/Nikkei_225
hang seng = 	https://en.wikipedia.org/wiki/Hang_Seng_Index
sensex = https://en.wikipedia.org/wiki/BSE_SENSEX
asx200 = 	https://en.wikipedia.org/wiki/S%26P/ASX_200
"""


# URL della pagina Wikipedia
url = 'https://en.wikipedia.org/wiki/List_of_S%26P_500_companies'

# Legge la tabella con pandas
df = pd.read_html(url)[0]

# Prende solo la colonna 'Symbol' e sostituisce '.' con '-'
tickers = df['Symbol'].str.replace('.', '-', regex=False)

# Salva in un file di testo, uno per riga
with open('sp500_tickers.txt', 'w') as f:
    for ticker in tickers:
        f.write(f"{ticker}\n")

