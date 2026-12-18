import threading
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template
load_dotenv()
import monitor

app = Flask(__name__)

@app.route("/")
def dashboard():
    return render_template("index.html")

@app.route("/api/state")
def state():
    with monitor.LOCK:
        return jsonify(monitor.STATE)

if __name__ == "__main__":
    threading.Thread(target=monitor.run_forever, daemon=True).start()
    app.run(host="0.0.0.0", port=8000)
