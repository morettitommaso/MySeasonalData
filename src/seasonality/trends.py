import engine_auto 
import json

def start():

    def get_max_return_assets(data, top_n=3):
        return sorted(data, key=lambda x: abs(x[2]), reverse=True)[:top_n] if data else []

    def get_max_from_top3(top3_assets):
        return max(top3_assets, key=lambda x: abs(x[2])) if top3_assets else None

    def filter_top_10(data):
        return [{"name": x[0],"ticker": x[1], "value": x[2], "long": x[7],"short": x[8]} for x in data]

    def filter_max_from_each(data):
        return {"name": data[0],"ticker": data[1],"value": data[2]} if data else None

    def main():

        dati_f = engine_auto.start("forex","next_week",10)
        dati_i = engine_auto.start("indicies","next_week",10)
        dati_s = engine_auto.start("stocks","next_week",10)
        dati_c = engine_auto.start("commodities","next_week",10)

        best_forex = get_max_return_assets(dati_f.get("classifica_long", []) + dati_f.get("classifica_short", []))
        best_indicies = get_max_return_assets(dati_i.get("classifica_long", []) + dati_i.get("classifica_short", []))
        best_stocks = get_max_return_assets(dati_s.get("classifica_long", []) + dati_s.get("classifica_short", []))
        best_commodities = get_max_return_assets(dati_c.get("classifica_long", []) + dati_c.get("classifica_short", []))

        all_best = best_forex + best_indicies + best_stocks + best_commodities

        top_10 = sorted(all_best, key=lambda x: abs(x[2]), reverse=True)[:10]

        max_forex = get_max_from_top3(best_forex)
        max_indicies = get_max_from_top3(best_indicies)
        max_stocks = get_max_from_top3(best_stocks)
        max_commodities = get_max_from_top3(best_commodities)

        results = {

            "top_10": filter_top_10(top_10),
            "max_from_each_asset_class": {
                "forex": filter_max_from_each(max_forex),
                "indicies": filter_max_from_each(max_indicies),
                "stocks": filter_max_from_each(max_stocks),
                "commodities": filter_max_from_each(max_commodities)
            }

        }

        return results
    
    result = main()

    return result


result = start()
print(result)

with open("./json/seasonality_trends.json", "w") as f:
    json.dump(result, f, indent=4)
