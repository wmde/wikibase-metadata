"""Wikibase Page Cache"""

from collections import OrderedDict
import json
from time import monotonic
from functools import wraps

WIKIBASE_PAGE_CACHE_TTL = 600  # 10 minutes
WIKIBASE_PAGE_CACHE_MAXSIZE = 500

# Cache entries contain (expiry_time, Page).
_wikibase_page_cache = OrderedDict()


def get_wikibase_page_cache_key(query, page_number, page_size):
    """Create a cache key from the SQL query and pagination."""

    compiled_query = query.compile()

    return json.dumps(
        {
            "query": compiled_query.string,
            "params": compiled_query.params,
            "page_number": page_number,
            "page_size": page_size,
        },
        sort_keys=True,
        default=str,
    )


def get_cached_wikibase_page(cache_key):
    """Get a cached page if it exists and has not expired."""

    cached_entry = _wikibase_page_cache.get(cache_key)

    if cached_entry is None:
        return None

    expiry_time, page = cached_entry

    if monotonic() >= expiry_time:
        del _wikibase_page_cache[cache_key]
        return None

    # Mark the entry as recently used.
    _wikibase_page_cache.move_to_end(cache_key)

    return page


def cache_wikibase_page(cache_key, page):
    """Store a page in the cache."""

    _wikibase_page_cache[cache_key] = (
        monotonic() + WIKIBASE_PAGE_CACHE_TTL,
        page,
    )

    _wikibase_page_cache.move_to_end(cache_key)

    while len(_wikibase_page_cache) > WIKIBASE_PAGE_CACHE_MAXSIZE:
        _wikibase_page_cache.popitem(last=False)


def clear_wikibase_page_cache():
    """Clear all cached Wikibase pages."""

    _wikibase_page_cache.clear()


def clear_wikibase_page_cache_after_mutation(func):
    """Clear Wikibase page cache after a successful mutation."""

    @wraps(func)
    async def wrapper(*args, **kwargs):
        result = await func(*args, **kwargs)

        _wikibase_page_cache.clear()

        return result

    return wrapper
