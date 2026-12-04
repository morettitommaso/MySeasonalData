import yfinance as yf
import pandas as pd
import os






def scaricadati(ticker):


    try:

        ticker_data = yf.Ticker(ticker)
        historical_data = ticker_data.history(period="max")

        if historical_data.empty:
            print(f"Nessun dato trovato per il ticker: {ticker}")
            return


        #controlli
        min_date = historical_data.index.min()
        if isinstance(min_date, pd.Timestamp):
            min_date = min_date.tz_localize(None)
        else:
            print(f"Data minima non valida per il ticker: {ticker}")
            return
        


        min_check_date = "2004-12-25"  # Include l'ultima settimana del 2004
        max_upper_date = "2020-01-01"
        check_date_dt = pd.to_datetime(min_check_date)
        upper_date_dt = pd.to_datetime(max_upper_date)

        if min_date <= check_date_dt:
            start_date = min_check_date

        elif min_date <= upper_date_dt:
            
            if min_date <= pd.to_datetime("2009-12-25"):
                start_date = pd.to_datetime("2009-12-25")

            elif min_date <= pd.to_datetime("2014-12-25"):
                start_date = pd.to_datetime("2014-12-25")

            elif min_date <= pd.to_datetime("2017-12-25"):
                start_date = pd.to_datetime("2017-12-25")

            elif min_date <= pd.to_datetime("2019-12-25"):
                start_date = pd.to_datetime("2019-12-25")

        else:
            print(f"Lunghezza dei dati non valida per il ticker: {ticker}")
            return

    
        data_day = yf.download(ticker, start=start_date, end="2024-12-31", interval='1d')
        data_day.columns = ['Close', 'High', 'Low', 'Open', 'Volume']
        data_day = data_day.drop(columns=['Volume'], errors='ignore')


        

        df = data_day
        # Conta i valori consecutivi uguali nella colonna "Close"
        df["consecutive"] = df["Close"].eq(df["Close"].shift()).astype(int).groupby(df["Close"].ne(df["Close"].shift()).cumsum()).cumsum()
        # Verifica se esiste almeno un gruppo con più di 50 ripetizioni consecutive
        has_long_repeats = df["consecutive"].max() > 50

        if has_long_repeats == False:


            if data_day.empty:
                print(f"Nessun dato trovato per il ticker: {ticker}")
                return

            # aggiunge colonne week e year
            data_day.index = pd.to_datetime(data_day.index)
            data_day['Week'] = data_day.index.isocalendar().week
            data_day['Year'] = data_day.index.year
            
            # Aggiunge i giorni della settimana (0-4)
            data_day['DayOfWeek'] = data_day.index.dayofweek

            # Filtra i dati per i giorni dal lunedì (0) al venerdì (4) #piu che altro per gli altri asset
            data_day = data_day[(data_day['DayOfWeek'] >= 0) & (data_day['DayOfWeek'] <= 4)]

            # Aggiunge colonna month
            data_day['Month'] = data_day.index.month

            # Modifica l'anno per i giorni di dicembre che hanno Week = 1
            data_day.loc[(data_day['Month'] == 12) & (data_day['Week'] == 1), 'Year'] += 1

            # Modifica l'anno per i giorni di gennaio che hanno Week = 53
            data_day.loc[(data_day['Month'] == 1) & (data_day['Week'] == 53), 'Year'] -= 1

            

            # Rimuovi le righe con Week 52 o 53 nelle prime 10 righe del dataset
            first_10_rows = data_day.head(10)
            rows_to_drop = first_10_rows[(first_10_rows['Week'] == 52) | (first_10_rows['Week'] == 53)].index
            data_day = data_day.drop(rows_to_drop)


            # Salva il file CSV
            filename_daily = os.path.join("./df/day/", f"{ticker}.csv")
            data_day.to_csv(
                filename_daily,
                index_label="Date", 
                header=True         
            )

            print(f"Dati salvati per il ticker {ticker} in {filename_daily}")

        else:
            print(f"troppi duplicati per: {ticker}")



    except Exception as e:
        print(f"Errore durante il download dei dati per il ticker {ticker}: {e}")




def main():
    file_path = "./assets_list/indicies.txt"
    
    with open(file_path, 'r') as file:
        lines = file.readlines()
    

    for t in lines:
        t = t.strip()
        if t:  
            scaricadati(t)
        


if __name__ == "__main__":
    main()
