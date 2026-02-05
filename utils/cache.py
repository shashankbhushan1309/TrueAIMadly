import time
import functools
import json
import os

_MEMORY_CACHE = {}

def cached(ttl_seconds=1800):
    def decorator(func):
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            # Create a key based on function name and arguments
            # We convert args/kwargs to string for simple hashing
            key = f"{func.__name__}:{str(args)}:{str(kwargs)}"
            now = time.time()
            
            # Check cache
            if key in _MEMORY_CACHE:
                data, timestamp = _MEMORY_CACHE[key]
                if now - timestamp < ttl_seconds:
                    print(f"[CACHE] Hit for {key}")
                    return data
                else:
                    print(f"[CACHE] Stale entry for {key}")
            
            try:
                # Attempt to fetch fresh data
                result = func(*args, **kwargs)
                _MEMORY_CACHE[key] = (result, now)
                return result
            except Exception as e:
                print(f"[CACHE] Error fetching fresh data for {key}: {e}")
                # Fallback: return stale data if available
                if key in _MEMORY_CACHE:
                    print(f"[CACHE] Returning stale data for {key}")
                    return _MEMORY_CACHE[key][0]
                # If no cache, re-raise
                raise e
        return wrapper
    return decorator
