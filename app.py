import os
import sys
import datetime
from dotenv import load_dotenv

# Force UTF-8 encoding for standard output/error to prevent crash on Windows console
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if sys.stderr.encoding != 'utf-8':
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

load_dotenv()

# Add local ffmpeg bin to PATH for Manim
ffmpeg_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ffmpeg-bin", "bin")
if ffmpeg_path not in os.environ["PATH"]:
    os.environ["PATH"] = ffmpeg_path + os.pathsep + os.environ["PATH"]

from flask import Flask, redirect, url_for, session, render_template, jsonify, request, send_from_directory
from authlib.integrations.flask_client import OAuth
from pymongo import MongoClient
from Agents import AgentManager
from memory import recall, get_student_context
import threading

app = Flask(__name__,
            template_folder=os.path.join("frontend", "dist"),
            static_folder=os.path.join("frontend", "dist"),
            static_url_path="")
app.secret_key = os.getenv("FLASK_SECRET_KEY", "super_secret_fallback")

# Session Config
app.config['SESSION_COOKIE_NAME'] = 'matai-session'
app.config['SESSION_COOKIE_SAMESITE'] = 'Lax'

# MongoDB Config — fully resilient to missing/down MongoDB
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/matai")
db, users_col, queries_col = None, None, None
try:
    client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=3000)
    # Safely extract database name from URI
    from urllib.parse import urlparse
    parsed = urlparse(MONGO_URI)
    db_name = parsed.path.strip("/") if parsed.path and parsed.path.strip("/") else "matai"
    db = client[db_name]
    users_col = db.users
    queries_col = db.queries

    # Create indexes
    queries_col.create_index([("user_id", 1), ("created_at", -1)])
    users_col.create_index("google_id", unique=True)
    # Force a server check to confirm connection
    client.admin.command('ping')
    print("[SUCCESS] Connected to MongoDB.")
except Exception as e:
    db, users_col, queries_col = None, None, None
    print(f"[WARNING] Could not connect to MongoDB. Database features disabled. Error: {e}")

# Google OAuth Setup
oauth = OAuth(app)
google = oauth.register(
    name='google',
    client_id=os.getenv("GOOGLE_CLIENT_ID"),
    client_secret=os.getenv("GOOGLE_CLIENT_SECRET"),
    server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
    client_kwargs={'scope': 'openid email profile'}
)

# Authentication Wrapper (Disabled)
def login_required(f):
    def wrapper(*args, **kwargs):
        # Auth disabled
        return f(*args, **kwargs)
    wrapper.__name__ = f.__name__
    return wrapper

# ----------------- ROUTES ----------------- #

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/login')
def login():
    redirect_uri = url_for('authorize', _external=True)
    return google.authorize_redirect(redirect_uri)

@app.route('/auth/callback')
def authorize():
    token = google.authorize_access_token()
    resp = google.get('https://openidconnect.googleapis.com/v1/userinfo')
    user_info = resp.json()
    
    google_id = user_info.get("sub")
    email = user_info.get("email")
    name = user_info.get("name")
    
    # Store/Update in MongoDB
    if users_col is not None:
        try:
            users_col.update_one(
                {"google_id": google_id},
                {"$set": {"email": email, "name": name}, 
                 "$setOnInsert": {"created_at": datetime.datetime.utcnow()}},
                upsert=True
            )
        except Exception as e:
            print(f"Skipping DB insert due to error: {e}")
    
    session['user'] = {
        "google_id": google_id,
        "email": email,
        "name": name
    }
    return redirect(url_for('solve'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('home'))

@app.route('/solve')
# @login_required
def solve():
    return render_template('solve.html')

@app.route('/history')
# @login_required
def history():
    user_id = session.get('user', {}).get('google_id', 'anonymous')
    queries = []
    if queries_col is not None:
        try:
            queries = list(queries_col.find({"user_id": user_id}).sort("created_at", -1).limit(10))
            for q in queries:
                q['_id'] = str(q['_id'])
        except Exception as e:
            print(f"Skipping DB fetch due to error: {e}")
        
    return render_template('history.html', queries=queries)

@app.route('/solution', methods=['POST'])
def solution():
    # Auth disabled
    # if 'user' not in session:
    #     return jsonify({"error": "Unauthorized"}), 401
    
    data = request.get_json()
    question = data.get("question") or data.get("name")
    aspect_ratio = data.get("aspect_ratio", "landscape")
    if not question:
        return jsonify({"error": "No question provided"}), 400
        
    try:
        # Call AgentManager with user_id for memory personalization
        user_id = session.get('user', {}).get('google_id', 'anonymous')
        result = AgentManager(question, user_id=user_id, aspect_ratio=aspect_ratio)
        
        # Save to DB
        if queries_col is not None:
            try:
                queries_col.insert_one({
                    "user_id": session.get('user', {}).get('google_id', 'anonymous'),
                    "question": question,
                    "html_solution": result.get("html_solution", ""),
                    "video_path": result.get("video_url", ""),
                    "created_at": datetime.datetime.utcnow()
                })
            except Exception as e:
                print(f"Skipping DB insert due to error: {e}")
        
        return jsonify(result), 200
        
    except Exception as e:
        print(f"Error in /solution: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500

@app.route('/quiz-result', methods=['POST'])
def quiz_result():
    """Store quiz results in student memory for personalization loop."""
    from memory import store_quiz_result

    data = request.get_json()
    user_id = session.get('user', {}).get('google_id', 'anonymous')
    question_text = data.get("question", "")
    was_correct = data.get("correct", False)
    topic_tags = data.get("tags", ["general-math"])

    try:
        store_quiz_result(
            user_id=user_id,
            question_text=question_text,
            was_correct=was_correct,
            topic_tags=topic_tags,
        )
        return jsonify({"status": "stored"}), 200
    except Exception as e:
        print(f"Error storing quiz result: {e}")
        return jsonify({"error": str(e)}), 500


@app.route('/auth/session')
def auth_session():
    user = session.get('user')
    if user:
        return jsonify({"user": user}), 200
    return jsonify({"user": None}), 200


@app.route('/static/<path:path>')
def serve_root_static(path):
    return send_from_directory('static', path)


@app.route('/<path:path>')
def serve_spa(path):
    if "." in path:
        return app.send_static_file(path)
    return render_template('index.html')


if __name__ == '__main__':
    app.run(debug=True, use_reloader=False, port=5000)
