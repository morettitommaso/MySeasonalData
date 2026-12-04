from error_message import ERRORS
from datetime import datetime
import pandas as pd
import numpy as np



def start(period,anni):

    def validate_inputs(period,anni):

        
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
        

    def main(period,anni):
        
        macro_path = './algo/macro_quarterly.csv'

        today = datetime.now()
        current_quarter = (today.month - 1) // 3 + 1
        current_year = today.year
        start_year = current_year - anni

        if period == "current_q":
            quarter = current_quarter
        elif period == "next_q":
            quarter = current_quarter+1


        dataset = []

        macro_data = pd.read_csv(macro_path)
        filtered_macro_data = macro_data[(macro_data['Anno'] >= start_year) & (macro_data['Quarter'] == quarter)]

        for indicator in filtered_macro_data.columns[2:]:
                
                data = {
                    'Year': list(range(start_year, current_year)),  # Anni dal min anno al 2023
                    'Return': filtered_macro_data[indicator]
                } 

                df = pd.DataFrame(data)
                df['ind'] = indicator

                dataset.append(df)
                

        returns_list = [df['Return'].values for df in dataset]
        returns_matrix = np.array(returns_list)
        correlation_matrix = np.corrcoef(returns_matrix)
        correlation_matrix_rounded = np.round(correlation_matrix, 2)

        asset_names = [df['ind'].iloc[0] for df in dataset]
        correlation_df = pd.DataFrame(correlation_matrix_rounded, index=asset_names, columns=asset_names)

        #correlation_df = pd.DataFrame(correlation_matrix_rounded)

        correlation_json = correlation_df.to_json(orient='split')

        return correlation_json


            


    try:

        validate_inputs(period,anni) 

    except ValueError as e:

        return {"error": str(e)}


    try:

        json_data = main(period,anni)

    except ValueError as e:

        return {"error": str(e)}



    return json_data





period = "current_q"
anni = 5

result = start(period,anni)
print(result)