from flask import Flask, render_template, request
from admin_panel import add_or_update_food

app = Flask(__name__)

@app.route("/", methods=["GET", "POST"])
def index():
    message = ""
    if request.method == "POST":
        food_item = request.form.get("food_item", "").strip()
        category = request.form.get("category", "").strip()
        if food_item and category:
            message = add_or_update_food(food_item, category)
        else:
            message = "❌ Please fill out both fields."
    return render_template("index.html", message=message)

if __name__ == "__main__":
    app.run(debug=True)
