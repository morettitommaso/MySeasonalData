import numpy as np
import os
import pandas as pd
import json
from ta.momentum import RSIIndicator
import yfinance as yf
import calendar
from datetime import datetime

def add_leap_day(data):
    # Converte l'indice a tipo datetime, se non lo è già
    if not isinstance(data.index, pd.DatetimeIndex):
        data.index = pd.to_datetime(data.index)
    
    # Loop su ogni anno nel dataset
    for year in range(data.index.min().year, data.index.max().year + 1):
        # Controlla se l'anno è bisestile
        if not calendar.isleap(year):
            # L'anno non è bisestile, quindi aggiungi il 29 febbraio copiando i dati del 28 febbraio
            feb_28 = f'{year}-02-28'
            
            # Controlla se il 28 febbraio esiste nel dataset
            if feb_28 in data.index:
                # Crea la nuova riga per il 29 febbraio
                new_row = data.loc[feb_28].copy()
                new_row.name = pd.Timestamp(f'{year}-03-01') - pd.Timedelta(days=1)  # Imposta il 29 febbraio in modo sicuro
                
                # Aggiungi la nuova riga al DataFrame
                data = pd.concat([data, pd.DataFrame([new_row])])

    # Ordina il DataFrame per data
    data = data.sort_index()
    return data


def normalize_by_year(data,colum_name,new_colum):
    """
    Divide il dataset in blocchi di 366 righe e applica la normalizzazione.
    """
    normalized_data = pd.DataFrame()  # DataFrame per memorizzare i dati normalizzati
    num_rows = len(data)
    block_size = 366
    
    # Loop attraverso il dataset per blocchi di 366 righe
    for start in range(0, num_rows, block_size):
        end = start + block_size
        # Se il blocco è completo (ha 366 righe), applica la normalizzazione
        if end <= num_rows:
            block = data.iloc[start:end].copy()  # Copia il blocco corrente
            block = normalize(block,colum_name,new_colum)             # Normalizza il blocco
            normalized_data = pd.concat([normalized_data, block])  # Aggiungi i dati normalizzati

    return normalized_data

def calculate_period_normalized_average(df, num_periods, column_name):
    # Assicurarsi che ci siano abbastanza righe per suddividere in anni di 366 giorni
    if len(df) % 366 != 0:
        raise ValueError("Il dataset non contiene multipli di 366 righe.")
    
    # Calcolare il numero di anni nel dataset
    num_years = len(df) // 366
    
    # Reshape per ottenere una matrice di shape (num_years, 366), con una riga per ogni anno
    data_matrix = df[column_name].values.reshape(num_years, 366)
    
    # Calcolare la media per ciascun periodo specificato in num_periods
    results = {}
    for period in num_periods:
        if period > num_years:
            raise ValueError(f"Il periodo {period} è maggiore del numero di anni disponibili ({num_years}).")
        
        # Considerare solo gli ultimi 'period' anni
        period_data = data_matrix[-period:, :]
        
        # Calcolare la media per ogni giorno dell'anno
        daily_average = np.mean(period_data, axis=0)
        
        # Normalizzare i valori tra 0 e 100
        normalized_average = 100 * (daily_average - daily_average.min()) / (daily_average.max() - daily_average.min())
        
        # Salvare i risultati per il periodo corrente
        results[period] = normalized_average
    
    return results



def set_periodi(max_years):

    periodi_dict = {
        20: [20, 15, 10, 7, 5, 3],
        15: [15, 10, 7, 5, 3],
        10: [10, 7, 5, 3],
        7: [7, 5, 3],
        5: [5, 3]
    }

    return periodi_dict.get(max_years, None)


def normalize(data,colum_name,new_colum):

    min_val = data[colum_name].min() 
    max_val = data[colum_name].max()
    data[new_colum] = (data[colum_name] - min_val) * (100 - 0) / (max_val - min_val) + 0
    return data
    
def stag(ticker,json_data):

   
        ticker_data = yf.Ticker(ticker)
        historical_data = ticker_data.history(period="max")

        if historical_data.empty:
            print(f"Nessun dato trovato per il ticker: {ticker}")
            return

        min_date = historical_data.index.min()

        if isinstance(min_date, pd.Timestamp):
            min_date = min_date.tz_localize(None)
        else:
            print(f"Data minima non valida per il ticker: {ticker}")
            return

        min_check_date = "2004-12-10"  
        max_upper_date = "2019-12-10"

        check_date_dt = pd.to_datetime(min_check_date)
        upper_date_dt = pd.to_datetime(max_upper_date)

        anno_attuale = datetime.now().year


        if min_date < check_date_dt:
            start_date = min_check_date
            max_years = 20
            min_year = anno_attuale-max_years
        elif min_date <= upper_date_dt:
            if min_date <= pd.to_datetime("2009-12-10"):
                start_date = pd.to_datetime("2009-12-10")
                max_years = 15
                min_year = anno_attuale-max_years
            elif min_date <= pd.to_datetime("2014-12-10"):
                start_date = pd.to_datetime("2014-12-10")
                max_years = 10
                min_year = anno_attuale-max_years
            elif min_date <= pd.to_datetime("2017-12-10"):
                start_date = pd.to_datetime("2017-12-10")
                max_years = 7
                min_year = anno_attuale-max_years
            elif min_date <= pd.to_datetime("2019-12-10"):
                start_date = pd.to_datetime("2019-12-10")
                max_years = 5
                min_year = anno_attuale-max_years
        else:
            print(f"Lunghezza dei dati non valida per il ticker: {ticker}")
            return




        num_periodi = set_periodi(max_years)

        if num_periodi is None:
            return



        data_day = yf.download(ticker, start=start_date, end="2024-12-31", interval='1d')



        if data_day.empty:
                print(f"Nessun dato trovato per il ticker: {ticker}")
                return

        all_dates = pd.date_range(start=start_date, end="2024-12-31")
        data_day_filled = data_day.reindex(all_dates, method='ffill')
        data_day_filled = data_day_filled.bfill()


        data_leap = add_leap_day(data_day_filled)
        
        data_leap['Returns'] = data_leap['Close'].pct_change()

        # Calcola la volatilità come deviazione standard dei ritorni su una finestra mobile
        # Scegli il periodo per il calcolo della volatilità, ad esempio 21 giorni
        volatility_period = 15
        data_leap['Volatility'] = data_leap['Returns'].rolling(window=volatility_period).std() * 100  # moltiplica per 100 per ottenere la volatilità in percentuale

        rsi_period = 14
        data_leap['RSI'] = RSIIndicator(close=data_leap['Close'].squeeze(), window=rsi_period).rsi()


        # Se desideri eliminare le righe con valori NaN, puoi usare:
        data_leap_filtered = data_leap.loc[data_leap.index.year >= min_year]

        #print(data_leap_filtered)

        normalized_data = normalize_by_year(data_leap_filtered,"Volatility","Volatility_normalized")
        normalized_data = normalize_by_year(normalized_data,"RSI","RSI_normalized")

        #print(normalized_data)


        normalized_average_results_vol = calculate_period_normalized_average(normalized_data,num_periodi,"Volatility_normalized")
        normalized_average_results_rsi = calculate_period_normalized_average(normalized_data,num_periodi,"RSI_normalized")


        seasonality_data_vol = {
            f"{num}_years": normalized_average_results_vol[num] for num in num_periodi
        }

        seasonality_data_rsi = {
            f"{num}_years": normalized_average_results_rsi[num] for num in num_periodi
        }



        """import matplotlib.pyplot as plt
        plt.plot(normalized_average_results_vol[5])
        plt.xlabel('Year')
        plt.ylabel('Average Annualized Volatility')
        plt.title('Average Volatility Over Years')
        plt.show()"""



        json_data.append({
            "pair": ticker,
            "seasonality_vol": seasonality_data_vol,
            "seasonality_rsi": seasonality_data_rsi

        })


def dump_json(data, output_filename):
    with open(output_filename, 'w') as json_file:
        json_file.write('[\n')  # Inizio dell'array JSON
        for idx, obj in enumerate(data):
            json_file.write('  {\n')
            json_file.write(f'    "pair": "{obj["pair"]}",\n')
            json_file.write('    "seasonality_vol": {\n')
            for i, (key, value) in enumerate(obj['seasonality_vol'].items()):
                json_file.write(f'      "{key}": [')
                json_file.write(", ".join(map(str, value)))
                json_file.write(']')
                if i < len(obj['seasonality_vol']) - 1:
                    json_file.write(',\n')
                else:
                    json_file.write('\n')
            json_file.write('    },\n')

            json_file.write('    "seasonality_rsi": {\n')
            for i, (key, value) in enumerate(obj['seasonality_rsi'].items()):
                json_file.write(f'      "{key}": [')
                json_file.write(", ".join(map(str, value)))
                json_file.write(']')
                if i < len(obj['seasonality_rsi']) - 1:
                    json_file.write(',\n')
                else:
                    json_file.write('\n')
            json_file.write('    }\n')

            if idx < len(data) - 1:
                json_file.write('  },\n')
            else:
                json_file.write('  }\n')
        json_file.write(']\n')  # Fine dell'array JSON

    

def main():
    json_data = []
    
    with open("./assets_list/forex.txt", 'r') as file:
        lines = file.readlines()
    
    for t in lines:
        t = t.strip()
        stag(t, json_data)
    
    output_filename = "./json/seasonality_ind_plot.json"
    os.makedirs(os.path.dirname(output_filename), exist_ok=True)
    
    dump_json(json_data, output_filename)
    
    print(f"File JSON salvato correttamente con {len(json_data)} ticker.")

if __name__ == "__main__":
    main()