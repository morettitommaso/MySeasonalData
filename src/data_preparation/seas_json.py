import numpy as np
import csv
import os
import json
import yfinance as yf
import pandas as pd
import calendar


def calculate_period_normalized_average(df, num_periods, column_name='Open_normalized'):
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



def calculate_positive_negative_percentages(df, num_periods):
    # Assicurarsi che ci siano abbastanza dati per ciascun periodo
    num_years = len(df) // 12  # Ogni anno ha 12 mesi
    if any(period > num_years for period in num_periods):
        raise ValueError("Almeno uno dei periodi è maggiore del numero di anni disponibili nei dati.")
    
    # Creare una nuova colonna per il mese estratto dalla colonna Date
    df['Month'] = df.index.month
    df['Year'] = df.index.year

    # Dizionario per salvare i risultati per ogni periodo
    results = {}

    # Loop attraverso i vari periodi
    for period in num_periods:
        # Filtrare i dati per considerare solo gli ultimi 'period' anni
        latest_year = df['Year'].max()
        period_data = df[df['Year'] >= latest_year - period + 1]
        
        
        # Lista per salvare le percentuali finali per il periodo corrente
        final_percentages = []

        # Loop attraverso ogni mese (1 = Gennaio, 12 = Dicembre)
        for month in range(1, 13):
            # Filtrare il dataframe per il mese specifico
            month_data = period_data[period_data['Month'] == month]
            
            # Calcolare il numero di valori positivi e negativi
            num_positive = (month_data['rate_of_change'] >= 0).sum()
            num_negative = (month_data['rate_of_change'] < 0).sum()
            
            # Calcolare il numero totale di dati per il mese
            total = len(month_data)
            
             # Calcolare le percentuali
            positive_percentage = (num_positive / total) * 100 if total > 0 else 0
            negative_percentage = (num_negative / total) * 100 if total > 0 else 0
            
            # Confrontare le percentuali positive e negative per determinare il valore da aggiungere all'array finale
            if positive_percentage > negative_percentage:
                final_percentages.append(round(positive_percentage, 2))
            elif negative_percentage > positive_percentage:
                final_percentages.append(-round(negative_percentage, 2))
            else:  # Se sono uguali (ad esempio, 50% ciascuna)
                final_percentages.append(round(positive_percentage, 2))
        
        # Aggiungere i risultati per il periodo corrente al dizionario principale
        results[period] = final_percentages
    
    return results



def calculate_monthly_rate_of_change(data):
    """
    Calcola il rate of change mensile per il dataset fornito.
    """
    # Raggruppa i dati per mese
    monthly_data = data.resample('ME').agg({'Open': 'first', 'Close': 'last'})

    
    # Calcola il rate of change percentuale per ogni mese
    monthly_data['rate_of_change'] = ((monthly_data['Close'] - monthly_data['Open']) / monthly_data['Open']) * 100
    
    return monthly_data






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




def set_periodi(max_years):

    periodi_dict = {
        20: [20, 15, 10, 7, 5, 3],
        15: [15, 10, 7, 5, 3],
        10: [10, 7, 5, 3],
        7: [7, 5, 3],
        5: [5, 3]
    }

    return periodi_dict.get(max_years, None)

def normalize(data):

    min_val = data['Open'].min()
    max_val = data['Open'].max()
    data['Open_normalized'] = (data['Open'] - min_val) * (100 - 0) / (max_val - min_val) + 0
    return data


def normalize_by_year(data):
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
            block = normalize(block)             # Normalizza il blocco
            normalized_data = pd.concat([normalized_data, block])  # Aggiungi i dati normalizzati

    return normalized_data


    
def stag(ticker,json_data):


    #usare data_day non fillato per i mesi (bar) e data day fillato per la linea
    try:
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

        min_check_date = "2005-01-01" 
        max_upper_date = "2020-01-01"

        check_date_dt = pd.to_datetime(min_check_date)
        upper_date_dt = pd.to_datetime(max_upper_date)

        if min_date <= check_date_dt:
            start_date = min_check_date
            max_years = 20

        elif min_date <= upper_date_dt:
            if min_date <= pd.to_datetime("2010-01-01"):
                start_date = pd.to_datetime("2010-01-01")
                max_years = 15

            elif min_date <= pd.to_datetime("2015-01-01"):
                start_date = pd.to_datetime("2015-01-01")
                max_years = 10

            elif min_date <= pd.to_datetime("2018-01-01"):
                start_date = pd.to_datetime("2018-01-01")
                max_years = 7

            elif min_date <= pd.to_datetime("2020-01-01"):
                start_date = pd.to_datetime("2020-01-01")
                max_years = 5
        else:
            print(f"Lunghezza dei dati non valida per il ticker: {ticker}")
            return




        num_periodi = set_periodi(max_years)

        if num_periodi is None:
            return

 


        data_day = yf.download(ticker, start=start_date, end="2024-12-31", interval='1d')
        data_day.columns = ['Close', 'High', 'Low', 'Open', 'Volume']
        

        if data_day.empty:
                print(f"Nessun dato trovato per il ticker: {ticker}")
                return

        #riempimento weekend dati giornalieri
        all_dates = pd.date_range(start=start_date, end="2024-12-31")
        data_day_filled = data_day.reindex(all_dates, method='ffill')
        data_day_filled.fillna(method='bfill', inplace=True)


        data_leap = add_leap_day(data_day_filled)




        #calcolo stag linea
        
        normalized_data = normalize_by_year(data_leap)
        normalized_average_results = calculate_period_normalized_average(normalized_data,num_periodi)



    


        #calcolo barre

        data_day.index = pd.to_datetime(data_day.index)
        monthly_rate_of_change = calculate_monthly_rate_of_change(data_day)

        percentages_by_period = calculate_positive_negative_percentages(monthly_rate_of_change, num_periodi)
        #i dati non sono corretti al 100% perchè i dati di yf fan cagare





        seasonality_data_month = {
            f"{num}_years": percentages_by_period[num] for num in num_periodi
        }


        


        seasonality_data_day = {
            f"{num}_years": normalized_average_results[num].tolist() for num in num_periodi
        }






        json_data.append({
            "pair": ticker,
            "seasonality_line": seasonality_data_day,
            "seasonality_bar": seasonality_data_month

        })

        if ticker == "eurusd=x":
            import matplotlib.pyplot as plt

            plt.figure(figsize=(10, 6))

            plt.plot(normalized_average_results[10], label="Simulated Stock Price 1", color='#80ed99')
            plt.plot(normalized_average_results[3], label="Simulated Stock Price 1", color='#80ed99')  # 80ed99
            plt.plot(normalized_average_results[5], label="Simulated Stock Price 2 (+5)", color='#F600A4')  # Second line with +5

            plt.gca().set_facecolor('#0D181C')

            plt.show()



    except Exception as e:
        print(f"Errore durante il download dei dati per il ticker {ticker}: {e}")


def dump_json(data, output_filename):
    with open(output_filename, 'w') as json_file:
        json_file.write('[\n')  # Inizio dell'array JSON
        for idx, obj in enumerate(data):
            json_file.write('  {\n')
            json_file.write(f'    "pair": "{obj["pair"]}",\n')
            json_file.write('    "seasonality_line": {\n')
            for i, (key, value) in enumerate(obj['seasonality_line'].items()):
                json_file.write(f'      "{key}": [')
                json_file.write(", ".join(map(str, value)))
                json_file.write(']')
                if i < len(obj['seasonality_line']) - 1:
                    json_file.write(',\n')
                else:
                    json_file.write('\n')
            json_file.write('    }\n')  # <-- nessuna virgola qui

            if idx < len(data) - 1:
                json_file.write('  },\n')
            else:
                json_file.write('  }\n')
        json_file.write(']\n')  # Fine dell'array JSON

    

def main():
    json_data = []
    
    with open("./assets_list/all.txt", 'r') as file:
        lines = file.readlines()
    
    for t in lines:
        t = t.strip()
        stag(t, json_data)
    
    output_filename = "./json/seasonality_plot.json"
    os.makedirs(os.path.dirname(output_filename), exist_ok=True)
    
    dump_json(json_data, output_filename)
    
    print(f"File JSON salvato correttamente con {len(json_data)} ticker.")

if __name__ == "__main__":
    main()