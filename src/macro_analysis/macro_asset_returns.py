import numpy as np
from datetime import datetime, timedelta
import os
from error_message import ERRORS
import pandas as pd




def start(ticker,anni):

    colors = {
        "negative_high": "#F97BFF",
        "negative_medium": "#D59CEB",
        "negative_low": "#E6C1F2",
        "positive_high": "#50F7AD",
        "positive_medium": "#89CEC9",
        "positive_low": "#CDFBF1"
    }

    def validate_inputs(ticker, anni):

        if not isinstance(anni, int):
            raise ValueError(ERRORS["invalid_variable"])


        valid_years = {3, 5, 7, 10, 15, 20}

        today = datetime.now()
        current_year = today.year
        start_years = current_year - anni
        

        try:

            input_file = os.path.join("./df/day/", f"{ticker}.csv")


            if not os.path.isfile(input_file):
                raise ValueError(ERRORS["ticker_not_found"].format(ticker=ticker))

            
            data = pd.read_csv(input_file)
            data['Date'] = pd.to_datetime(data['Date'])


            if data.loc[0, 'Year'] > start_years:
                max_years = current_year - data.loc[0, 'Year']
                raise ValueError(ERRORS["too_many_years"].format(ticker=ticker, max_years=max_years))


            if anni not in valid_years:
                raise ValueError(ERRORS["invalid_years"].format(user_years=anni))


                
        except FileNotFoundError:
            
            raise ValueError(ERRORS["ticker_not_found"].format(ticker=ticker))
        
        return data
    

    def determine_color(value, avg_abs_value):
        
        if abs(value) >= avg_abs_value:
                return colors["positive_high"] if value > 0 else colors["negative_high"]
        elif abs(value) >= 0.5*avg_abs_value:
                return colors["positive_medium"] if value > 0 else colors["negative_medium"]
        else:
                return colors["positive_low"] if value > 0 else colors["negative_low"]




    def calcola_perc(data,anni):

        current_year = datetime.now().year
        min_year = current_year - anni

        data.set_index('Date', inplace=True)

        data = data[(data.index.year >= min_year) & (data.index.year < current_year)]

        monthly_open = data['Open'].resample('ME').first()  # Primo valore del mese
        monthly_close = data['Close'].resample('ME').last()  # Ultimo valore del mese

        monthly_returns = ((monthly_close - monthly_open) / monthly_open) * 100

        average_monthly_returns = monthly_returns.groupby(monthly_returns.index.month).mean()

        return average_monthly_returns


    def main(data,anni):
        

        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']

        ritorni = calcola_perc(data,anni)
        avg_abs_value = ritorni.abs().mean()

        monthly_returns_list = [
            (months[i], round(float(ritorni.get(i + 1, 0)), 2), determine_color(ritorni.get(i + 1, 0), avg_abs_value))
            for i in range(12)
        ]

        return monthly_returns_list




    try:

        data = validate_inputs(ticker, anni) 

    except ValueError as e:

        return {"error": str(e)}


    try:

        json_data = main(data,anni)

    except ValueError as e:

        return {"error": str(e)}
    
    return json_data 




ticker = "eurusd=x"
anni = 5

result = start(ticker,anni)

print(result)