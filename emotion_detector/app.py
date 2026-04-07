from flask import Flask, request, jsonify
import cv2
import numpy as np
from deepface import DeepFace

app = Flask(__name__)

# 🔹 Health check route
@app.route("/", methods=["GET"])
def home():
    return "🎯 Emotion API is running!", 200

@app.route("/predict", methods=["POST"])
def predict():
    try:
        file = request.files["image"]
        img_bytes = file.read()
        nparr = np.frombuffer(img_bytes, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)

        result = DeepFace.analyze(frame, actions=['emotion'], enforce_detection=False)

        if isinstance(result, list) and len(result) > 0:
            emotions = result[0]['emotion']
            dominant_emotion = result[0]['dominant_emotion']

            # 🔹 --- NEW "CONFIDENCE GAP" LOGIC --- 🔹

            # 1. Sort the emotions by score, high to low
            sorted_emotions = sorted(emotions.items(), key=lambda item: item[1], reverse=True)
            
            # 2. Get the top two
            top_emotion, top_score = sorted_emotions[0]
            second_emotion, second_score = sorted_emotions[1]

            # 3. Check the "confidence gap"
            confidence_gap = top_score - second_score

            # 4. If the gap is small (less than 15%), the model is confused.
            #    Default to "neutral" as the safest, most stable option.
            if confidence_gap < 15.0:
                final_emotion = 'neutral'
            else:
                # 5. If the gap is large, trust the dominant emotion.
                final_emotion = top_emotion
            
            # 🔹 --- END OF NEW LOGIC --- 🔹


            # --- Clean Terminal Report (for your professor) ---
            print("\n======================================")
            print("   EMOTION DETECTION REPORT")
            print("======================================")
            for emotion, score in emotions.items():
                print(f"   - {emotion.capitalize():<10}: {score:6.2f} %")
            print("--------------------------------------")
            print(f"   Top Emotion:    {top_emotion.capitalize()} ({top_score:.2f}%)")
            print(f"   Second Emotion: {second_emotion.capitalize()} ({second_score:.2f}%)")
            print(f"   Confidence Gap: {confidence_gap:.2f}%")
            print(f"   Final Decision: {final_emotion.capitalize()}")
            print("======================================\n")
            
            return jsonify({"emotion": final_emotion})
        
        else:
            print("\n======================================")
            print("   --- NO FACE DETECTED ---") 
            print("======================================\n")
            return jsonify({"emotion": "neutral"})

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)