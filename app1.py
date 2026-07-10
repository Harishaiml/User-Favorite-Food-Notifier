from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from recommendation_system import FoodRecommender

app = Flask(__name__, static_folder='.')
CORS(app)

# Initialize recommender
recommender = FoodRecommender("userdata.csv", "fooddata.csv")

# Serve the frontend
@app.route('/', methods=['GET'])
def index():
    return send_from_directory('.', 'index.html')

# Recommendation endpoint
@app.route('/recommend', methods=['POST'])
def recommend():
    data = request.get_json()
    user_id = data.get("user_id")

    if user_id not in recommender.user_data['UserID'].values:
        return jsonify({"status": "error", "message": "User not found"}), 404

    status, msg = recommender.recommend(user_id)
    return jsonify({"status": status, "message": msg})

if __name__ == "__main__":
    app.run(host='0.0.0.0', port=5000, debug=True)
