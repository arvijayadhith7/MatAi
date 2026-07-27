"""
MAT AI Pipeline Test
Tests the full orchestrator with a real math question hitting live LLM APIs.
"""
import asyncio
import json
import sys
import os

# Fix Windows console encoding
if sys.platform == "win32":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

# Ensure we can import from the mat-ai directory
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from orchestrator import run_pipeline


async def test_full_pipeline():
    print("\n" + "=" * 60)
    print("  MAT AI -- LIVE PIPELINE TEST")
    print("=" * 60)

    question = "A can finish a work in 12 days and B can finish the same work in 18 days. If A and B work together for 4 days, what fraction of the work is left? Please generate a video visualization for this."

    print(f"\n  Question: {question}\n")

    result = await run_pipeline(
        question=question,
        user_id="test_user",
        job_id="TEST001"
    )

    # Pretty-print the result
    print("\n" + "=" * 60)
    print("  FULL RESULT:")
    print("=" * 60)

    # Print key sections
    if result.get("intent"):
        print(f"\n[INTENT]: {json.dumps(result['intent'], indent=2)}")

    if result.get("solution"):
        print(f"\n[SOLUTION]: {json.dumps(result['solution'], indent=2)}")

    if result.get("teaching"):
        print(f"\n[TEACHING]: {json.dumps(result['teaching'], indent=2)}")

    if result.get("stages"):
        print(f"\n[STAGE LOG]:")
        for s in result["stages"]:
            print(f"    {s['status']} {s['stage']} -- {s['duration_ms']}ms")

    print(f"\n  Total Pipeline Duration: {result.get('duration_ms', 0)}ms")
    print(f"  Status: {result.get('status', 'unknown')}")
    print(f"  Video: {result.get('video_status', 'none')}")


if __name__ == "__main__":
    asyncio.run(test_full_pipeline())
