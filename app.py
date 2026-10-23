from flask import Flask,request,render_template
import sqlite3

app = Flask(__name__)

@app.route("/")
def home():
   return render_template("index.html", content="Testando")

if __name__ == "__main__":
    app.run(debug=True)