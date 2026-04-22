from flask import Flask, render_template, request, jsonify, redirect, url_for, session
import subprocess
import sys
import json
import os
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = 'your_secret_key_here_change_this_in_production'

# Data storage
USERS_FILE = 'users.json'
HISTORY_FILE = 'word_history.json'

def load_users():
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'r') as f:
            return json.load(f)
    return {}

def save_users(users):
    with open(USERS_FILE, 'w') as f:
        json.dump(users, f)

def load_history():
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, 'r') as f:
            return json.load(f)
    return []

def save_history(history):
    with open(HISTORY_FILE, 'w') as f:
        json.dump(history, f, indent=2)

# Available gestures
GESTURES = ['hello', 'thank_you', 'sorry', 'no', 'yes', 'help']

# Home page with tabs
@app.route("/")
def home():
    if 'logged_in' in session:
        history = load_history()
        user_history = [entry for entry in history if entry.get('user') == session.get('username')]
        return render_template("enhanced_index.html", 
                             gestures=GESTURES, 
                             history=user_history,
                             session=session)
    return redirect(url_for('login'))

# Login page
@app.route("/login", methods=['GET', 'POST'])
def login():
    error = None
    success = None
    if request.method == 'POST':
        username = request.form['username'].strip()
        password = request.form['password']
        users = load_users()
        
        if username in users:
            user_data = users[username]
            stored_password = user_data['password'] if isinstance(user_data, dict) else user_data
            
            # Try to verify password
            try:
                if check_password_hash(stored_password, password):
                    session['logged_in'] = True
                    session['username'] = username
                    session['email'] = user_data['email'] if isinstance(user_data, dict) else ''
                    return redirect(url_for('home'))
            except Exception as e:
                # Fallback for old format users
                if isinstance(user_data, dict) and user_data.get('password') == password:
                    session['logged_in'] = True
                    session['username'] = username
                    session['email'] = user_data.get('email', '')
                    return redirect(url_for('home'))
                elif stored_password == password:
                    session['logged_in'] = True
                    session['username'] = username
                    return redirect(url_for('home'))
        
        error = 'Invalid username or password'
    
    return render_template("enhanced_login.html", error=error, success=success)

# Logout
@app.route("/logout")
def logout():
    session.pop('logged_in', None)
    session.pop('username', None)
    return redirect(url_for('login'))

# Signin page
@app.route("/signin", methods=['GET', 'POST'])
def signin():
    error = None
    success = None
    if request.method == 'POST':
        username = request.form['username'].strip()
        email = request.form['email'].strip()
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        
        users = load_users()
        
        # Validation
        if len(username) < 3:
            error = 'Username must be at least 3 characters long'
        elif len(username) > 20:
            error = 'Username must be less than 20 characters long'
        elif not username.replace('_', '').isalnum():
            error = 'Username can only contain letters, numbers, and underscores'
        elif '@' not in email or '.' not in email:
            error = 'Please enter a valid email address'
        elif len(password) < 6:
            error = 'Password must be at least 6 characters long'
        elif password != confirm_password:
            error = 'Passwords do not match'
        elif username in users:
            error = 'Username already exists'
        else:
            # Store user with email
            users[username] = {
                'password': generate_password_hash(password),
                'email': email,
                'created_at': datetime.now().isoformat()
            }
            save_users(users)
            success = 'Account created successfully! Please login.'
    
    return render_template("enhanced_signin.html", error=error, success=success)

# Word builder API
@app.route("/api/build_word", methods=['POST'])
def build_word():
    if 'logged_in' not in session:
        return jsonify({"error": "Not logged in"}), 401
    
    data = request.json
    word = data.get('word', '').strip().lower()
    gestures = data.get('gestures', [])
    
    if not word:
        return jsonify({"error": "Word cannot be empty"}), 400
    
    # Validate gestures
    invalid_gestures = [g for g in gestures if g not in GESTURES]
    if invalid_gestures:
        return jsonify({"error": f"Invalid gestures: {', '.join(invalid_gestures)}"}), 400
    
    # Save to history
    history = load_history()
    entry = {
        'id': len(history) + 1,
        'user': session.get('username'),
        'word': word,
        'gestures': gestures,
        'timestamp': datetime.now().isoformat(),
        'type': 'manual'
    }
    history.append(entry)
    save_history(history)
    
    return jsonify({
        "message": "Word built successfully",
        "entry": entry
    })

# Import expanded vocabulary
from expanded_vocabulary import get_gestures_for_word, get_word_suggestions, get_all_words, search_words_by_prefix, get_word_categories

# Get word suggestions based on gestures
@app.route("/api/suggest_words", methods=['POST'])
def suggest_words():
    if 'logged_in' not in session:
        return jsonify({"error": "Not logged in"}), 401
    
    data = request.json
    gestures = data.get('gestures', [])
    
    # Use expanded vocabulary database
    suggestions = get_word_suggestions(gestures)
    
    return jsonify({"suggestions": suggestions})

# Get autocomplete suggestions
@app.route("/api/autocomplete", methods=['POST'])
def autocomplete():
    if 'logged_in' not in session:
        return jsonify({"error": "Not logged in"}), 401
    
    data = request.json
    prefix = data.get('prefix', '').strip()
    
    if len(prefix) < 2:
        return jsonify({"suggestions": []})
    
    # Search for words starting with prefix
    suggestions = search_words_by_prefix(prefix)[:15]
    
    return jsonify({"suggestions": suggestions})

# Get all available words
@app.route("/api/all_words", methods=['GET'])
def get_all_available_words():
    if 'logged_in' not in session:
        return jsonify({"error": "Not logged in"}), 401
    
    all_words = get_all_words()
    return jsonify({"words": all_words})

# Get word categories
@app.route("/api/categories", methods=['GET'])
def get_categories():
    if 'logged_in' not in session:
        return jsonify({"error": "Not logged in"}), 401
    
    categories = get_word_categories()
    return jsonify({"categories": categories})

# Get gestures for a specific word
@app.route("/api/get_gestures", methods=['POST'])
def get_gestures_for_word_api():
    if 'logged_in' not in session:
        return jsonify({"error": "Not logged in"}), 401
    
    data = request.json
    word = data.get('word', '').strip()
    
    if not word:
        return jsonify({"error": "Word cannot be empty"}), 400
    
    gestures = get_gestures_for_word(word)
    
    return jsonify({"word": word, "gestures": gestures})

# Delete history entry
@app.route("/api/delete_history/<int:entry_id>", methods=['DELETE'])
def delete_history_entry(entry_id):
    if 'logged_in' not in session:
        return jsonify({"error": "Not logged in"}), 401
    
    history = load_history()
    username = session.get('username')
    
    # Find and delete the entry
    updated_history = [entry for entry in history 
                      if not (entry.get('id') == entry_id and entry.get('user') == username)]
    
    if len(updated_history) == len(history):
        return jsonify({"error": "Entry not found"}), 404
    
    save_history(updated_history)
    return jsonify({"message": "Entry deleted successfully"})

# Clear all history for user
@app.route("/api/clear_history", methods=['DELETE'])
def clear_history():
    if 'logged_in' not in session:
        return jsonify({"error": "Not logged in"}), 401
    
    history = load_history()
    username = session.get('username')
    
    # Keep only entries from other users
    updated_history = [entry for entry in history if entry.get('user') != username]
    
    save_history(updated_history)
    return jsonify({"message": "History cleared successfully"})

# Start camera detection
@app.route("/start")
def start_detection():
    if 'logged_in' not in session:
        return redirect(url_for('login'))
    
    # Check if camera is available
    import cv2
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        cap.release()
        return jsonify({"error": "Camera not available. Please check your camera connection."})
    cap.release()
    
    try:
        subprocess.Popen([sys.executable, "camera_fixed.py"])
        return jsonify({"message": "Camera detection started successfully"})
    except Exception as e:
        return jsonify({"error": f"Error starting camera: {e}"})

# Get user statistics
@app.route("/api/stats")
def get_stats():
    if 'logged_in' not in session:
        return jsonify({"error": "Not logged in"}), 401
    
    history = load_history()
    username = session.get('username')
    user_history = [entry for entry in history if entry.get('user') == username]
    
    # Calculate statistics
    total_words = len(user_history)
    gesture_counts = {}
    for entry in user_history:
        for gesture in entry.get('gestures', []):
            gesture_counts[gesture] = gesture_counts.get(gesture, 0) + 1
    
    most_used_gesture = max(gesture_counts.items(), key=lambda x: x[1])[0] if gesture_counts else None
    
    return jsonify({
        "total_words": total_words,
        "gesture_counts": gesture_counts,
        "most_used_gesture": most_used_gesture
    })

# Text-to-speech API
@app.route("/api/speak", methods=['POST'])
def speak_text():
    if 'logged_in' not in session:
        return jsonify({"error": "Not logged in"}), 401
    
    data = request.json
    text = data.get('text', '').strip()
    
    if not text:
        return jsonify({"error": "Text cannot be empty"}), 400
    
    try:
        import pygame
        pygame.mixer.init()
        
        # Initialize text-to-speech
        import pyttsx3
        engine = pyttsx3.init()
        
        # Set properties
        engine.setProperty('rate', 150)    # Speed of speech
        engine.setProperty('volume', 0.9)  # Volume level
        
        # Save speech to file
        temp_file = f"temp_speech_{session.get('username')}_{int(time.time())}.wav"
        engine.save_to_file(text, temp_file)
        engine.runAndWait()
        
        return jsonify({
            "message": "Text converted to speech successfully",
            "audio_file": temp_file
        })
        
    except ImportError:
        # Fallback if pyttsx3 is not available
        return jsonify({
            "message": "Text-to-speech not available. Please install pyttsx3.",
            "text": text
        }), 501
    except Exception as e:
        return jsonify({"error": f"Text-to-speech error: {str(e)}"}), 500

if __name__ == "__main__":
    app.run(debug=False, port=5000)
