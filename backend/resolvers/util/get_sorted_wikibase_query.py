"""Get Filtered Wikibase Query"""

from typing import Optional

from sqlalchemy import Select, and_, asc, desc, func, select, cast, String

from model.database import (
    WikibaseModel,
    WikibaseRecentChangesObservationModel,
    WikibaseSPARQLQuantityObservationModel,
)
from model.strawberry.input import SortColumn, SortDirection, WikibaseSortInput

Q_RANK = (
    select(
        WikibaseSPARQLQuantityObservationModel.id,
        WikibaseSPARQLQuantityObservationModel.wikibase_id,
        # pylint: disable-next=not-callable
        func.rank()
        .over(
            partition_by=WikibaseSPARQLQuantityObservationModel.wikibase_id,
            order_by=[
                WikibaseSPARQLQuantityObservationModel.observation_date.desc(),
                WikibaseSPARQLQuantityObservationModel.id,
            ],
        )
        .label("rank"),
    )
    .where((WikibaseSPARQLQuantityObservationModel.returned_data))
    .cte("quantity_rank_subquery")
)
RC_RANK = (
    select(
        WikibaseRecentChangesObservationModel.id,
        WikibaseRecentChangesObservationModel.wikibase_id,
        # pylint: disable-next=not-callable
        func.rank()
        .over(
            partition_by=WikibaseRecentChangesObservationModel.wikibase_id,
            order_by=[
                WikibaseRecentChangesObservationModel.observation_date.desc(),
                WikibaseRecentChangesObservationModel.id,
            ],
        )
        .label("rank"),
    )
    .where((WikibaseRecentChangesObservationModel.returned_data))
    .cte("recent_changes_rank_subquery")
)


def get_sorted_wikibase_query(
    query: Select[tuple[WikibaseModel]], sort_by: Optional[WikibaseSortInput] = None
) -> Select[tuple[WikibaseModel]]:
    """Sorted list of Wikibases"""

    if sort_by is None:
        return query.order_by(WikibaseModel.id)

    match sort_by.column:
        case SortColumn.CATEGORY:
            query = query.order_by(
                WikibaseModel.category_id.asc().nulls_first()
                if sort_by.dir == SortDirection.ASC
                else WikibaseModel.category_id.desc().nulls_last()
            )

        case SortColumn.EDITS:
            query = (
                query.join(
                    RC_RANK,
                    isouter=True,
                    onclause=and_(
                        WikibaseModel.id == RC_RANK.c.wikibase_id,
                        RC_RANK.c.rank == 1,
                    ),
                )
                .join(
                    WikibaseRecentChangesObservationModel,
                    isouter=True,
                    onclause=RC_RANK.c.id == WikibaseRecentChangesObservationModel.id,
                )
                .order_by(
                    (
                        WikibaseRecentChangesObservationModel.bot_change_count
                        + WikibaseRecentChangesObservationModel.human_change_count
                    )
                    .asc()
                    .nulls_first()
                    if sort_by.dir == SortDirection.ASC
                    else (
                        WikibaseRecentChangesObservationModel.bot_change_count
                        + WikibaseRecentChangesObservationModel.human_change_count
                    )
                    .desc()
                    .nulls_last()
                )
            )

        case SortColumn.TITLE:
            query = query.order_by(
                func.lower(WikibaseModel.wikibase_name).asc()
                if sort_by.dir == SortDirection.ASC
                else func.lower(WikibaseModel.wikibase_name).desc()
            )

        case SortColumn.TRIPLES:
            query = (
                query.join(
                    Q_RANK,
                    isouter=True,
                    onclause=and_(
                        WikibaseModel.id == Q_RANK.c.wikibase_id, Q_RANK.c.rank == 1
                    ),
                )
                .join(
                    WikibaseSPARQLQuantityObservationModel,
                    isouter=True,
                    onclause=Q_RANK.c.id == WikibaseSPARQLQuantityObservationModel.id,
                )
                .order_by(
                    WikibaseSPARQLQuantityObservationModel.total_triples.asc().nulls_first()
                    if sort_by.dir == SortDirection.ASC
                    else WikibaseSPARQLQuantityObservationModel.total_triples.desc().nulls_last()
                )
            )

        case SortColumn.TYPE:
            query = query.order_by(
                asc(cast(WikibaseModel.wikibase_type, String))
                if sort_by.dir == SortDirection.ASC
                else desc(cast(WikibaseModel.wikibase_type, String))
            )

    return query
