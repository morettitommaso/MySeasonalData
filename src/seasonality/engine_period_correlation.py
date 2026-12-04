from error_message import ERRORS
from datetime import datetime, timedelta
from ticker_mapping import ticker_dict, name_to_ticker
import os
import pandas as pd
import numpy as np




def start(ticker,period,anni):

    def crea_output_json(correlazioni):

        output = [
            
            {"ticker": ticker, "correlation": round(corr, 2)} for ticker, corr in correlazioni

        ]
    
        return {"correlations": output}


    def calcola_correlazione(singolo_asset_df, lista_altri_asset_df):
        correlazioni = []
        
        ritorni_singolo_asset = singolo_asset_df['Return'].values
        
        for df in lista_altri_asset_df:
            ritorni_altro_asset = df['Return'].values
            ticker = df['Ticker'].values[0]
            correlazione = round((np.corrcoef(ritorni_singolo_asset, ritorni_altro_asset)[0, 1]),2).item()
            correlazioni.append((ticker, correlazione))
        
        return correlazioni

    def validate_inputs(ticker,period,anni):

        try:

            input_file = os.path.join("./df/day/", f"{ticker}.csv")

            if not os.path.isfile(input_file):
                raise ValueError(ERRORS["ticker_not_found"].format(ticker=ticker))

                
        except FileNotFoundError:
            
            raise ValueError(ERRORS["ticker_not_found"].format(ticker=ticker))
        


        valid_inputs = [
            "current_week", 
            "complete_week", 
            "current_and_next_week", 
            "complete_corrent_and_next_week",
            "complete_month",
            "complete_corrent_and_next_month",
        ]

        valid_inputs_weekend = [
            "next_2_week"
        ]


        valid_input_sempre = [
            "next_week",
            "current_month",
            "current_and_next_month", 
            "next_month",
            "current_q",
            "complete_corrent_q",
            "next_q" 
        ]


        valid_years = {3, 5, 7, 10, 15, 20}
        giorno_settimana_oggi = datetime.today().weekday()
        mese_oggi=datetime.today().month
        settimana_oggi = datetime.today().isocalendar().week

        
        if anni not in valid_years:
                raise ValueError(ERRORS["invalid_years"].format(user_years=anni))

        if giorno_settimana_oggi >= 5 and (period not in valid_inputs_weekend and period not in valid_input_sempre):    
                raise ValueError(ERRORS["invalid_period"])
                
            
        if giorno_settimana_oggi < 5 and (period not in valid_inputs and period not in valid_input_sempre):
                raise ValueError(ERRORS["invalid_period_2"])
        

        #errori di fine anno
        if settimana_oggi >= 51 and (period == "next_2_week"):
            raise ValueError(ERRORS["too_close_to_max"])

        if settimana_oggi >= 52 and (period == "current_and_next_week" or period == "complete_corrent_and_next_week" or period == "next_week" or period == "next_2_week"):
            raise ValueError(ERRORS["too_close_to_max"])
        
        if mese_oggi >= 12 and (period == "current_and_next_month" or period == "complete_corrent_and_next_month" or period == "next_month"):
            raise ValueError(ERRORS["too_close_to_max"])
        
        if mese_oggi >= 10 and (period == "next_q"):
            raise ValueError(ERRORS["too_close_to_max"])
        


    def filter_data_by_period(data, year, period_type, today):

        if period_type == 'current_week':

            return data[(data['Year'] == year) &
                        (data['Week'] == today.isocalendar()[1])]

        elif period_type == 'complete_week':
            return data[(data['Year'] == year) &
                        (data['Week'] == today.isocalendar()[1]) &
                        (data['Date'].dt.weekday >= today.weekday())]
        
        elif period_type == 'current_and_next_week':
            return data[(data['Year'] == year) &
                        (data['Week'] == today.isocalendar()[1]) |
                        (data['Year'] == year) &
                        (data['Week'] == (today.isocalendar()[1])+1)]
        
        elif period_type == 'complete_corrent_and_next_week':
            return data[(data['Year'] == year) &
                        (data['Week'] == today.isocalendar()[1]) &
                        (data['Date'].dt.weekday >= today.weekday()) |
                        (data['Year'] == year) &
                        (data['Week'] == (today.isocalendar()[1])+1)]
        
        elif period_type == 'next_week':
            return data[(data['Year'] == year) &
                        (data['Week'] == (today.isocalendar()[1])+1)]
        
        elif period_type == 'next_2_week':
            return data[(data['Year'] == year) &
                        (data['Week'] == (today.isocalendar()[1])+1) |
                        (data['Year'] == year) &
                        (data['Week'] == (today.isocalendar()[1])+2)]
        
        elif period_type == 'current_month':
            return data[(data['Date'].dt.year == year) &
                        (data['Date'].dt.month == today.month)]
        
        elif period_type == 'complete_month':
            return data[(data['Date'].dt.year == year) &
                        (data['Date'].dt.month == today.month) &
                        (data['Date'].dt.day >= today.day)]
        
        elif period_type == 'current_and_next_month':
            return data[(data['Date'].dt.year == year) &
                        (data['Date'].dt.month == today.month) |
                        (data['Date'].dt.year == year) &
                        (data['Date'].dt.month == (today.month)+1)]
        
        elif period_type == 'complete_corrent_and_next_month':
            return data[(data['Date'].dt.year == year) &
                        (data['Date'].dt.month == today.month) &
                        (data['Date'].dt.day >= today.day) |
                        (data['Date'].dt.year == year) &
                        (data['Date'].dt.month == (today.month)+1)]
            
        elif period_type == 'next_month':
            return data[(data['Date'].dt.year == year) &
                        (data['Date'].dt.month == (today.month)+1)]
        
        elif period_type == 'current_q':
            current_quarter = (today.month - 1) // 3 + 1
            return data[(data['Date'].dt.year == year) & 
                        (data['Date'].dt.quarter == current_quarter)]
        
        elif period_type == 'next_q':
            current_quarter = (today.month - 1) // 3 + 1

            if current_quarter < 4:
                next_quarter = current_quarter + 1 
            else:
                return None
            
            return data[(data['Date'].dt.year == year) & 
                        (data['Date'].dt.quarter == next_quarter)]
        
        elif period_type == "complete_corrent_q":
            current_quarter = (today.month - 1) // 3 + 1

            return data[(data['Date'].dt.year == year) & 
                        (data['Date'].dt.quarter == current_quarter) & 
                        (data['Date'].dt.day >= today.day)]


    def calculate_average_return(ticker,period,anni,current_year,today):



        try:

            input_file = os.path.join("./df/day/", f"{ticker}.csv")


            if not os.path.isfile(input_file):
                return None

            
            data = pd.read_csv(input_file)
            data['Date'] = pd.to_datetime(data['Date'])

                
        except FileNotFoundError:
            
            return None

        start_year = current_year - anni
        filtered_data = data[(data['Year'] >= start_year) & (data['Date'].dt.year < current_year)]
            
        returns = []


           
        for year in range(start_year, current_year):

            data_anno = filter_data_by_period(filtered_data, year, period, today)

            if data_anno is None or data_anno.empty:
                raise ValueError(ERRORS["data_error"])
                

            open_value = data_anno.iloc[0]['Open']
            close_value = data_anno.iloc[-1]['Close']
                

                
            if open_value != 0:  
                return_percentage = ((close_value - open_value) / open_value) * 100
                returns.append(return_percentage)

            else:
                open_value = 0.01
                return_percentage = ((close_value - open_value) / open_value) * 100
                returns.append(return_percentage)


        data = {
            'Year': list(range(start_year, current_year)),  # Anni dal min anno al 2024
            'Return': returns
        } 

        df = pd.DataFrame(data)

        df['Ticker'] = ticker_dict[ticker]


        return df
        



    def main(ticker,period,anni):

        today = datetime.now()
        current_year = today.year

        dataset = []

        filename = "./assets_list/correlation_table.txt"
        with open(filename,"r") as file:
                    lines = file.readlines()

        for t in lines:

                tick = t.strip()
                df = calculate_average_return(tick,period,anni,current_year,today)

                if df is None:
                    continue

                dataset.append(df)


        #calcolo dataset per il ticker scelto
        df = calculate_average_return(ticker,period,anni,current_year,today)

        #calcolo correlazioni
        correlazioni = calcola_correlazione(df, dataset)


        output_json = crea_output_json(correlazioni)

        return output_json

            


    try:

        ticker = name_to_ticker[ticker]
        validate_inputs(ticker,period,anni) 

    except ValueError as e:

        return {"error": str(e)}


    try:

        json_data = main(ticker,period,anni)

    except ValueError as e:

        return {"error": str(e)}



    return json_data



"""ticker = "EUR/USD"
anni = 5
period = "next_week" 

result = start(ticker,period,anni)

print(result)"""
