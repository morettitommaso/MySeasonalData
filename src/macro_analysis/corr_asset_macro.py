from error_message import ERRORS
from datetime import datetime, timedelta
import os
import pandas as pd
import numpy as np



#validare il periodo in validate inputs

def start(ticker,period,anni):

    def split_and_sort_correlations(correlations):
       
        positive_correlations = [(index, corr) for index, corr in correlations.items() if corr > 0]
        negative_correlations = [(index, corr) for index, corr in correlations.items() if corr < 0]
        
        
        positive_correlations.sort(key=lambda x: x[1], reverse=True) 
        negative_correlations.sort(key=lambda x: x[1], reverse=True) 
        
        combined = positive_correlations + negative_correlations


        output = [
            {"index": index, "correlation": round(float(corr), 2)} for index, corr in combined
        ]
            
        return output

    def calculate_quarterly_correlation(asset_data, macro_file, quarter, last_n_years):
        
        macro_data = pd.read_csv(macro_file)

       
        current_year = asset_data['Year'].max()
        start_year = current_year - last_n_years + 1
        filtered_macro_data = macro_data[(macro_data['Anno'] >= start_year) & (macro_data['Quarter'] == quarter)]


        if len(asset_data) != len(filtered_macro_data):
            raise ValueError("Mismatched years between asset data and macro data. Please check the input data.")

        asset_data = asset_data['Return']
        asset_data = asset_data.reset_index(drop=True)
        

        correlations = {}
        for indicator in filtered_macro_data.columns[2:]:  

            macro_data = filtered_macro_data[indicator]
            macro_data = macro_data.reset_index(drop=True)

            correlations[indicator] = float(asset_data.corr(macro_data))
        
        return correlations

    def validate_inputs(ticker,period,anni):

        try:

            input_file = os.path.join("./df/day/", f"{ticker}.csv")

            if not os.path.isfile(input_file):
                raise ValueError(ERRORS["ticker_not_found"].format(ticker=ticker))

                
        except FileNotFoundError:
            
            raise ValueError(ERRORS["ticker_not_found"].format(ticker=ticker))
        


        valid_input = [
            "current_q",
            "next_q"

        ]


        valid_years = {3, 5, 7, 10, 15, 20}
        mese_oggi=datetime.today().month

        
        if anni not in valid_years:
                raise ValueError(ERRORS["invalid_years"].format(user_years=anni))
        
        if period not in valid_input:
                raise ValueError(ERRORS["invalid_period_3"].format(user_years=anni))
        
        if mese_oggi >= 10 and (period == "next_q"):
            raise ValueError(ERRORS["too_close_to_max"])
        
    def filter_data_by_period(data, year, period_type, current_quarter):


        if period_type == 'current_q':
            return data[(data['Date'].dt.year == year) & 
                        (data['Date'].dt.quarter == current_quarter)]
        
        elif period_type == 'next_q':
            next_quarter = current_quarter+1
            
            return data[(data['Date'].dt.year == year) & 
                        (data['Date'].dt.quarter == next_quarter)]
        
    def calculate_average_return(ticker,period,anni,current_year,today):



        try:

            input_file = os.path.join("./df/day/", f"{ticker}.csv")


            if not os.path.isfile(input_file):
                return None

            
            data = pd.read_csv(input_file)
            data['Date'] = pd.to_datetime(data['Date'])

                
        except FileNotFoundError:
            
            return None

        current_quarter = (today.month - 1) // 3 + 1
        start_year = current_year - anni
        filtered_data = data[(data['Year'] >= start_year) & (data['Date'].dt.year < current_year)]
            
        returns = []


           
        for year in range(start_year, current_year):

            data_anno = filter_data_by_period(filtered_data, year, period, current_quarter)

            if data_anno is None or data_anno.empty:
                raise ValueError(ERRORS["data_error"])
                

            open_value = data_anno.iloc[0]['Open']
            close_value = data_anno.iloc[-1]['Close']
                

                
            if open_value != 0:  
                return_percentage = ((close_value - open_value) / open_value) * 100

            else:
                open_value = 0.01
                return_percentage = ((close_value - open_value) / open_value) * 100

            returns.append(return_percentage)


        data = {
            'Year': list(range(start_year, current_year)),  # Anni dal min anno al 2023
            'Return': returns
        } 

        df = pd.DataFrame(data)
        df['Ticker'] = ticker


        return df
        



    def main(ticker,period,anni):

        today = datetime.now()
        current_year = today.year
        current_quarter = (today.month - 1) // 3 + 1

        if period == "current_q":
            quarter = current_quarter
        elif period == "next_q":
            quarter = current_quarter+1


        macro_path = './algo/macro_quarterly.csv'

        #calcolo dataset per il ticker scelto
        df = calculate_average_return(ticker,period,anni,current_year,today)

        if df is None:
            raise ValueError(ERRORS["ticker_not_found"].format(ticker=ticker))


        correlations = calculate_quarterly_correlation(df, macro_path, quarter, anni)

        output_json = split_and_sort_correlations(correlations)

        return output_json

            


    try:

        validate_inputs(ticker,period,anni) 

    except ValueError as e:

        return {"error": str(e)}


    try:

        json_data = main(ticker,period,anni)

    except ValueError as e:

        return {"error": str(e)}



    return json_data



ticker = "GBPUSD=X"
period = "current_q"
anni = 5

result = start(ticker,period,anni)
print(result)