from flask import Flask, request, jsonify
from flask_caching import Cache
from ticketing_agent import get_best_concerts 
from princess_diaries import princess_diaries
from blankety_func import impute_missing_values
from investiage import investigate
from trading import evaluate_latex_formula
from fog_of_wall import fog_of_wall
from ink_archive import ink_archive
from trading_bot import trading_bot
from flask_cors import CORS 
from mages_gambit import calculate_time
from slsm import slsm

app = Flask(__name__)
CORS(app, resources={
    r"/*": {
        "origins": "*",
        "methods": ["GET", "POST", "PUT", "DELETE", "OPTIONS"],
        "allow_headers": ["Content-Type", "Authorization"]
    }
})
cache = Cache(app, config={'CACHE_TYPE': 'SimpleCache'})

@app.route('/hello')
def hello_world():
    return 'Hello World!'

@app.get('/trivia')
def trivia():
    return {
        "answers": [
            3, #1
            1, #2
            2, #3
            2, #4
            3, #5
            4, #6
            4, #7
            5, #8
            4, #9
            3, #10
            3, #11
            3, #12
            4, #13
            1, #14
            2, #15
            1, #16
            1, #17
            2, #18
            2, #19
            1, #20
            1, #21
            2, #22
            3, #23
            5, #24
            2, #25
        ]
    }

@app.route('/ticketing-agent', methods=['POST'])
def ticketing_agent():
    payload = request.get_json()
    result = get_best_concerts(payload)
    return jsonify(result), 200

@app.route('/princess-diaries', methods=['POST'])
def princess_diaries_route():
    payload = request.get_json()
    result = princess_diaries(payload)
    return jsonify(result), 200

@app.route('/investigate', methods=['POST'])
def investigate_route():
    payload = request.get_json()
    result = investigate(payload)
    return jsonify(result), 200

@app.route("/fog-of-wall", methods=['POST'])
def fog_of_wall_route():
    payload = request.get_json()
    result = fog_of_wall(payload, cache)
    return jsonify(result), 200
    

@app.route('/blankety', methods=['POST'])
def blankety():
    data = request.get_json()
    
    try:
        completed_series = impute_missing_values(data.get("series", []))
        return jsonify({"answer": completed_series}), 200
    except Exception as e:
        print(f"Error in blankety route: {e}")
        return jsonify({"error": f"An error occurred: {str(e)}"}), 500

@app.route('/trading-formula', methods=['POST'])
def trading_formula():
    payload = request.get_json()
    print(payload)
    try:
        result = evaluate_latex_formula(payload)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": f"An error occurred: {str(e)}"}), 500  
    
@app.route('/The-Ink-Archive', methods=['POST'])
def ink_archive_route():
    payload = request.get_json()
    result = ink_archive(payload)
    return jsonify(result), 200

@app.route('/duolingo-sort', methods=['POST'])
def duolingo_sort():
    from duolingo import sort
    payload = request.get_json()
    print(f"Payload: {payload}")
    try:
        result = sort(payload)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": f"An error occurred: {str(e)}"}), 500

@app.route("/", methods=['POST'])
def sailing_club_route():
    from sailing import process_test_cases
    payload = request.get_json()
    print(f"received payload: {payload}")
    print(f"type of payload: {type(payload)}")
    testCases = payload.get("testCases")
    print(f"received testCases: {testCases}")
    try:
        print(f"Test cases: {testCases}")
        result = process_test_cases(testCases)
        print(f"Result: {result}")
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": f"An error occurred: {str(e)}"}), 500

@app.route('/2048', methods=['POST'])
def game_2048():
    from logic_2048 import process_2048_move
    
    try:
        payload = request.get_json(force=True)
        
        if not payload:
            return jsonify({"error": "No JSON payload received"}), 400
        
        grid = payload.get("grid")
        merge_direction = payload.get("mergeDirection")
        
        if not grid or not merge_direction:
            return jsonify({"error": "Missing grid or mergeDirection"}), 400
        
        print(f"Received grid: {grid}")
        print(f"Merge direction: {merge_direction}")
        
        result = process_2048_move(grid, merge_direction)
        response = jsonify(result)
        response.headers.add('Access-Control-Allow-Origin', '*')
        return response, 200

    except Exception as e:
        print(f"Error in 2048 route: {e}")
        return jsonify({"error": f"An error occurred: {str(e)}"}), 500

@app.route('/trading-bot', methods=['POST'])
def trading_bot_route():
    payload = request.get_json()
    result = trading_bot(payload)
    return jsonify(result), 200

@app.route("/the-mages-gambit", methods=['POST'])
def the_mages_gambit_route():
    payload = request.get_json()
    result = calculate_time(payload)
    return jsonify(result), 200

@app.route("/mst-calculation", methods=['POST'])
def mst_route():
    from mst import process_image_and_compute_mst
    payload = request.get_json()
    print(payload, flush=True)
    result = process_image_and_compute_mst(payload)
    return jsonify(result), 200

@app.route('/chasetheflag', methods=['POST'])
def chaseflag():
    response_data = {
        "challenge1": "",
        "challenge2": "",
        "challenge3": "",
        "challenge4": "",
        "challenge5": ""
    }
    return jsonify(response_data), 200

@app.route('/operation-safeguard', methods=['POST'])
def operation_safeguard_route():
    from operation_safeguard import solve
    payload = request.get_json()
    print(payload, flush=True)
    try:
        result = solve(payload)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": f"An error occurred: {str(e)}"}), 500
    
slsm_solution = [2,6,2,6,2,6,2,6,5,5,5,5,5,5,6,5,5,5,5,5,5,6,5,5,5,5,5,5,6,5,5,5,5,5,5,6,5,5,5,5,5,5,6,5,5,5,5,5,5,6,5,5,5,5,5,5,6,5,5,5,5,5,5,6,5,5,5,5,5,5,6,5,5,5,5,5,5,6,5,5,5,5,5,5,3]    
    
@app.route("/slp", methods=['POST'])
def slsm_route():
    # return slsm_solution
    payload = request.get_json()
    print(payload, flush=True)
    result = slsm(payload)
    return result, 200
    
@app.route("/slpu", methods=['POST'])
def slsm_route2():
    # return slsm_solution
    payload = request.get_json()
    print(payload, flush=True)
    result = slsm(payload)
    return result, 200

@app.route("/slsm", methods=['POST'])
def slsm_route3():
    # return slsm_solution
    payload = request.get_json()
    print(payload, flush=True)
    result = slsm(payload)
    return result, 200

if __name__ == '__main__':
    app.run()