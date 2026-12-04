import numpy as np
from datetime import datetime, timedelta
from ticker_mapping import ticker_dict, name_to_ticker
import os
from error_message import ERRORS
import pandas as pd




def start(ticker,period,anni):



    def validate_inputs(ticker,period, user_years):
        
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


        if giorno_settimana_oggi >= 5 and (period not in valid_inputs_weekend and period not in valid_input_sempre):    
                raise ValueError(ERRORS["invalid_period"].format(user_years=anni))
                
            
        if giorno_settimana_oggi < 5 and (period not in valid_inputs and period not in valid_input_sempre):
                raise ValueError(ERRORS["invalid_period_2"].format(user_years=anni))
            

        #errori di fine anno
        if settimana_oggi >= 51 and (period == "next_2_week"):
            raise ValueError(ERRORS["too_close_to_max"].format(user_years=anni))

        if settimana_oggi >= 52 and (period == "current_and_next_week" or period == "complete_corrent_and_next_week" or period == "next_week" or period == "next_2_week"):
            raise ValueError(ERRORS["too_close_to_max"].format(user_years=anni))
        
        if mese_oggi >= 12 and (period == "current_and_next_month" or period == "complete_corrent_and_next_month" or period == "next_month"):
            raise ValueError(ERRORS["too_close_to_max"].format(user_years=anni))
        
        if mese_oggi >= 10 and (period == "next_q"):
            raise ValueError(ERRORS["too_close_to_max"].format(user_years=anni))

        if not isinstance(user_years, int):
            raise ValueError(ERRORS["invalid_variable"])


        

        today = datetime.now()
        current_year = today.year
        start_years = current_year - user_years
        

        try:

            input_file = os.path.join("./df/day/", f"{ticker}.csv")


            if not os.path.isfile(input_file):
                raise ValueError(ERRORS["ticker_not_found"].format(ticker=ticker))

            
            data = pd.read_csv(input_file)
            data['Date'] = pd.to_datetime(data['Date'])


            if data.loc[0, 'Year'] > start_years:
                max_years = current_year - data.loc[0, 'Year']
                raise ValueError(ERRORS["too_many_years"].format(ticker=ticker, max_years=max_years))


            if user_years not in valid_years:
                raise ValueError(ERRORS["invalid_years"].format(user_years=user_years))
    
                
        except FileNotFoundError:
            
            raise ValueError(ERRORS["ticker_not_found"].format(ticker=ticker))
        
        return today,data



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


    def calculate_average_return(anni,period,today,data):
    

        try:
            

            current_year = today.year
            start_year = current_year-anni

            filtered_data = data[(data['Year'] >= start_year) & (data['Date'].dt.year < current_year)]


            returns = []
            positive_returns = []
            negative_returns = []
            high_differences = []
            low_differences = []

        
            for year in range(start_year, current_year):
                

                data = filter_data_by_period(filtered_data, year, period, today)

                if data is None or data.empty:
                    continue

                open_value = data.iloc[0]['Open']
                close_value = data.iloc[-1]['Close']
                high_value = data['High'].max()
                low_value = data['Low'].min()
                

                
                if open_value == 0:  
                    open_value = 0.1


                return_percentage = ((close_value - open_value) / open_value) * 100
                returns.append(return_percentage)

                if return_percentage > 0:
                    positive_returns.append(return_percentage)
                elif return_percentage < 0:
                    negative_returns.append(return_percentage)

                high_difference_percentage = ((high_value - open_value) / open_value) * 100
                low_difference_percentage = ((low_value - open_value) / open_value) * 100
                high_differences.append(high_difference_percentage)
                low_differences.append(low_difference_percentage)



            if returns and high_differences and low_differences:
                max_high = round(max(high_differences),2).item()
                max_low = round(max(low_differences),2).item()
                average_return = round(sum(returns) / len(returns), 2).item()
                average_high_difference = round(sum(high_differences) / len(high_differences), 2).item()
                average_low_difference = round(sum(low_differences) / len(low_differences), 2).item()

                results_matrix = ([
                    period, 
                    average_return,
                    average_high_difference,
                    average_low_difference
                ])
            else:
                raise ValueError(ERRORS["data_error"])


            periodi_long = 0
            periodi_short = 0

            if positive_returns:


                average_positive_return = round(sum(positive_returns) / len(positive_returns), 2).item()

                periodi_long = (len(positive_returns)/anni)*100
                periodi_short = 100-periodi_long



            else:
                average_positive_return = None

                periodi_short = 100

            if negative_returns:
                average_negative_return = round(sum(negative_returns) / len(negative_returns), 2).item()

            else:
                average_negative_return = None

            
            results_matrix.append(average_positive_return)
            results_matrix.append(average_negative_return)
            results_matrix.append(round(periodi_long,2))
            results_matrix.append(round(periodi_short),2)

            return results_matrix



        except Exception as e:
                return None



    def main(anni,period, today, data):

        json_data = []

        json_data = calculate_average_return(anni,period,today,data)


        return json_data
        





    try:

        ticker = name_to_ticker[ticker]
        today,data = validate_inputs(ticker,period,anni) 

    except ValueError as e:
        
        return {"error": str(e)}

    try:

        json_data = main(anni,period,today,data)

    except ValueError as e:

        return {"error": str(e)}
    
    return json_data 




ticker = "EUR/USD"
anni = 10
period = "next_week"


result = start(ticker,period,anni)

print(result)
