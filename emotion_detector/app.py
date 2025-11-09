from flask import Flask, request, jsonify
import cv2
import numpy as np
# This assumes you have a file named emotion.py with the analyze_emotion function
from deepface import DeepFace # Using deepface directly for a concrete example

app = Flask(__name__)

# A simple emotion analysis function using DeepFace
def analyze_emotion(frame):
    try:
        # The enforce_detection=False parameter will prevent crashes if no face is found
        analysis = DeepFace.analyze(frame, actions=['emotion'], enforce_detection=False)
        # DeepFace returns a list of dictionaries, one for each detected face
        if isinstance(analysis, list) and len(analysis) > 0:
            return analysis[0]['dominant_emotion']
        else:
            return "No face detected"
    except Exception as e:
        return f"Error: {str(e)}"

# Health check route
@app.route("/", methods=["GET"])
def home():
    return "Emotion API is running!", 200

@app.route("/predict", methods=["POST"])
def predict():
    try:
        if 'image' not in request.files:
            return jsonify({"error": "No image part in the request"}), 400

        file = request.files["image"]
        img_bytes = file.read()

        # Convert to OpenCV image format
        nparr = np.frombuffer(img_bytes, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        if frame is None:
            return jsonify({"error": "Could not decode image"}), 400

        # Run emotion detection
        emotion = analyze_emotion(frame)

        return jsonify({"emotion": emotion})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    # Host '0.0.0.0' makes the server accessible from your phone on the same network
    app.run(host="0.0.0.0", port=5000, debug=False)
