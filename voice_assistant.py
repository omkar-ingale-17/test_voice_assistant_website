from flask import Flask, request, jsonify
import webbrowser
import datetime
from gtts import gTTS
import os
import pygame
import time
import uuid
from flask_cors import CORS

app = Flask(__name__)
CORS(app)  # ✅ Allow frontend requests

def speak(text):
    """Convert text to speech, play it, and delete the file immediately."""
    try:
        # Generate unique filename
        filename = f"{uuid.uuid4()}.mp3"
        
        # Create TTS and save to file
        tts = gTTS(text=text, lang='en')
        tts.save(filename)
        
        # Initialize pygame mixer and play audio
        pygame.mixer.init()
        pygame.mixer.music.load(filename)
        pygame.mixer.music.play()
        
        # Wait for playback to finish
        while pygame.mixer.music.get_busy():
            time.sleep(0.1)
        
        # Cleanup
        pygame.mixer.music.unload()
        pygame.mixer.quit()
        
        # Delete the audio file immediately
        if os.path.exists(filename):
            os.remove(filename)
            print(f"Deleted audio file: {filename}")
        
        return True  # Return success
        
    except Exception as e:
        print(f"Error in speech: {e}")
        # Clean up any leftover files
        if 'filename' in locals() and os.path.exists(filename):
            os.remove(filename)
        return False

def respond_to_query(query):
    """Process and respond to the user's query."""
    response = ""

    if 'hello' in query or 'hi' in query:
        response = "Hello, nice to meet you."
    elif 'your name' in query:
        response = "I am your virtual assistant."
    elif 'search' in query:
        search_term = query.replace('search', '').strip()
        response = f"Searching for {search_term} on Google."
        webbrowser.open(f"https://www.google.com/search?q={search_term}")
    elif 'play' in query:
        song = query.split('play')[-1].strip()
        webbrowser.open(f"https://www.youtube.com/results?search_query={song}")
        response = f"Playing {song}"
    elif 'time' in query:
        response = f"The current time is {datetime.datetime.now().strftime('%I:%M %p')}."
    elif 'date' in query:
        response = f"Today's date is {datetime.datetime.now().strftime('%B %d, %Y')}."
    elif 'exit' in query or 'quit' in query:
        response = "Goodbye! Have a nice day."
        exit()
    else:
        response = "Sorry, I didn't understand that command."

    # Play the audio on server side (no file remains)
    speak_success = speak(response)
    
    return {"response": response, "audio_played": speak_success}

@app.route('/process', methods=['POST'])
def process_voice():
    data = request.json
    if not data or "text" not in data:
        return jsonify({"error": "Invalid request"}), 400

    user_input = data["text"].lower()
    
    # ✅ Call the actual assistant logic
    result = respond_to_query(user_input)
    
    # Get actual audio duration
    audio_duration = len(result["response"]) * 0.05  # Rough estimate: 50ms per character
    
    return jsonify({
        "response": result["response"],
        "audio_played": result["audio_played"],
        "audio_duration": audio_duration  # Send duration to frontend
    })

if __name__ == '__main__':
    # Install required: pip install flask flask-cors gtts pygame
    app.run(host="0.0.0.0", port=5000)