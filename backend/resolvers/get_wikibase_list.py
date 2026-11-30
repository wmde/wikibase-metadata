"""Get Wikibase List"""

from typing import Optional
from collections import OrderedDict
import json
from time import monotonic

from sqlalchemy import func, select
from strawberry import Info
from strawberry.types.nodes import FragmentSpread, SelectedField

from data import get_async_session
from model.strawberry.input import WikibaseFilterInput, WikibaseSortInput
from model.strawberry.output import (
    Page,
    PageNumberType,
    PageSizeType,
    WikibaseStrawberryModel,
)
from resolvers.util import get_filtered_wikibase_query, get_sorted_wikibase_query


WIKIBASE_PAGE_CACHE_TTL = 60
WIKIBASE_PAGE_CACHE_MAXSIZE = 500

# Cache entries contain (expiry_time, Page).
_wikibase_page_cache = OrderedDict()

async def get_wikibase_page(
    page_number: PageNumberType,
    page_size: PageSizeType,
    wikibase_filter: Optional[WikibaseFilterInput],
    sort_by: Optional[WikibaseSortInput],
    info: Info,
) -> Page[WikibaseStrawberryModel]:
    """Get Wikibase Page"""

    query = get_filtered_wikibase_query(
        wikibase_filter, fields=compile_selected_fields(info)
    )
    query = get_sorted_wikibase_query(query, sort_by)

    cache_key = get_wikibase_page_cache_key(
        query, page_number, page_size
    )

    cached_page = get_cached_wikibase_page(cache_key)

    if cached_page is not None:
        return cached_page

    async with get_async_session() as async_session:
        total_count = await async_session.scalar(
            # pylint: disable-next=not-callable
            select(func.count()).select_from(query.subquery())
        )

        if page_size == -1:
            paginated_query = query
        else:
            paginated_query = query.offset(
                (page_number - 1) * page_size
            ).limit(page_size)

        results = (
            await async_session.scalars(paginated_query)
        ).all()

        page = Page.marshal(
            page_number,
            page_size,
            total_count,
            [
                WikibaseStrawberryModel.marshal(c)
                for c in results
            ],
        )

    cache_wikibase_page(cache_key, page)

    return page


def compile_selected_fields(info: Info) -> list[str]:
    """Get Selected Subfields Within Wikibase"""

    data_field_selections = [
        data_field_selection
        for query_selection in info.selected_fields
        if query_selection.name == "wikibaseList"
        for data_selection in query_selection.selections
        if data_selection.name == "data"
        for data_field_selection in data_selection.selections
    ]

    results = []
    for selection in data_field_selections:
        if isinstance(selection, SelectedField):
            results.append(selection.name)
        elif isinstance(selection, FragmentSpread):
            results.extend(s.name for s in selection.selections)
        else:
            raise NotImplementedError(selection)

    return results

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
