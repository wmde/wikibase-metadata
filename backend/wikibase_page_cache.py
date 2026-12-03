"""Wikibase Page Cache"""

import json
from functools import wraps
from cachetools import TTLCache
from sqlalchemy import Select
from model.database import WikibaseModel

WIKIBASE_PAGE_CACHE_TTL = 600  # 10 minutes
WIKIBASE_PAGE_CACHE_MAXSIZE = 500

_wikibase_page_cache = TTLCache(
    maxsize=WIKIBASE_PAGE_CACHE_MAXSIZE,
    ttl=WIKIBASE_PAGE_CACHE_TTL,
)


def get_wikibase_page_cache_key(
    query: Select[tuple[WikibaseModel]],
    page_number: int,
    page_size: int,
) -> str:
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


def get_cached_wikibase_page(cache_key: str):
    """Get a cached page if it exists and has not expired."""

    return _wikibase_page_cache.get(cache_key)


def cache_wikibase_page(cache_key: str, page):
    """Store a page in the cache."""

    _wikibase_page_cache[cache_key] = page


def clear_wikibase_page_cache():
    """Clear all cached Wikibase pages."""

    _wikibase_page_cache.clear()


def invalidate_wikibase_page_cache_after_mutation(func):
    """Clear Wikibase page cache after a successful mutation."""

    @wraps(func)
    async def wrapper(*args, **kwargs):
        result = await func(*args, **kwargs)

        clear_wikibase_page_cache()

        return result

    return wrapper
