"""Metrics CSV"""

from typing import Optional

from fastapi.responses import StreamingResponse
from sqlalchemy import Select, and_, case, func, or_, select
from sqlalchemy.ext.asyncio import AsyncConnection

from export_csv.util import export_csv
from model.database import (
    WikibaseAPIQuantityObservationModel,
    WikibaseExternalIdentifierObservationModel,
    WikibaseModel,
    WikibaseRecentChangesObservationModel,
    WikibaseSoftwareVersionModel,
    WikibaseSoftwareVersionObservationModel,
    WikibaseSoftwareModel,
    WikibaseSPARQLQuantityObservationModel,
    WikibaseURLModel,
)
from model.enum import WikibaseType, WikibaseURLType


async def export_metric_csv(
    connection: Optional[AsyncConnection] = None,
) -> StreamingResponse:
    """CSV with Requested Metrics"""

    query = get_metrics_query()

    return await export_csv(
        query=query,
        export_filename="metrics",
        index_col="wikibase_id",
        connection=connection,
    )


def get_metrics_query() -> Select:
    """
    Filter Out Offline and Test Wikis

    Pull Quantity, External Identifier, Recent Changes, and Software Version Metrics
    """

    filtered_wikibase_subquery = (
        select(WikibaseModel)
        .where(
            and_(
                WikibaseModel.checked,
                or_(
                    # pylint: disable-next=singleton-comparison
                    WikibaseModel.wikibase_type == None,
                    and_(
                        # WikibaseModel.wikibase_type != WikibaseType.CLOUD,
                        WikibaseModel.wikibase_type
                        != WikibaseType.TEST
                    ),
                ),
            )
        )
        .cte(name="filtered_wikibases")
    )

    api_quantity_rank_subquery = (
        select(
            WikibaseAPIQuantityObservationModel.id,
            # pylint: disable-next=not-callable
            func.rank()
            .over(
                partition_by=WikibaseAPIQuantityObservationModel.wikibase_id,
                order_by=[
                    WikibaseAPIQuantityObservationModel.observation_date.desc(),
                    WikibaseAPIQuantityObservationModel.id,
                ],
            )
            .label("rank"),
        )
        .where((WikibaseAPIQuantityObservationModel.returned_data))
        .subquery()
    )
    most_recent_successful_api_q_obs = (
        select(WikibaseAPIQuantityObservationModel)
        .join(
            api_quantity_rank_subquery,
            onclause=and_(
                WikibaseAPIQuantityObservationModel.id
                == api_quantity_rank_subquery.c.id,
                api_quantity_rank_subquery.c.rank == 1,
            ),
        )
        .cte(name="filtered_api_quantity_observations")
    )

    external_identifier_rank_subquery = (
        select(
            WikibaseExternalIdentifierObservationModel.id,
            # pylint: disable-next=not-callable
            func.rank()
            .over(
                partition_by=WikibaseExternalIdentifierObservationModel.wikibase_id,
                order_by=[
                    WikibaseExternalIdentifierObservationModel.observation_date.desc(),
                    WikibaseExternalIdentifierObservationModel.id,
                ],
            )
            .label("rank"),
        )
        .where((WikibaseExternalIdentifierObservationModel.returned_data))
        .subquery()
    )
    most_recent_successful_ei_obs = (
        select(WikibaseExternalIdentifierObservationModel)
        .join(
            external_identifier_rank_subquery,
            onclause=and_(
                WikibaseExternalIdentifierObservationModel.id
                == external_identifier_rank_subquery.c.id,
                external_identifier_rank_subquery.c.rank == 1,
            ),
        )
        .cte(name="filtered_external_identifier_observations")
    )

    sparql_quantity_rank_subquery = (
        select(
            WikibaseSPARQLQuantityObservationModel.id,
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
        .subquery()
    )
    most_recent_successful_sparql_q_obs = (
        select(WikibaseSPARQLQuantityObservationModel)
        .join(
            sparql_quantity_rank_subquery,
            onclause=and_(
                WikibaseSPARQLQuantityObservationModel.id
                == sparql_quantity_rank_subquery.c.id,
                sparql_quantity_rank_subquery.c.rank == 1,
            ),
        )
        .cte(name="filtered_sparql_quantity_observations")
    )

    rc_rank_subquery = (
        select(
            WikibaseRecentChangesObservationModel.id,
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
        .subquery()
    )
    most_recent_successful_rc_obs = (
        select(WikibaseRecentChangesObservationModel)
        .join(
            rc_rank_subquery,
            onclause=and_(
                WikibaseRecentChangesObservationModel.id == rc_rank_subquery.c.id,
                rc_rank_subquery.c.rank == 1,
            ),
        )
        .cte(name="filtered_recent_changes_observations")
    )

    sv_rank_subquery = (
        select(
            WikibaseSoftwareVersionObservationModel.id,
            # pylint: disable-next=not-callable
            func.rank()
            .over(
                partition_by=WikibaseSoftwareVersionObservationModel.wikibase_id,
                order_by=[
                    WikibaseSoftwareVersionObservationModel.observation_date.desc(),
                    WikibaseSoftwareVersionObservationModel.id,
                ],
            )
            .label("rank"),
        )
        .where((WikibaseSoftwareVersionObservationModel.returned_data))
        .subquery()
    )
    most_recent_successful_mediawiki_obs = (
        select(
            WikibaseSoftwareVersionObservationModel.wikibase_id,
            WikibaseSoftwareVersionObservationModel.observation_date,
            WikibaseSoftwareVersionModel.version,
            WikibaseSoftwareModel.software_name,
        )
        .select_from(WikibaseSoftwareVersionObservationModel)
        .join(WikibaseSoftwareVersionModel)
        .join(WikibaseSoftwareModel)
        .join(
            sv_rank_subquery,
            onclause=and_(
                WikibaseSoftwareVersionObservationModel.id == sv_rank_subquery.c.id,
                sv_rank_subquery.c.rank == 1,
            ),
        )
        .where(WikibaseSoftwareModel.software_name == "MediaWiki")
        .cte(name="filtered_mediawiki_version_observations")
    )
    most_recent_successful_manifest_obs = (
        select(
            WikibaseSoftwareVersionObservationModel.wikibase_id,
            WikibaseSoftwareModel.software_name,
        )
        .select_from(WikibaseSoftwareVersionObservationModel)
        .join(WikibaseSoftwareVersionModel)
        .join(WikibaseSoftwareModel)
        .join(
            sv_rank_subquery,
            onclause=and_(
                WikibaseSoftwareVersionObservationModel.id == sv_rank_subquery.c.id,
                sv_rank_subquery.c.rank == 1,
            ),
        )
        .where(WikibaseSoftwareModel.software_name.like("WikibaseManifest"))
        .cte(name="filtered_manifest_version_observations")
    )

    query = (
        select(
            filtered_wikibase_subquery.c.id.label("wikibase_id"),
            filtered_wikibase_subquery.c.wb_type.label("wikibase_type"),
            filtered_wikibase_subquery.c.reuse,
            filtered_wikibase_subquery.c.date_added.label("date_added"),
            WikibaseURLModel.url.label("base_url"),
            most_recent_successful_api_q_obs.c.date.label(
                "api_quantity_observation_date"
            ),
            most_recent_successful_api_q_obs.c.total_items.label("api_total_items"),
            most_recent_successful_api_q_obs.c.total_lexemes.label("api_total_lexemes"),
            most_recent_successful_api_q_obs.c.total_properties.label(
                "api_total_properties"
            ),
            most_recent_successful_sparql_q_obs.c.date.label(
                "sparql_quantity_observation_date"
            ),
            most_recent_successful_sparql_q_obs.c.total_items.label(
                "sparql_total_items"
            ),
            most_recent_successful_sparql_q_obs.c.total_lexemes.label(
                "sparql_total_lexemes"
            ),
            most_recent_successful_sparql_q_obs.c.total_properties.label(
                "sparql_total_properties"
            ),
            most_recent_successful_sparql_q_obs.c.total_triples.label(
                "sparql_total_triples"
            ),
            most_recent_successful_ei_obs.c.date.label("ei_observation_date"),
            most_recent_successful_ei_obs.c.total_external_identifier_properties.label(
                "total_ei_properties"
            ),
            most_recent_successful_ei_obs.c.total_external_identifier_statements.label(
                "total_ei_statements"
            ),
            most_recent_successful_ei_obs.c.total_url_properties,
            most_recent_successful_ei_obs.c.total_url_statements,
            most_recent_successful_rc_obs.c.date.label(
                "recent_changes_observation_date"
            ),
            most_recent_successful_rc_obs.c.first_change_date,
            most_recent_successful_rc_obs.c.last_change_date,
            most_recent_successful_rc_obs.c.human_change_count,
            most_recent_successful_rc_obs.c.human_change_user_count,
            most_recent_successful_rc_obs.c.human_change_user_count_five_plus.label(
                "human_change_active_user_count"
            ),
            most_recent_successful_rc_obs.c.bot_change_count,
            most_recent_successful_rc_obs.c.bot_change_user_count,
            most_recent_successful_rc_obs.c.bot_change_user_count_five_plus.label(
                "bot_change_active_user_count"
            ),
            most_recent_successful_mediawiki_obs.c.observation_date.label(
                "software_version_observation_date"
            ),
            most_recent_successful_mediawiki_obs.c.software_name,
            most_recent_successful_mediawiki_obs.c.version,
            case(
                # pylint: disable-next=singleton-comparison
                (most_recent_successful_manifest_obs.c.software_name != None, True),
                else_=False,
            ).label("manifest"),
        )
        .join(
            WikibaseURLModel,
            onclause=and_(
                filtered_wikibase_subquery.c.id == WikibaseURLModel.wikibase_id,
                WikibaseURLModel.url_type == WikibaseURLType.BASE_URL,
            ),
        )
        .join(
            most_recent_successful_api_q_obs,
            onclause=filtered_wikibase_subquery.c.id
            == most_recent_successful_api_q_obs.c.wikibase_id,
            isouter=True,
        )
        .join(
            most_recent_successful_sparql_q_obs,
            onclause=filtered_wikibase_subquery.c.id
            == most_recent_successful_sparql_q_obs.c.wikibase_id,
            isouter=True,
        )
        .join(
            most_recent_successful_ei_obs,
            onclause=filtered_wikibase_subquery.c.id
            == most_recent_successful_ei_obs.c.wikibase_id,
            isouter=True,
        )
        .join(
            most_recent_successful_rc_obs,
            onclause=filtered_wikibase_subquery.c.id
            == most_recent_successful_rc_obs.c.wikibase_id,
            isouter=True,
        )
        .join(
            most_recent_successful_mediawiki_obs,
            onclause=filtered_wikibase_subquery.c.id
            == most_recent_successful_mediawiki_obs.c.wikibase_id,
            isouter=True,
        )
        .join(
            most_recent_successful_manifest_obs,
            onclause=filtered_wikibase_subquery.c.id
            == most_recent_successful_manifest_obs.c.wikibase_id,
            isouter=True,
        )
    )

    return query
