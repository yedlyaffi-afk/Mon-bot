from flask import Flask
app = Flask(__name__)

@app.route("/")
def home():
    return "Mon Bot est en ligne ! Bravo Yedlya !"

if __name__ == "__main__":
    app.run()
