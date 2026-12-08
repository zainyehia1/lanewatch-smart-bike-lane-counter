from datetime import datetime
from threading import Lock
from flask import Flask, Response, jsonify, render_template, request

app = Flask(__name__)

# Bikes counted in the last 1-minute window
NOT_BUSY_MAX = 9      # 0-9  : Not busy
MILDLY_BUSY_MAX = 19   # 11-20 : Mildly busy, 20+ : Busy
STALE_SECONDS = 90     # no update for this long = show 0 / device offline

lock = Lock()
state = {"count": 0, "last_update": None}


def lane_status(count):
    if count <= NOT_BUSY_MAX:
        return {
            "label": "Not Busy",
            "description": "There is plenty of space in the bike lane.",
            "level": "not-busy",
        }
    if count <= MILDLY_BUSY_MAX:
        return {
            "label": "Mildly Busy",
            "description": "There are more cyclists in the lane. Ride with care.",
            "level": "mildly-busy",
        }
    return {
        "label": "Busy",
        "description": "The bike lane is crowded. Please ride with extra care.",
        "level": "busy",
    }


def current_data():
    now = datetime.now()
    with lock:
        count = state["count"]
        last = state["last_update"]

    age = (now - last).total_seconds() if last else None
    fresh = age is not None and age <= STALE_SECONDS
    if not fresh:
        count = 0                      # no recent data, so show an empty lane

    return {
        "bike_count": count,
        "status": lane_status(count),
        "device_online": fresh,
        "last_update": last.strftime("%H:%M:%S") if last else None,
        "server_time": now.strftime("%H:%M:%S"),
    }


@app.route("/")
def index():
    return render_template("index.html")


@app.get("/api/status")
def api_status():
    """Used by the web page to refresh itself."""
    return jsonify(current_data())


@app.post("/api/count")
def receive_count():
    """UPLINK from the board. Body: {"count": 12} (bikes in the last minute)
    DOWNLINK: the reply is the lane status as plain text."""
    data = request.get_json(silent=True) or {}
    try:
        count = int(data.get("count"))
    except (TypeError, ValueError):
        return Response("count must be a whole number", 400)

    if count < 0 or count > 1000:
        return Response("count out of range", 400)

    level = lane_status(count)["level"]        # the server makes the decision
    with lock:
        state["count"] = count
        state["last_update"] = datetime.now()

    print(f"Received {count} bikes -> {level}")
    return Response(level, mimetype="text/plain")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)