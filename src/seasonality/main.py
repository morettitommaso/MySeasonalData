#engine
import engine_auto
import engine_period_table
import engine_period_correlation
import score




from flask import Flask, request, jsonify
from error_message import ERRORS

valid_years = {3, 5, 7, 10, 15, 20}


app = Flask(__name__)





#http://127.0.0.1:5000/engine_auto?asset_class=forex&period=next_month&anni=5

@app.route('/engine_auto', methods=['GET'])
def auto():
    
    asset_class = request.args.get('asset_class')
    period = request.args.get('period')
    anni = request.args.get('anni', type=int)
    
    if not asset_class or not period or not isinstance(anni, int):
        return jsonify({"error": "Invalid parameters"}), 400
    
    if anni not in valid_years:
        return jsonify({"error": ERRORS["invalid_years"].format(user_years=anni)}), 400

    try:
        result = engine_auto.start(asset_class,period,anni)

    except ValueError as e: 
        return jsonify({"error": str(e)}), 400 
    
    except Exception as e:
        return jsonify({"error": "An error occurred during processing."}), 500
    
    return jsonify(result)




#http://127.0.0.1:5000/engine_period_table?ticker=EUR/USD&period=next_month&anni=5

@app.route('/engine_period_table', methods=['GET'])
def per():
    
    ticker = request.args.get('ticker')
    period = request.args.get('period')
    anni = request.args.get('anni', type=int)
    
    if not ticker or not period or not isinstance(anni, int):
        return jsonify({"error": "Invalid parameters"}), 400
    
    if anni not in valid_years:
        return jsonify({"error": ERRORS["invalid_years"].format(user_years=anni)}), 400

    try:
        result = engine_period_table.start(ticker,period, anni)

    except ValueError as e: 
        return jsonify({"error": str(e)}), 400 
    
    except Exception as e:
        return jsonify({"error": "An error occurred during processing."}), 500
    
    return jsonify(result)




#http://127.0.0.1:5000/engine_period_correlation?ticker=EUR/USD&period=next_month&anni=5

@app.route('/engine_period_correlation', methods=['GET'])
def per_cor():
    
    ticker = request.args.get('ticker')
    period = request.args.get('period')
    anni = request.args.get('anni', type=int)
    
    if not ticker or not period or not isinstance(anni, int):
        return jsonify({"error": "Invalid parameters"}), 400
    
    if anni not in valid_years:
        return jsonify({"error": ERRORS["invalid_years"].format(user_years=anni)}), 400

    try:
        result = engine_period_correlation.start(ticker,period,anni)

    except ValueError as e: 
        return jsonify({"error": str(e)}), 400 
    
    except Exception as e:
        return jsonify({"error": "An error occurred during processing."}), 500
    
    return jsonify(result)



#http://127.0.0.1:5000/score?ticker=EUR/USD&period=next_week&anni=5

@app.route('/score', methods=['GET'])
def scor():
    
    ticker = request.args.get('ticker')
    period = request.args.get('period')
    anni = request.args.get('anni', type=int)
    
    if not ticker or not period or not isinstance(anni, int):
        return jsonify({"error": "Invalid parameters"}), 400
    
    if anni not in valid_years:
        return jsonify({"error": ERRORS["invalid_years"].format(user_years=anni)}), 400

    try:
        result = score.start(ticker,period,anni)

    except ValueError as e: 
        return jsonify({"error": str(e)}), 400 
    
    except Exception as e:
        return jsonify({"error": "An error occurred during processing."}), 500
    
    return jsonify(result)





if __name__ == '__main__':
    app.run(debug=True)


"""if __name__ == '__main__':
    app.run(host = "0.0.0.0",port = 5000)"""