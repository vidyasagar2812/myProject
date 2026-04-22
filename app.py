import webbrowser
from flask import Flask, render_template, request
import os

app = Flask(__name__)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/start", methods=["POST"])
def start():
    name = request.form.get("name")
    level = request.form.get("level")

    print("User:", name, "Level:", level)

    os.system(f"python pose.py {level}")

   
    try:
        with open("score.txt", "r") as f:
            score = f.read()
    except:
        score = 0

    return render_template("result.html", name=name, score=score)
if __name__ == "__main__":
    webbrowser.open("http://127.0.0.1:5000")
    app.run(debug=True)