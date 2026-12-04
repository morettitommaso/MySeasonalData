import engine_period_table
from error_message import ERRORS
from datetime import datetime, timedelta
import yfinance as yf
import os
import pandas as pd
from ticker_mapping import ticker_dict, name_to_ticker


def start(ticker,period,anni):

    def validate_inputs(ticker,period,anni):

        valid_inputs = [
            "current_week", 
            "current_and_next_week", 
        ]

        valid_inputs_weekend = [
            "next_2_week"
        ]


        valid_input_sempre = [
            "next_week",
            "current_month",
            "current_and_next_month", 
            "next_month",
        ]

        nomi_ticks = (ticker_dict.values())
        check = ticker

        if ticker in nomi_ticks:
            ticker = name_to_ticker[check]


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

        if settimana_oggi >= 52 and (period == "current_and_next_week"  or period == "next_week" or period == "next_2_week"):
            raise ValueError(ERRORS["too_close_to_max"].format(user_years=anni))
        
        if mese_oggi >= 12 and (period == "current_and_next_month"  or period == "next_month"):
            raise ValueError(ERRORS["too_close_to_max"].format(user_years=anni))
        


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
        


        return ticker

    def get_moving_average_signal(ticker, position, short_window, long_window):

        file_path = os.path.join("./df_dayli/", f"{ticker}.csv")

        if os.path.exists(file_path):

            # Load data from the CSV file
            data = pd.read_csv(file_path, index_col='Date', parse_dates=True)
            
        else:

            try:
                # Download historical data
                data = yf.download(ticker, period="1y", interval="1d")
                data.columns = ['Close', 'High', 'Low', 'Open', 'Volume']
                data = data.drop(columns=['Volume'], errors='ignore')

                if data.empty:
                    return None
                
                # Save data to CSV for future use
                data.to_csv(file_path)

            except Exception as e:
                raise ValueError(ERRORS["data_errors"])
                

    
        # Calculate moving averages
        data['SMA_Short'] = data['Close'].rolling(window=short_window).mean()
        data['SMA_Long'] = data['Close'].rolling(window=long_window).mean()
        
        # Normalize the difference between SMAs (0-1 scale)
        sma_diff = data['SMA_Short'] - data['SMA_Long']
        min_val, max_val = sma_diff.min(), sma_diff.max()
        data['Normalized_SMA'] = (sma_diff - min_val) / (max_val - min_val)
        
        # Get latest normalized value
        latest_value = data['Normalized_SMA'].iloc[-1]
        
        # Adjust normalized value based on position type
        if position.lower() == "long":
            return latest_value
        elif position.lower() == "short":
            return 1 - latest_value
        else:
            return None

    def get_values(ticker,period,anni):

        try:
            
            ticker = ticker_dict[ticker]
            ritorni = engine_period_table.start(ticker,period,anni)


            print(ritorni)

            avg_return = ritorni[1]
            long_period = ritorni[6]
            short_period = ritorni[7]

            draw_d = ritorni[3]
            draw_u = ritorni[2]

            #setta le windows delle medie in base al period

            if period in ["current_week", "current_and_next_week", "next_2_week", "next_week"]:
            
                short_window = 5
                long_window = 10
            
            else:
                
                short_window = 15
                long_window = 45



            if avg_return >= 0:

                #indice normalizzato per stagionalità
                res1 = avg_return / ritorni[4]

                #indice normalizzato per periodi
                res2 = 1-((100-long_period)/100)

                #indice normalizzato per valotilità interna
                if abs(draw_d) >= draw_u:

                    res3 = 0

                else:
                    
                    res3 = 1-(abs(draw_d)/draw_u)
                
                #indice normalizzato per medie mobili
                ticker = name_to_ticker[ticker]
                res4 = get_moving_average_signal(ticker,"long",short_window,long_window)
            
            else:
                
                #indice normalizzato per stagionalità
                res1 = abs(avg_return) / abs(ritorni[5])

                #indice normalizzato per periodi
                res2 = 1-((100-short_period)/100)

                #indice normalizzato per valotilità interna
                if draw_u >= abs(draw_d):

                    res3 = 0

                else:
                    
                    res3 = 1-(draw_u/abs(draw_d))
                
                #indice normalizzato per medie mobili
                ticker = name_to_ticker[ticker]
                res4 = get_moving_average_signal(ticker,"short",short_window,long_window)

            return res1,res2,res3,res4

        except Exception as e:
            raise ValueError(ERRORS["data_error"])

    def ponderate_values(val1,val2,val3,val4):

        weights = [0.35, 0.20, 0.30, 0.15]
        index_value = val1 * weights[0] + val2 * weights[1] + val3 * weights[2] + val4 * weights[3]
    
        return index_value

    def main(ticker,period,anni):

        try:
            
            val1, val2, val3, val4 = get_values(ticker, period, anni)

        except ValueError as e:

            return {"error": str(e)}

    
    
        index_value=ponderate_values(val1,val2,val3,val4)

        result = [round(index_value.item(),2),round(float(val1),2), round(float(val2),2), round(float(val3),2), round(float(val4),2)]

        return result



    try:

        ticker = validate_inputs(ticker,period,anni) 

    except ValueError as e:

        return {"error": str(e)}

    result = main(ticker,period,anni)



    return result


result = start("EUR/USD","current_and_next_month",3)
print(result)



