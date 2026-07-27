import hashlib
import json
import time
import os
import logging
import psycopg2
from psycopg2.extras import RealDictCursor

logger = logging.getLogger("LLMCache")

SUPABASE_URL = os.getenv("SUPABASE_URL", "postgresql://postgres:Matai_off0607@db.zftnnweyrugcreahazsl.supabase.co:5432/postgres")
TTL_SECONDS = 24 * 60 * 60

def _get_connection():
    try:
        conn = psycopg2.connect(SUPABASE_URL, cursor_factory=RealDictCursor)
        conn.autocommit = True
        return conn
    except Exception as e:
        logger.error(f"Failed to connect to Supabase for cache: {e}")
        return None

def init_cache():
    """Initializes the PostgreSQL database table for LLM caching."""
    conn = _get_connection()
    if conn:
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS llm_cache (
                        key_hash TEXT PRIMARY KEY,
                        question TEXT,
                        response_json TEXT,
                        created_at DOUBLE PRECISION
                    );
                    CREATE INDEX IF NOT EXISTS idx_llm_cache_created_at ON llm_cache(created_at);
                """)
                logger.info("Supabase LLM Cache initialized.")
        except Exception as e:
            logger.error(f"Failed to initialize cache table: {e}")
        finally:
            conn.close()

def _generate_key(question: str) -> str:
    normalized = " ".join(question.lower().split())
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()

def get_cached_response(question: str) -> dict:
    key = _generate_key(question)
    conn = _get_connection()
    if conn:
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT response_json, created_at FROM llm_cache WHERE key_hash = %s", (key,))
                row = cur.fetchone()
                if row:
                    if time.time() - row["created_at"] <= TTL_SECONDS:
                        logger.info("Cache hit for question.")
                        return json.loads(row["response_json"])
                    else:
                        logger.info("Cache expired for question. Deleting.")
                        cur.execute("DELETE FROM llm_cache WHERE key_hash = %s", (key,))
        except Exception as e:
            logger.error(f"Error reading from Supabase cache: {e}")
        finally:
            conn.close()
    return None

def set_cached_response(question: str, response: dict):
    key = _generate_key(question)
    conn = _get_connection()
    if conn:
        try:
            with conn.cursor() as cur:
                cur.execute("""
                    INSERT INTO llm_cache (key_hash, question, response_json, created_at)
                    VALUES (%s, %s, %s, %s)
                    ON CONFLICT (key_hash) DO UPDATE SET
                        response_json = EXCLUDED.response_json,
                        created_at = EXCLUDED.created_at;
                """, (key, question, json.dumps(response), time.time()))
                logger.info("Response cached successfully in Supabase.")
        except Exception as e:
            logger.error(f"Error writing to Supabase cache: {e}")
        finally:
            conn.close()

def clear_expired():
    conn = _get_connection()
    if conn:
        try:
            cutoff = time.time() - TTL_SECONDS
            with conn.cursor() as cur:
                cur.execute("DELETE FROM llm_cache WHERE created_at < %s", (cutoff,))
        except Exception as e:
            logger.error(f"Error clearing expired cache: {e}")
        finally:
            conn.close()

# Initialize the cache table
init_cache()
