from flask import Flask, render_template

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")  # 之後會做 templates/index.html

if __name__ == "__main__":
    app.run(debug=True)