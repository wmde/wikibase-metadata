"""Get Aggregate Quantity"""

from typing import Optional
from sqlalchemy import Select, and_, select, func

from data import get_async_session
from model.database import WikibaseSPARQLQuantityObservationModel
from model.strawberry.input import WikibaseFilterInput
from model.strawberry.output import WikibaseSPARQLQuantityAggregateStrawberryModel
from resolvers.util import get_filtered_wikibase_query


async def get_aggregate_sparql_quantity(
    wikibase_filter: Optional[WikibaseFilterInput],
) -> WikibaseSPARQLQuantityAggregateStrawberryModel:
    """Get Aggregate SPARQL Quantity"""

    total_quantity_query = get_total_quantity_query(wikibase_filter)

    async with get_async_session() as async_session:
        (
            total_items,
            total_lexemes,
            total_properties,
            total_triples,
            wikibase_count,
        ) = (await async_session.execute(total_quantity_query)).one()

        return WikibaseSPARQLQuantityAggregateStrawberryModel(
            wikibase_count=wikibase_count,
            total_items=total_items or 0,
            total_lexemes=total_lexemes or 0,
            total_properties=total_properties or 0,
            total_triples=total_triples or 0,
        )


def get_total_quantity_query(
    wikibase_filter: Optional[WikibaseFilterInput],
) -> Select[tuple[int, int, int, int, int]]:
    """Get Total Quantity Query"""

    filtered_subquery = get_filtered_wikibase_query(wikibase_filter).subquery()

    rank_subquery = (
        select(
            WikibaseSPARQLQuantityObservationModel.id,
            # pylint: disable-next=not-callable
            func.rank()
            .over(
                partition_by=WikibaseSPARQLQuantityObservationModel.wikibase_id,
                order_by=WikibaseSPARQLQuantityObservationModel.observation_date.desc(),
            )
            .label("rank"),
        )
        .join(
            filtered_subquery,
            onclause=WikibaseSPARQLQuantityObservationModel.wikibase_id
            == filtered_subquery.c.id,
        )
        .where(
            WikibaseSPARQLQuantityObservationModel.returned_data,
        )
        .subquery()
    )
    query = select(
        func.sum(WikibaseSPARQLQuantityObservationModel.total_items).label(
            "total_items"
        ),
        func.sum(WikibaseSPARQLQuantityObservationModel.total_lexemes).label(
            "total_lexemes"
        ),
        func.sum(WikibaseSPARQLQuantityObservationModel.total_properties).label(
            "total_properties"
        ),
        func.sum(WikibaseSPARQLQuantityObservationModel.total_triples).label(
            "total_triples"
        ),
        # pylint: disable-next=not-callable
        func.count().label("wikibase_count"),
    ).join(
        rank_subquery,
        onclause=and_(
            WikibaseSPARQLQuantityObservationModel.id == rank_subquery.c.id,
            rank_subquery.c.rank == 1,
        ),
    )
    return query
