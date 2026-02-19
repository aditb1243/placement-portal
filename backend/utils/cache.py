import json

import redis
from flask import current_app


def _get_conn():
    return redis.from_url(current_app.config["REDIS_URL"], decode_responses=True)


def pull_cache(key):
    try:
        conn = _get_conn()
        raw = conn.get(key)
        if raw:
            return json.loads(raw)
    except Exception:
        pass
    return None


def push_cache(key, payload, ttl=None):
    try:
        conn = _get_conn()
        if ttl is None:
            ttl = current_app.config.get("CACHE_TTL", 300)
        conn.setex(key, ttl, json.dumps(payload))
    except Exception:
        pass


def wipe_cache(key):
    try:
        conn = _get_conn()
        conn.delete(key)
    except Exception:
        pass


def wipe_cache_pattern(pattern):
    """remove all keys matching a glob pattern"""
    try:
        conn = _get_conn()
        matched = conn.keys(pattern)
        if matched:
            conn.delete(*matched)
    except Exception:
        pass
