# -*- coding: utf-8 -*-
"""
routes/solve.py v2 — Optimized route using pipeline.py
Handles: cache-first lookup, queue-based throttled calls, fallback to
cached lesson when all providers fail, local-only video regeneration.
"""
from flask import Blueprint, request, jsonify, send_file
import logging

logger = logging.getLogger("SolveRoute")
solve_bp = Blueprint("solve", __name__)


@solve_bp.route("/solve", methods=["POST"])
def solve():
    data    = request.get_json(silent=True) or {}
    query   = (data.get("query") or "").strip()
    user_id = data.get("user_id", "anonymous")

    if not query:
        return jsonify({"success": False, "error": "Enter a math problem."}), 400
    if len(query) > 1000:
        return jsonify({"success": False, "error": "Question too long."}), 400

    from pipeline import solve_question
    from cache import get_cached_lesson

    try:
        result = solve_question(query, user_id=user_id)
        return jsonify(result)

    except Exception as e:
        logger.error(f"[Solve] Pipeline failed: {e}")

        # Last resort: if we have a cached lesson (even without full result),
        # return that so the user isn't left with nothing
        cached_lesson = get_cached_lesson(query)
        if cached_lesson:
            return jsonify({
                "success": True,
                "from_cache": True,
                "degraded": True,
                "message": "Live solving is temporarily unavailable. Showing cached lesson.",
                "final_answer": cached_lesson.get("final_answer", ""),
                "storyboard": cached_lesson.get("storyboard", []),
                "animation_plan": cached_lesson.get("animation_plan", []),
            })

        return jsonify({
            "success": False,
            "error": "All providers are temporarily unavailable. Please try again in a moment.",
            "detail": str(e),
        }), 503


@solve_bp.route("/solve/regenerate-video", methods=["POST"])
def regenerate_video():
    """
    Regenerate video from cached lesson WITHOUT any API call.
    Use when providers are down but lesson was previously generated.
    """
    data  = request.get_json(silent=True) or {}
    query = (data.get("query") or "").strip()

    if not query:
        return jsonify({"success": False, "error": "Question required."}), 400

    from pipeline import regenerate_video_only
    result = regenerate_video_only(query)

    if not result["success"]:
        return jsonify(result), 404

    return jsonify(result)


@solve_bp.route("/video/<path:filename>", methods=["GET"])
def serve_video(filename):
    """Serve generated HTML/MP4 video files."""
    import os
    path = os.path.join("static", "renders", filename)
    if not os.path.exists(path):
        return jsonify({"error": "Video not found"}), 404
    return send_file(path)


@solve_bp.route("/health/providers", methods=["GET"])
def provider_health():
    """Monitoring endpoint — check provider status."""
    from provider_health import get_health_report
    return jsonify(get_health_report())


@solve_bp.route("/health/cache", methods=["GET"])
def cache_health():
    """Monitoring endpoint — check cache stats."""
    from cache import cache_stats
    return jsonify(cache_stats())


@solve_bp.route("/health/queue", methods=["GET"])
def queue_health():
    """Monitoring endpoint — check queue depth."""
    from queue_worker import queue_depth
    return jsonify({"queue_depth": queue_depth()})
