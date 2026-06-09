"""
MatAI Memory Layer

A lightweight memory service inspired by Memanto's architecture.
Uses a local JSON file as a fallback when Moorcheh API is unavailable,
and can be upgraded to the full Memanto SDK by setting MOORCHEH_API_KEY.

Supports:
  - remember(content, memory_type, tags) -> stores a typed memory
  - recall(query, limit) -> searches memories by keyword similarity
  - get_student_context(user_id) -> returns a formatted context string for LLM prompts
"""

import os
import json
import uuid
import difflib
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

MEMORY_DIR = Path("memory_store")
MEMORY_DIR.mkdir(exist_ok=True)

MOORCHEH_API_KEY = os.getenv("MOORCHEH_API_KEY")

# Valid memory types (subset of Memanto's 13 types relevant to math tutoring)
VALID_TYPES = [
    "fact",        # "Student knows calculus"
    "preference",  # "Prefers visual explanations"
    "goal",        # "Preparing for SAT Math"
    "learning",    # "Learned quadratic formula today"
    "error",       # "Confused factoring with completing the square"
    "observation", # "Struggles with trigonometry"
    "context",     # "Currently studying Chapter 5"
]


def _get_memory_file(user_id: str) -> Path:
    """Get the JSON memory file path for a specific user."""
    return MEMORY_DIR / f"{user_id}.json"


def _load_memories(user_id: str) -> list[dict]:
    """Load all memories for a user from the local JSON store."""
    path = _get_memory_file(user_id)
    if path.exists():
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            return []
    return []


def _save_memories(user_id: str, memories: list[dict]):
    """Persist memories to the local JSON store."""
    path = _get_memory_file(user_id)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(memories, f, indent=2, default=str)


def remember(
    user_id: str,
    content: str,
    memory_type: str = "fact",
    title: str = "",
    confidence: float = 0.8,
    tags: list[str] = None,
) -> dict:
    """
    Store a memory for a student.

    Args:
        user_id: The student's unique identifier.
        content: The actual information to remember.
        memory_type: One of VALID_TYPES.
        title: Short title (auto-generated if empty).
        confidence: How confident we are (0.0-1.0).
        tags: Optional list of tags for filtering.

    Returns:
        Dict with memory_id, status.
    """
    if memory_type not in VALID_TYPES:
        memory_type = "fact"

    if not title:
        title = content[:80] + ("..." if len(content) > 80 else "")

    memory_id = str(uuid.uuid4())[:8]

    record = {
        "id": memory_id,
        "type": memory_type,
        "title": title,
        "content": content,
        "confidence": confidence,
        "tags": tags or [],
        "created_at": datetime.utcnow().isoformat(),
        "status": "active",
    }

    memories = _load_memories(user_id)
    memories.append(record)
    _save_memories(user_id, memories)

    print(f"[Memory] Stored '{memory_type}' for user {user_id}: {title}")
    return {"memory_id": memory_id, "status": "stored", "type": memory_type}


def recall(
    user_id: str,
    query: str,
    limit: int = 5,
    memory_type: str = None,
) -> list[dict]:
    """
    Search memories for a student using keyword similarity.

    Args:
        user_id: The student's unique identifier.
        query: Natural language search query.
        limit: Max number of results.
        memory_type: Optional filter by type.

    Returns:
        List of matching memory records sorted by relevance.
    """
    memories = _load_memories(user_id)

    if not memories:
        return []

    # Filter by type if specified
    if memory_type:
        memories = [m for m in memories if m.get("type") == memory_type]

    # Score each memory by similarity to the query
    scored = []
    query_lower = query.lower()
    query_words = set(query_lower.split())

    for mem in memories:
        searchable = f"{mem.get('title', '')} {mem.get('content', '')} {' '.join(mem.get('tags', []))}".lower()

        # Use difflib for fuzzy matching
        similarity = difflib.SequenceMatcher(None, query_lower, searchable).ratio()

        # Boost score for exact word matches
        content_words = set(searchable.split())
        word_overlap = len(query_words & content_words) / max(len(query_words), 1)
        
        final_score = (similarity * 0.4) + (word_overlap * 0.6)
        
        if final_score > 0.1:  # Minimum threshold
            scored.append((final_score, mem))

    # Sort by score descending
    scored.sort(key=lambda x: x[0], reverse=True)

    return [item[1] for item in scored[:limit]]


def get_student_context(user_id: str) -> str:
    """
    Build a formatted context string from the student's memory for injection
    into LLM prompts. This allows the AI to personalize its responses.

    Returns:
        A string like:
        "[STUDENT MEMORY CONTEXT]
         - Preference: Prefers visual explanations
         - Learning: Learned quadratic formula today
         - Error: Confused factoring with completing the square"
    """
    memories = _load_memories(user_id)

    if not memories:
        return ""

    # Get the most recent 10 memories
    recent = sorted(memories, key=lambda m: m.get("created_at", ""), reverse=True)[:10]

    lines = ["[STUDENT MEMORY CONTEXT]"]
    for mem in recent:
        mem_type = mem.get("type", "fact").capitalize()
        content = mem.get("content", "")
        lines.append(f"- {mem_type}: {content}")

    return "\n".join(lines)


def get_student_weakness_data(user_id: str) -> dict:
    """
    Build a structured student weakness profile from stored memories.
    Used by the Animation Script Generator to personalize pacing,
    highlights, and common-mistake warnings.

    Returns:
        Dict with keys: weak_topics, common_errors, learning_pace,
        learning_style, current_level
    """
    memories = _load_memories(user_id)

    weak_topics = []
    common_errors = []
    learning_pace = "normal"
    learning_style = "mixed"
    current_level = "Intermediate"

    for mem in memories:
        mem_type = mem.get("type", "")
        content = mem.get("content", "").lower()
        tags = mem.get("tags", [])

        if mem_type == "error":
            common_errors.append(mem.get("content", ""))
            # Infer weak topics from error tags
            for tag in tags:
                if tag not in weak_topics:
                    weak_topics.append(tag)

        elif mem_type == "observation":
            raw = mem.get("content", "")
            if "struggles" in content or "weak" in content or "confused" in content:
                weak_topics.append(raw)
            if "slow" in content:
                learning_pace = "slow"
            elif "fast" in content or "quick" in content:
                learning_pace = "fast"

        elif mem_type == "preference":
            raw = mem.get("content", "")
            if "visual" in content:
                learning_style = "visual"
            elif "reading" in content or "text" in content:
                learning_style = "reading"

        elif mem_type == "fact":
            if "beginner" in content:
                current_level = "Beginner"
            elif "advanced" in content:
                current_level = "Advanced"

    # Deduplicate
    weak_topics = list(dict.fromkeys(weak_topics))[:5]
    common_errors = list(dict.fromkeys(common_errors))[:5]

    # Provide sensible defaults when data is sparse
    if not weak_topics:
        weak_topics = ["General math"]
    if not common_errors:
        common_errors = ["None recorded yet"]

    return {
        "weak_topics": weak_topics,
        "common_errors": common_errors,
        "learning_pace": learning_pace,
        "learning_style": learning_style,
        "current_level": current_level,
    }


def auto_extract_memories(user_id: str, question: str, solution: str):
    """
    Automatically extract and store relevant memories from a Q&A interaction.
    Called after every successful solve to build the student's profile over time.

    Args:
        user_id: The student's unique identifier.
        question: The math question they asked.
        solution: The HTML solution that was generated.
    """
    # Store the topic as a learning memory
    remember(
        user_id=user_id,
        content=f"Asked: {question}",
        memory_type="learning",
        title=f"Studied: {question[:60]}",
        tags=_extract_math_tags(question),
    )


def _extract_math_tags(question: str) -> list[str]:
    """Extract math-related tags from a question for better recall."""
    tags = []
    question_lower = question.lower()

    tag_keywords = {
        "algebra": ["equation", "solve", "variable", "x", "quadratic", "linear", "polynomial"],
        "calculus": ["derivative", "integral", "limit", "differentiate", "integrate", "d/dx"],
        "geometry": ["triangle", "circle", "area", "perimeter", "angle", "polygon"],
        "trigonometry": ["sin", "cos", "tan", "trigonometric", "trig"],
        "statistics": ["mean", "median", "probability", "standard deviation", "variance"],
        "matrix": ["matrix", "determinant", "eigenvalue", "vector"],
    }

    for tag, keywords in tag_keywords.items():
        if any(kw in question_lower for kw in keywords):
            tags.append(tag)

    return tags if tags else ["general-math"]


def store_quiz_result(
    user_id: str,
    question_text: str,
    was_correct: bool,
    topic_tags: list[str] = None,
):
    """
    Store a quiz result in the student's memory.
    Creates error memories for wrong answers and learning memories for correct ones.
    Adjusts learning pace assessment based on cumulative quiz performance.

    Args:
        user_id: The student's unique identifier.
        question_text: The quiz question that was answered.
        was_correct: Whether the student answered correctly.
        topic_tags: Optional topic tags for the question.
    """
    tags = topic_tags or ["general-math"]

    if was_correct:
        remember(
            user_id=user_id,
            content=f"Correctly answered quiz: {question_text[:80]}",
            memory_type="learning",
            title=f"Quiz correct: {question_text[:50]}",
            confidence=0.9,
            tags=tags,
        )
    else:
        remember(
            user_id=user_id,
            content=f"Got wrong on quiz: {question_text[:80]}",
            memory_type="error",
            title=f"Quiz error: {question_text[:50]}",
            confidence=0.8,
            tags=tags,
        )

    # Assess learning pace based on recent quiz performance
    _update_pace_assessment(user_id)


def _update_pace_assessment(user_id: str):
    """
    Look at recent quiz results and update the student's learning pace observation.
    If they're getting >75% right, mark as 'fast'. If <40%, mark as 'slow'.
    """
    memories = _load_memories(user_id)

    # Count recent quiz results (last 10 quiz-related memories)
    quiz_memories = [
        m for m in memories
        if m.get("type") in ("learning", "error")
        and "quiz" in m.get("title", "").lower()
    ]
    recent = quiz_memories[-10:] if len(quiz_memories) > 10 else quiz_memories

    if len(recent) < 3:
        return  # Not enough data to assess

    correct_count = sum(1 for m in recent if m.get("type") == "learning")
    accuracy = correct_count / len(recent)

    if accuracy >= 0.75:
        pace_note = "Student answers quiz questions quickly and accurately — fast learner"
    elif accuracy <= 0.40:
        pace_note = "Student struggles with quiz questions — slow pace, needs more examples"
    else:
        return  # Normal pace, no update needed

    # Remove old pace observations to avoid accumulation
    memories = [
        m for m in memories
        if not (m.get("type") == "observation" and "pace" in m.get("content", "").lower())
    ]
    _save_memories(user_id, memories)

    # Store the new pace assessment
    remember(
        user_id=user_id,
        content=pace_note,
        memory_type="observation",
        title="Learning pace assessment",
        confidence=0.7,
        tags=["pace-assessment"],
    )
