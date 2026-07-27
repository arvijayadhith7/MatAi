import os
import sys
import datetime
import uuid
import asyncio
from dotenv import load_dotenv

# Force UTF-8 encoding for standard output/error to prevent crash on Windows console
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
if sys.stderr.encoding != 'utf-8':
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

load_dotenv()

# Add local ffmpeg bin to PATH for Manim
ffmpeg_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ffmpeg-bin", "bin")
if ffmpeg_path not in os.environ["PATH"]:
    os.environ["PATH"] = ffmpeg_path + os.pathsep + os.environ["PATH"]

from fastapi import FastAPI, Request, BackgroundTasks, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from authlib.integrations.starlette_client import OAuth
from starlette.middleware.sessions import SessionMiddleware
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from pydantic import BaseModel
from typing import Optional, List

# Import the new architecture orchestrator
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "mat-ai"))
from pipeline import solve_question

# Database setup
from database import init_db, async_session, User, QueryRecord

VIDEO_JOBS = {}

from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        await init_db()
        print("[SUCCESS] Connected to Supabase PostgreSQL and synced models.")
    except Exception as e:
        print(f"[ERROR] Database connection failed: {e}")
    yield

app = FastAPI(lifespan=lifespan)

from services.security.middleware import SecurityHeadersMiddleware, RateLimitingMiddleware, PayloadSizeLimitMiddleware
from services.security.crash_guard import register_crash_guards
from services.security.sanitizer import sanitize_user_input, sanitize_html_output
from services.security.audit import get_security_audit_summary

# Register Crash Guard Exception Handlers
register_crash_guards(app)

# Security & Hardening Middleware Stack
app.add_middleware(SecurityHeadersMiddleware)
app.add_middleware(PayloadSizeLimitMiddleware, max_bytes=1024 * 1024) # 1 MB payload limit
app.add_middleware(RateLimitingMiddleware, general_limit=60, heavy_limit=15) # Rate limiting per IP

# Session Config (Required for OAuth and user state)
app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("FLASK_SECRET_KEY", "super_secret_fallback"),
    session_cookie="matai-session",
    same_site="lax"
)

# Google OAuth Setup
oauth = OAuth()
oauth.register(
    name='google',
    client_id=os.getenv("GOOGLE_CLIENT_ID", "placeholder"),
    client_secret=os.getenv("GOOGLE_CLIENT_SECRET", "placeholder"),
    server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
    client_kwargs={'scope': 'openid email profile'}
)

# Initialize Database on startup handled by lifespan

# (Legacy run_video_async_new removed, new pipeline generates video synchronously)

# ----------------- ROUTES ----------------- #

@app.get("/login")
async def login(request: Request):
    redirect_uri = request.url_for('auth_callback')
    return await oauth.google.authorize_redirect(request, redirect_uri)

@app.get("/auth/callback", name="auth_callback")
async def auth_callback(request: Request):
    token = await oauth.google.authorize_access_token(request)
    resp = await oauth.google.get('https://openidconnect.googleapis.com/v1/userinfo', token=token)
    user_info = resp.json()
    
    google_id = user_info.get("sub")
    email = user_info.get("email")
    name = user_info.get("name")
    
    # Upsert User to Postgres
    try:
        async with async_session() as session:
            stmt = insert(User).values(
                google_id=google_id,
                email=email,
                name=name
            ).on_conflict_do_update(
                index_elements=['google_id'],
                set_=dict(email=email, name=name)
            )
            await session.execute(stmt)
            await session.commit()
    except Exception as e:
        print(f"Skipping DB insert due to error: {e}")
        
    request.session['user'] = {
        "google_id": google_id,
        "email": email,
        "name": name
    }
    return RedirectResponse(url="/solve")

@app.get("/logout")
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/")

class SolutionRequest(BaseModel):
    question: Optional[str] = None
    name: Optional[str] = None
    aspect_ratio: str = "landscape"

@app.post("/solution")
async def solution(request: Request, data: SolutionRequest, background_tasks: BackgroundTasks):
    question = sanitize_user_input(data.question or data.name or "")
    if not question:
        raise HTTPException(status_code=400, detail="No valid question provided")
        
    try:
        user_id = request.session.get('user', {}).get('google_id', 'anonymous')
        job_id = uuid.uuid4().hex[:10]
        
        import asyncio
        loop = asyncio.get_running_loop()
        
        # New pipeline
        result = await loop.run_in_executor(None, lambda: solve_question(question, user_id=user_id, skip_video=False))
        
        if not result.get("success"):
            return JSONResponse(status_code=400, content={"error": result.get("error", "Validation or solving failed.")})
            
        # The new pipeline handles video locally synchronously, mark it ready
        video_url = result.get("video_path")
        if video_url:
            # Convert absolute path → web-relative URL
            # render_infographic() returns absolute paths like D:\...\static\renders\x.html
            # We need /static/renders/x.html
            app_base = os.path.dirname(os.path.abspath(__file__))
            try:
                rel = os.path.relpath(video_url, app_base)
                video_url = "/" + rel.replace("\\", "/")
            except ValueError:
                # On Windows, relpath fails across drives — fallback to basename
                video_url = "/static/renders/" + os.path.basename(video_url)
            VIDEO_JOBS[job_id] = {"status": "ready", "video_url": video_url, "error": None}
        else:
            VIDEO_JOBS[job_id] = {"status": "failed", "video_url": None, "error": "Video not generated"}
            
        structured = {
            "given": result.get("given", ""),
            "unknown": result.get("unknown", ""),
            "formula": result.get("formula", ""),
            "summary": result.get("summary", ""),
            "steps": result.get("steps", []),
            "final_answer": result.get("final_answer", ""),
            "quick_tip": result.get("quick_tip", ""),
            "common_mistake": result.get("common_mistake", ""),
        }
            
        # Generate HTML locally without an LLM call
        html_parts = []
        if structured.get("summary"):
            html_parts.append(f"<p><strong>Overview:</strong> {structured['summary']}</p>")
        for i, step in enumerate(structured.get("steps", [])):
            label = step.get("label", f"Step {i+1}")
            html_parts.append(f"<h3>{label}</h3>")
            if step.get("math"):
                math_str = step['math'].strip()
                if math_str.startswith("\\[") and math_str.endswith("\\]"):
                    math_str = math_str[2:-2].strip()
                elif math_str.startswith("$") and math_str.endswith("$"):
                    math_str = math_str.strip("$").strip()
                html_parts.append(f"<p>\\[{math_str}\\]</p>")
            if step.get("explanation"):
                html_parts.append(f"<p>{step['explanation']}</p>")
        if structured.get("final_answer"):
            ans_str = structured['final_answer'].strip()
            if ans_str.startswith("\\[") and ans_str.endswith("\\]"):
                ans_str = ans_str[2:-2].strip()
            elif ans_str.startswith("$") and ans_str.endswith("$"):
                ans_str = ans_str.strip("$").strip()
            html_parts.append(f"<div><strong>Final Answer:</strong> \\[ {ans_str} \\]</div>")
            
        generated_html = sanitize_html_output("".join(html_parts))

        frontend_response = {
            "job_id": job_id,
            "structured": structured,
            "html_solution": generated_html,
            "video_status": "ready" if video_url else "failed",
            "video_url": video_url,
            "renderer": "html",
            "visualization_code": "",
            "topic": result.get("intent", {}).get("topic", "")
        }
        
        # Save to PostgreSQL
        try:
            async with async_session() as session:
                new_query = QueryRecord(
                    user_id=user_id,
                    question=question,
                    html_solution=generated_html,
                    video_path=video_url or ""
                )
                session.add(new_query)
                await session.commit()
        except Exception as e:
            print(f"Skipping DB insert due to error: {e}")
        
        return frontend_response
        
    except Exception as e:
        print(f"Error in /solution: {e}")
        import traceback
        traceback.print_exc()
        return JSONResponse(status_code=500, content={"error": str(e)})

@app.get("/solve/job/{job_id}")
async def job_status(job_id: str):
    status = VIDEO_JOBS.get(job_id, {"status": "not_found", "video_url": None, "error": "Job not found"})
    return status

@app.get("/history")
async def get_history(request: Request):
    user_id = request.session.get('user', {}).get('google_id', 'anonymous')
    queries = []
    try:
        async with async_session() as session:
            stmt = select(QueryRecord).filter_by(user_id=user_id).order_by(QueryRecord.created_at.desc()).limit(10)
            result = await session.execute(stmt)
            records = result.scalars().all()
            for r in records:
                queries.append({
                    "_id": str(r.id),
                    "question": r.question,
                    "html_solution": r.html_solution,
                    "video_path": r.video_path,
                    "created_at": r.created_at.isoformat()
                })
    except Exception as e:
        print(f"Skipping DB fetch due to error: {e}")
        
    return {"queries": queries}

class QuizResultRequest(BaseModel):
    question: Optional[str] = ""
    correct: bool = False
    tags: List[str] = ["general-math"]

@app.post("/quiz-result")
async def quiz_result(request: Request, data: QuizResultRequest):
    """Store quiz results in student memory for personalization loop."""
    from memory import store_quiz_result
    user_id = request.session.get('user', {}).get('google_id', 'anonymous')
    sanitized_q = sanitize_user_input(data.question or "")
    
    try:
        store_quiz_result(
            user_id=user_id,
            question_text=sanitized_q,
            was_correct=data.correct,
            topic_tags=[sanitize_user_input(t) for t in data.tags],
        )
        return {"status": "stored"}
    except Exception as e:
        print(f"Error storing quiz result: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/security/status")
async def security_status():
    """Exposes real-time security metrics and audit summary."""
    return get_security_audit_summary()

@app.get("/auth/session")
async def auth_session(request: Request):
    user = request.session.get('user')
    return {"user": user}

# Serve Explicit Static Routes
app.mount("/static/renders", StaticFiles(directory=os.path.join("static", "renders")), name="renders")
app.mount("/static", StaticFiles(directory="static"), name="static")

# Catch-all Route for React SPA
@app.exception_handler(404)
async def custom_404_handler(request: Request, exc: HTTPException):
    path = request.url.path
    if "." in path:
        # It's a static file that wasn't found
        return JSONResponse(status_code=404, content={"detail": "Not Found"})
    # Serve React's index.html
    return FileResponse(os.path.join("frontend", "dist", "index.html"))

# Serve frontend static assets (CSS/JS from Vite build)
app.mount("/assets", StaticFiles(directory=os.path.join("frontend", "dist", "assets")), name="frontend_assets")

# Serve root paths natively to bypass exception handler for the root
@app.get("/")
@app.get("/solve")
async def serve_spa_roots():
    return FileResponse(os.path.join("frontend", "dist", "index.html"))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app:app", host="127.0.0.1", port=8000, reload=True)
