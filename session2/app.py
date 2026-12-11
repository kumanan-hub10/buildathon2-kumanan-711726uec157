from flask import Flask

app = Flask(__name__)


@app.route("/")
def home():
    return "<h1>Hello from Flask! 👋</h1>"


if __name__ == "__main__":
    app.run(debug=True, port=8000)

    # Go into the session2 folder (from the main repo folder; from session1 use: cd ../session2)

