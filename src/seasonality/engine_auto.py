import pandas as pd
import os
from ticker_mapping import ticker_dict, name_to_ticker
from datetime import datetime, timedelta
from error_message import ERRORS




def start(asset_class,period,anni):

    def validate_inputs(asset_class,period,anni):

        valid_inputs = [
            "current_week", 
            "complete_week", 
            "current_and_next_week", 
            "complete_corrent_and_next_week",
            "complete_month",
            "complete_corrent_and_next_month"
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

        valid_class = [

            "forex", 
            "commodities",
            "indicies",
            "stocks", 
            "favorite",
            "prova",
            "provastock"

        ]

        valid_years = {3, 5, 7, 10, 15, 20}
        giorno_settimana_oggi = datetime.today().weekday()
        mese_oggi=datetime.today().month
        settimana_oggi = datetime.today().isocalendar().week

        
        if anni not in valid_years:
                raise ValueError(ERRORS["invalid_years"].format(user_years=anni))

        if giorno_settimana_oggi >= 5 and (period not in valid_inputs_weekend and period not in valid_input_sempre):    
                raise ValueError(ERRORS["invalid_period"].format(user_years=anni))
                
            
        if giorno_settimana_oggi < 5 and (period not in valid_inputs and period not in valid_input_sempre):
                raise ValueError(ERRORS["invalid_period_2"].format(user_years=anni))
            
        if asset_class not in valid_class:
                raise ValueError(ERRORS["invalid_class"].format(user_years=anni))
        

        #errori di fine anno
        if settimana_oggi >= 51 and (period == "next_2_week"):
            raise ValueError(ERRORS["too_close_to_max"].format(user_years=anni))

        if settimana_oggi >= 52 and (period == "current_and_next_week" or period == "complete_corrent_and_next_week" or period == "next_week" or period == "next_2_week"):
            raise ValueError(ERRORS["too_close_to_max"].format(user_years=anni))
        
        if mese_oggi >= 12 and (period == "current_and_next_month" or period == "complete_corrent_and_next_month" or period == "next_month"):
            raise ValueError(ERRORS["too_close_to_max"].format(user_years=anni))
        
        if mese_oggi >= 10 and (period == "next_q"):
            raise ValueError(ERRORS["too_close_to_max"].format(user_years=anni))
            
    def classifica_valori(array_di_righe):
        
        valori_positivi = []
        valori_negativi = []
        
        for riga in array_di_righe:
            
            primo_numero = riga[2]
            
            if primo_numero >= 0:
                valori_positivi.append(riga)
            else:
                valori_negativi.append(riga)

        valori_positivi.sort(key=lambda x: x[2], reverse=True)
        valori_negativi.sort(key=lambda x: x[2], reverse=False)

        return valori_positivi, valori_negativi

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
            next_quarter = current_quarter + 1 if current_quarter < 4 else 1
            return data[(data['Date'].dt.year == year) & 
                        (data['Date'].dt.quarter == next_quarter)]
        
        elif period_type == "complete_corrent_q":
            current_quarter = (today.month - 1) // 3 + 1
            return data[(data['Date'].dt.year == year) & 
                        (data['Date'].dt.quarter == current_quarter) & 
                        (data['Date'].dt.day >= today.day)]

    def calculate_average_return(ticker,period,start_year,current_year,today,num_years):

        try:
            input_file = os.path.join("./df/day/", f"{ticker}.csv")

            if not os.path.isfile(input_file):
                return None

            data = pd.read_csv(input_file)
            data['Date'] = pd.to_datetime(data['Date'])

            if data.loc[0, 'Year'] > start_year:
                return None


            filtered_data = data[(data['Year'] >= start_year) & (data['Date'].dt.year < current_year)]
                
            
            returns = []
            positive_returns = []
            negative_returns = []
            high_differences = []
            low_differences = []

           
            for year in range(start_year, current_year):

                data = filter_data_by_period(filtered_data, year, period, today)

                if data.empty:
                    return None

                open_value = data.iloc[0]['Open']
                close_value = data.iloc[-1]['Close']
                high_value = data['High'].max()
                low_value = data['Low'].min()
                

                
                if open_value != 0:  # Evita la divisione per zero
                    return_percentage = float(((close_value - open_value) / open_value) * 100)
                    returns.append(return_percentage)

                    if return_percentage >= 0:
                        positive_returns.append(return_percentage)
                    elif return_percentage < 0:
                        negative_returns.append(return_percentage)

                    high_difference_percentage = ((high_value - open_value) / open_value) * 100
                    low_difference_percentage = ((low_value - open_value) / open_value) * 100
                    high_differences.append(high_difference_percentage)
                    low_differences.append(low_difference_percentage)





            if returns and high_differences and low_differences:
                average_return = round(sum(returns) / len(returns), 2)
                average_high_difference = float(round(sum(high_differences) / len(high_differences), 2))
                average_low_difference = float(round(sum(low_differences) / len(low_differences), 2))

                results_matrix = ([
                    ticker_dict[ticker], 
                    ticker,
                    average_return,
                    average_high_difference,
                    average_low_difference
                ])

            else:
                return None


            periodi_long = 0
            periodi_short = 0

            if positive_returns:


                average_positive_return = round(sum(positive_returns) / len(positive_returns), 2)

                periodi_long = (len(positive_returns)/num_years)*100
                periodi_short = 100-periodi_long



            else:
                average_positive_return = 0

                periodi_short = 100

            if negative_returns:
                average_negative_return = round(sum(negative_returns) / len(negative_returns), 2)

            else:
                average_negative_return = 0

            
            results_matrix.append(average_positive_return)
            results_matrix.append(average_negative_return)
            results_matrix.append(round(periodi_long,2))
            results_matrix.append(round(periodi_short),2)

            return results_matrix



        except Exception as e:
            return None

    def main(asset_class,num_years,period):

        today = datetime.now()
        current_year = today.year
        start_year = current_year-num_years
    

        filename = os.path.join("./assets_list/", f"{asset_class}.txt")


        with open(filename,"r") as file:
            lines = file.readlines()

        results_matrix = []

        for t in lines:
            t = t.strip()
            riga = calculate_average_return(t,period,start_year,current_year,today,num_years)


            if riga is not None:

                results_matrix.append(riga)

        
        #codice che ordina i risultati in classifiche
        positivi_decrescente, negativi_crescente = classifica_valori(results_matrix)

        return {
                "classifica_long": positivi_decrescente,
                "classifica_short": negativi_crescente
        }


    try:

        validate_inputs(asset_class,period,anni) 

    except ValueError as e:

        return {"error": str(e)}


    result = main(asset_class,anni,period)



    return result




"""asset_class = "forex"
anni = 10
period = "next_month" 

result = start(asset_class,period,anni)

print(result)"""
