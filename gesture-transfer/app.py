
from flask import Flask, send_from_directory, request, jsonify
import os


app = Flask(__name__)
BUFFER_DIR = "buffer"

# Add a global state for file readiness
import time

# Add a global state for file readiness and last files_copied event
server_state = {
    "files_ready": False,
    "last_files_copied": 0  # timestamp of last files_copied event
}



@app.route("/")
def index():
    return send_from_directory("static", "index.html")

@app.route("/receiver.html")
def receiver():
    return send_from_directory("static", "receiver.html")

@app.route("/files/<path:filename>")
def download_file(filename):
    return send_from_directory(BUFFER_DIR, filename, as_attachment=True)

# API endpoint to get list of files
@app.route("/api/files", methods=["GET"])
def get_files():
    files = os.listdir(BUFFER_DIR)
    return jsonify(files)


# API endpoint to notify files copied (fist closed)

# API endpoint to notify files copied (fist closed)
@app.route("/api/files_copied", methods=["POST"])
def files_copied():
    print("[Server] Files copied event received. Notifying clients...")
    server_state["files_ready"] = False
    server_state["last_files_copied"] = int(time.time())
    return jsonify({"status": "files_updated"})

# API endpoint to get last files_copied event timestamp
@app.route("/api/last_files_copied", methods=["GET"])
def last_files_copied():
    return jsonify({"timestamp": server_state["last_files_copied"]})


# API endpoint to notify files ready (fist released)
@app.route("/api/files_ready", methods=["POST"])
def files_ready():
    print("[Server] Files ready event received. Notifying clients...")
    server_state["files_ready"] = True
    return jsonify({"status": "files_ready_to_download"})

# API endpoint to get files ready state (for polling)
@app.route("/api/files_ready", methods=["GET"])
def get_files_ready():
    if server_state["files_ready"]:
        return jsonify({"status": "files_ready_to_download"})
    else:
        return jsonify({"status": "waiting"})


# API endpoint to set random text (POST)
@app.route("/api/random_text", methods=["POST"])
def set_random_text():
    data = request.get_json()
    text = data.get("text", "")
    with open(os.path.join(BUFFER_DIR, "text.txt"), "w", encoding="utf-8") as f:
        f.write(text)
    return jsonify({"status": "ok"})

# API endpoint to get random text (GET)
@app.route("/api/random_text", methods=["GET"])
def get_random_text():
    try:
        with open(os.path.join(BUFFER_DIR, "text.txt"), "r", encoding="utf-8") as f:
            text = f.read()
    except Exception:
        text = ""
    return jsonify({"text": text})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
