from flask import Flask, jsonify, render_template, request

from network import NODES, Network

app = Flask(__name__)
net = Network()


@app.get("/")
def index():
    return render_template("index.html", nodes=NODES)


@app.get("/api/cars")
def cars():
    return jsonify(net.state())


@app.post("/api/<action>")
def action(action):
    d = request.get_json(silent=True) or {}
    try:
        if action == "add":
            net.add(str(d["id"]).strip().upper(), int(d["node"]))
        elif action == "move":
            net.move(d["id"], int(d["node"]))
        elif action == "remove":
            net.remove(d["id"])
        elif action == "reset":
            net.reset()
        elif action == "demo":          # XE01: 3 → 9 → 17 → 25
            net.reset()
            for n in (9, 17, 25):
                net.move("XE01", n)
        elif action == "search":
            return jsonify(net.search(d["id"], int(d["start"]), [int(x) for x in d.get("group", [])]))
        else:
            return jsonify(error="Lệnh không hợp lệ"), 404
    except (ValueError, KeyError, TypeError) as e:
        return jsonify(error=str(e)), 400
    return jsonify(net.state())


if __name__ == "__main__":
    app.run(debug=True)
