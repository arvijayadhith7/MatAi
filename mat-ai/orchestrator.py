"""
MAT AI Orchestrator -- Master Pipeline Controller
Wires all 9 stages together sequentially with error recovery.
"""
import asyncio
import json
import time
import traceback

from agents.intent_agent import run_intent_agent
from agents.parser_agent import run_parser_agent
from agents.validator_agent import run_validator_agent
from agents.solver_agent import run_solver_agent
from agents.verification_agent import run_verification_agent
from agents.teaching_agent import run_teaching_agent
from agents.storyboard_agent import run_storyboard_agent
from agents.animation_agent import run_visual_planner_agent
from agents.asset_agent import run_asset_agent
from renderer.manim.renderer import render_manim_scene
from renderer.motion_canvas.renderer import render_motion_canvas_scene
from renderer.ffmpeg_composer import compose_video, generate_voiceover

# Cooldown between Groq calls to avoid 429 rate limiting
GROQ_COOLDOWN = 3  # seconds - prevents Groq 429 rate limiting


async def run_pipeline(question: str, user_id: str, job_id: str) -> dict:
    """
    Full MAT AI pipeline execution.
    Returns a dict with the solution, teaching JSON, and video path.
    """
    pipeline_start = time.time()
    stages_log = []

    def log_stage(name: str, status: str, duration: float, data=None):
        entry = {"stage": name, "status": status, "duration_ms": round(duration * 1000)}
        if data and isinstance(data, str):
            entry["note"] = data[:200]
        stages_log.append(entry)
        print(f"  [{job_id}] {status} {name} ({entry['duration_ms']}ms)")

    print(f"\n{'='*60}")
    print(f"  [{job_id}] PIPELINE START: {question[:80]}...")
    print(f"{'='*60}")

    # ---- Stage 1: Intent Analysis ----------------------------------
    t = time.time()
    try:
        intent = await run_intent_agent(question)
        log_stage("1_Intent", "OK", time.time() - t)
    except Exception as e:
        log_stage("1_Intent", "FAIL", time.time() - t, str(e))
        intent = {
            "intent": "solve_math",
            "subject": "Mathematics",
            "topic": "General",
            "difficulty": "Medium",
            "language": "English",
            "needs_solution": True,
            "needs_visualization": False
        }

    await asyncio.sleep(GROQ_COOLDOWN)

    # ---- Stage 2a: Question Parsing --------------------------------
    t = time.time()
    try:
        parsed_data = await run_parser_agent(question, intent)
        log_stage("2a_Parser", "OK", time.time() - t)
    except Exception as e:
        log_stage("2a_Parser", "FAIL", time.time() - t, str(e))
        parsed_data = {"original_question": question, "find": "solution", "variables": []}

    await asyncio.sleep(GROQ_COOLDOWN)

    # ---- Stage 2b: Validation --------------------------------------
    t = time.time()
    is_valid, validation_msg = await run_validator_agent(parsed_data)
    log_stage("2b_Validator", "OK" if is_valid else "FAIL", time.time() - t, validation_msg)

    if not is_valid:
        return {
            "job_id": job_id,
            "status": "validation_failed",
            "error": validation_msg,
            "stages": stages_log,
            "duration_ms": round((time.time() - pipeline_start) * 1000)
        }

    # ---- Stage 3: Mathematical Reasoning (Solver) ------------------
    t = time.time()
    try:
        raw_solution = await run_solver_agent(parsed_data, intent)
        log_stage("3_Solver", "OK", time.time() - t)
    except Exception as e:
        log_stage("3_Solver", "FAIL", time.time() - t, str(e))
        return {
            "job_id": job_id,
            "status": "solver_failed",
            "error": str(e),
            "stages": stages_log,
            "duration_ms": round((time.time() - pipeline_start) * 1000)
        }

    # ---- Stage 4: Verification (with retry loop) -------------------
    t = time.time()
    try:
        is_verified, verification_msg = await run_verification_agent(raw_solution)
        log_stage("4_Verification", "OK" if is_verified else "RETRY", time.time() - t, verification_msg)

        retries = 0
        while not is_verified and retries < 2:
            print(f"  [{job_id}] Retrying solver (attempt {retries + 1})...")
            await asyncio.sleep(GROQ_COOLDOWN)
            t2 = time.time()
            raw_solution = await run_solver_agent(parsed_data, intent, feedback=verification_msg)
            is_verified, verification_msg = await run_verification_agent(raw_solution)
            log_stage(f"4_Retry_{retries+1}", "OK" if is_verified else "FAIL", time.time() - t2, verification_msg)
            retries += 1

    except Exception as e:
        log_stage("4_Verification", "SKIP", time.time() - t, str(e))

    await asyncio.sleep(GROQ_COOLDOWN)

    # ---- Stage 5: Teaching Transformation --------------------------
    t = time.time()
    try:
        teaching_json = await run_teaching_agent(raw_solution)
        log_stage("5_Teaching", "OK", time.time() - t)
    except Exception as e:
        log_stage("5_Teaching", "FAIL", time.time() - t, str(e))
        teaching_json = {"topic": intent.get("topic", "Math"), "sections": []}

    # Build the core result
    result = {
        "job_id": job_id,
        "status": "success",
        "intent": intent,
        "solution": raw_solution,
        "teaching": teaching_json,
        "video_status": "none",
        "video_path": "",
        "stages": stages_log,
        "duration_ms": 0
    }

    # ---- Stages 6-9: Video Pipeline (only if visualization needed) -
    needs_video = intent.get("needs_visualization", False)

    result["duration_ms"] = round((time.time() - pipeline_start) * 1000)
    result["needs_video"] = needs_video

    print(f"\n{'='*60}")
    print(f"  [{job_id}] MATH PIPELINE COMPLETE in {result['duration_ms']}ms")
    print(f"{'='*60}\n")

    return result

async def run_video_pipeline(job_id: str, raw_solution: dict, intent: dict) -> dict:
    """
    Runs stages 6-9 of the pipeline (Storyboard -> Visual Plan -> Asset Gen -> Render)
    """
    pipeline_start = time.time()
    stages_log = []

    def log_stage(name: str, status: str, duration: float, data=None):
        entry = {"stage": name, "status": status, "duration_ms": round(duration * 1000)}
        if data and isinstance(data, str):
            entry["note"] = data[:200]
        stages_log.append(entry)
        print(f"  [{job_id}] {status} {name} ({entry['duration_ms']}ms)")

    result = {
        "job_id": job_id,
        "video_status": "processing",
        "video_path": "",
        "stages": stages_log
    }

    # Stage 6: Storyboard
    t = time.time()
    try:
        storyboard = await run_storyboard_agent(raw_solution, intent)
        log_stage("6_Storyboard", "OK", time.time() - t)
    except Exception as e:
        log_stage("6_Storyboard", "FAIL", time.time() - t, str(e))
        storyboard = None

    # Stage 7: Visual Planning
    visual_plan = None
    if storyboard:
        await asyncio.sleep(GROQ_COOLDOWN)
        t = time.time()
        try:
            visual_plan = await run_visual_planner_agent(storyboard, intent)
            log_stage("7_VisualPlan", "OK", time.time() - t)
        except Exception as e:
            log_stage("7_VisualPlan", "FAIL", time.time() - t, str(e))

    # Stage 8: Asset Generation
    assets_json = None
    if visual_plan:
        await asyncio.sleep(GROQ_COOLDOWN)
        t = time.time()
        try:
            assets_json = await run_asset_agent(visual_plan, raw_solution)
            log_stage("8_AssetGen", "OK", time.time() - t)
        except Exception as e:
            log_stage("8_AssetGen", "FAIL", time.time() - t, str(e))

    # Stage 8b: Render Scenes (Manim / Motion Canvas)
    video_chunks = []
    if assets_json and isinstance(assets_json, dict) and "scenes" in assets_json:
        for idx, scene in enumerate(assets_json["scenes"]):
            engine = scene.get("engine", "manim")
            content = scene.get("content")
            
            if not content:
                continue
                
            t = time.time()
            chunk_path = ""
            try:
                if engine == "manim":
                    chunk_path = await render_manim_scene(content, job_id)
                elif engine == "motion_canvas":
                    chunk_path = await render_motion_canvas_scene(content, job_id, idx)
                
                if chunk_path:
                    video_chunks.append(chunk_path)
                    log_stage(f"8b_Render_{engine}_{idx}", "OK", time.time() - t)
                else:
                    log_stage(f"8b_Render_{engine}_{idx}", "FAIL", time.time() - t)
            except Exception as e:
                log_stage(f"8b_Render_{engine}_{idx}", "FAIL", time.time() - t, str(e))

    # Stage 9: Video Composition (FFmpeg + TTS)
    final_video_path = ""
    if video_chunks:
        t = time.time()
        try:
            # Create voiceover from storyboard
            script_text = ""
            if storyboard and "scenes" in storyboard:
                for s in storyboard["scenes"]:
                    script_text += s.get("voiceover", "") + " "
                    
            audio_path = generate_voiceover(script_text, job_id)
            final_video_path = await compose_video(video_chunks, audio_path, job_id)
            
            log_stage("9_Compose", "OK" if final_video_path else "FAIL", time.time() - t)
        except Exception as e:
            log_stage("9_Compose", "FAIL", time.time() - t, str(e))

    result["video_status"] = "completed" if final_video_path else "failed"
    result["video_path"] = final_video_path
    result["storyboard"] = storyboard
    result["visual_plan"] = visual_plan
    result["duration_ms"] = round((time.time() - pipeline_start) * 1000)

    print(f"\n{'='*60}")
    print(f"  [{job_id}] VIDEO PIPELINE COMPLETE in {result['duration_ms']}ms")
    print(f"  [{job_id}] Status: {result['video_status']}")
    print(f"{'='*60}\n")

    return result
