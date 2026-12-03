"""Wikibase Page Cache"""

from functools import wraps
from inspect import signature
from cachetools import TTLCache

wikibase_cache = TTLCache(maxsize=500, ttl=60)


def get_cached_wikibase(wikibase_id: int):
    """Get cached Wikibase."""
    return wikibase_cache.get(wikibase_id)


def cache_wikibase(wikibase_id: int, wikibase):
    """Cache Wikibase."""
    wikibase_cache[wikibase_id] = wikibase


def clear_wikibase_cache():
    """Clear cached Wikibases."""
    wikibase_cache.clear()


def invalidate_wikibase_cache(wikibase_id: int):
    """Invalidate a single cached Wikibase."""
    wikibase_cache.pop(wikibase_id, None)


def invalidate_wikibase_cache_after_mutation(func):
    """Invalidate Wikibase cache after a successful mutation."""

    @wraps(func)
    async def wrapper(*args, **kwargs):
        result = await func(*args, **kwargs)

        bound_args = signature(func).bind(*args, **kwargs)
        wikibase_id = bound_args.arguments.get("wikibase_id")

        if wikibase_id is not None:
            invalidate_wikibase_cache(wikibase_id)

        return result

    return wrapper
