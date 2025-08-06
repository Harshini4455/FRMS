from flask import Flask, render_template, request, jsonify
import cv2
import numpy as np
from tensorflow.keras.models import load_model
from tensorflow.keras.optimizers import Adam
from io import BytesIO
import base64
import os

app = Flask(__name__)

# Load pre-trained models
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
emotion_model = load_model('static/models/emotion_model.hdf5', compile=False)
emotion_model.compile(optimizer=Adam(learning_rate=1e-4), loss='categorical_crossentropy', metrics=['accuracy'])
print(f"Model input shape: {emotion_model.input_shape}")
# Emotion labels
EMOTIONS = ["angry", "disgust", "fear", "happy", "sad", "surprise", "neutral"]

# Music playlists mapped to emotions (YouTube Music links)
PLAYLISTS = {
    "angry": "https://music.youtube.com/search?q=angry+songs+hindi",
    "disgust": "https://music.youtube.com/search?q=disguist+songs+hindi",
    "fear": "https://music.youtube.com/search?q=fearful+songs+hindi",
    "happy": "https://music.youtube.com/search?q=happy+songs",
    "sad": "https://music.youtube.com/search?q=sad+songs",
    "surprise": "https://music.youtube.com/search?q=surprised+songs",
    "neutral": "https://music.youtube.com/search?q=neutral+songs"
}

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/detect', methods=['POST'])
def detect_emotion():
    try:
        if 'image' not in request.files:
            return jsonify({"error": "No image provided"}), 400
        
        # Read image file
        file = request.files['image']
        img_bytes = file.read()
        nparr = np.frombuffer(img_bytes, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            return jsonify({"error": "Invalid image format"}), 400
        
        # Convert to grayscale
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        
        # Detect faces
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        
        if len(faces) == 0:
            return jsonify({"error": "No face detected"}), 400
        
        # Process first face only
        (x, y, w, h) = faces[0]
        face = gray[y:y+h, x:x+w]
        
        # Resize face to match model's expected input (64x64)
        face = cv2.resize(face, (64, 64))
        face = face.astype("float32") / 255.0
        face = np.expand_dims(face, axis=-1)
        face = np.expand_dims(face, axis=0)
        
        # Predict emotion
        preds = emotion_model.predict(face, verbose=0)[0]
        emotion = EMOTIONS[preds.argmax()]
        playlist_url = PLAYLISTS.get(emotion, PLAYLISTS["neutral"])
        
        # Draw rectangle around face
        cv2.rectangle(img, (x, y), (x+w, y+h), (255, 0, 0), 2)
        
        # Convert image to base64 for display
        _, buffer = cv2.imencode('.jpg', img)
        img_str = base64.b64encode(buffer).decode('utf-8')
        
        return jsonify({
            "emotion": emotion,
            "playlist_url": playlist_url,
            "processed_image": img_str
        })
        
    except Exception as e:
        print(f"Error in detection: {str(e)}")
        return jsonify({"error": "Internal server error during emotion detection"}), 500

@app.route('/results')
def show_results():
    emotion = request.args.get('emotion', 'neutral')
    playlist_url = PLAYLISTS.get(emotion, PLAYLISTS['neutral'])
    processed_image = request.args.get('processed_image', '')
    
    return render_template('results.html',
                         emotion=emotion,
                         playlist_url=playlist_url,
                         processed_image=processed_image)

if __name__ == '__main__':
    app.run(debug=True)