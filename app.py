from flask import Flask, request, jsonify
import json
import os
import threading
import time
import urllib.request

app = Flask(__name__)

ALLOWED_SERVER = "meetionmc.net:19132"
KEYS_FILE = "keys.json"

def load_keys():
    if not os.path.exists(KEYS_FILE):
        return {}
    with open(KEYS_FILE, "r") as f:
        return json.load(f)

@app.route("/validate", methods=["GET"])
def validate():
    nick      = request.args.get("nick", "").strip()
    key       = request.args.get("key", "").strip()
    server_ip = request.args.get("server", "").strip()

    if not nick or not key or not server_ip:
        return jsonify({"valid": False, "reason": "missing_data"})

    if server_ip != ALLOWED_SERVER:
        return jsonify({"valid": False, "reason": "wrong_server"})

    keys = load_keys()
    expected = keys.get(nick.lower())
    if expected and expected == key:
        return jsonify({"valid": True})

    return jsonify({"valid": False, "reason": "invalid_key"})

@app.route("/ping", methods=["GET"])
def ping():
    return "pong", 200

@app.route("/", methods=["GET"])
def index():
    return "MeetionMC Auth API v2.0 - Online"

# Anti-sleep: se hace ping a si misma cada 10 minutos
def keep_alive():
    time.sleep(60)  # espera 1 min al arrancar
    url = os.environ.get("SELF_URL", "")
    if not url:
        return
    while True:
        try:
            urllib.request.urlopen(url + "/ping", timeout=10)
        except:
            pass
        time.sleep(600)  # cada 10 minutos

threading.Thread(target=keep_alive, daemon=True).start()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
