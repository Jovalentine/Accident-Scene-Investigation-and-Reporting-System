import os
from flask import Flask, render_template, request, jsonify, send_file
from dotenv import load_dotenv
from core.pipeline import Pipeline

load_dotenv()
app = Flask(__name__, static_folder='static', template_folder='templates')
app.config['SECRET_KEY'] = os.getenv("SECRET_KEY","dev")
STORAGE_DIR = os.getenv("STORAGE_DIR","./data/uploads")
pipeline = Pipeline(
    yolo_weights=os.getenv("YOLO_WEIGHTS","models/yolo/yolov8n.pt"),
    caption_model=os.getenv("CAPTION_MODEL","Salesforce/blip-image-captioning-base"),
    storage_dir=STORAGE_DIR
)

@app.get("/health")
def health():
    return {"ok": True}

@app.get("/")
def index():
    return render_template("index.html")

@app.post("/analyze")
def analyze():
    file = request.files.get("image")
    if not file: return jsonify({"error":"No image"}), 400
    os.makedirs(STORAGE_DIR, exist_ok=True)
    src_path = os.path.join(STORAGE_DIR, file.filename)
    file.save(src_path)
    res = pipeline.run(src_path)
    return render_template("result.html", result=res)

@app.get("/download/<path:subpath>")
def download(subpath):
    path = os.path.join(STORAGE_DIR, subpath)
    return send_file(path, as_attachment=True)

if __name__ == "__main__":
    app.run(debug=True, port=5000)
