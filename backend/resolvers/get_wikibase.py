"""Get Wikibase"""

from sqlalchemy import select

from data import get_async_session
from model.database import WikibaseModel
from model.strawberry.output import WikibaseStrawberryModel
from wikibase_cache import get_cached_wikibase, cache_wikibase


async def get_wikibase(wikibase_id: int) -> WikibaseStrawberryModel:
    """Get Wikibase"""

    cached_wikibase = get_cached_wikibase(wikibase_id)
    if cached_wikibase is not None:
        return cached_wikibase

    async with get_async_session() as async_session:
        result = (
            await async_session.scalars(
                select(WikibaseModel).where(WikibaseModel.id == wikibase_id)
            )
        ).one()

        wikibase = WikibaseStrawberryModel.marshal(result)
        cache_wikibase(wikibase_id, wikibase)

        return wikibase
