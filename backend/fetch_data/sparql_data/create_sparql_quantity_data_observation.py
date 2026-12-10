"""Create Quantity Data Observation"""

from urllib.error import HTTPError, URLError

from requests.exceptions import ReadTimeout, SSLError, TooManyRedirects
from urllib3.exceptions import ConnectTimeoutError, MaxRetryError, NameResolutionError
from SPARQLWrapper.SPARQLExceptions import EndPointInternalError, EndPointNotFound

from data import get_async_session
from fetch_data.sparql_data.pull_wikidata import (
    SPARQLResponseMalformed,
    get_sparql_results,
)
from fetch_data.sparql_data.sparql_queries import (
    COUNT_ITEMS_QUERY,
    COUNT_LEXEMES_QUERY,
    COUNT_PROPERTIES_QUERY,
    COUNT_TRIPLES_QUERY,
)
from fetch_data.utils import get_wikibase_from_database
from logger import logger
from model.database import WikibaseModel, WikibaseSPARQLQuantityObservationModel


async def create_sparql_quantity_observation(wikibase_id: int) -> bool:
    """Create SPARQL Quantity Data Observation"""

    logger.debug(
        "SPARQL Quantity: Attempting Observation", extra={"wikibase": wikibase_id}
    )

    async with get_async_session() as async_session:
        wikibase: WikibaseModel = await get_wikibase_from_database(
            async_session=async_session,
            wikibase_id=wikibase_id,
            join_sparql_quantity_observations=True,
            require_sparql_endpoint=True,
        )
        sparql_endpoint_url = wikibase.sparql_endpoint_url.url

    observation = await compile_sparql_quantity_observation(
        wikibase_id=wikibase_id,
        sparql_endpoint_url=sparql_endpoint_url,
    )

    async with get_async_session() as async_session:
        wikibase = await get_wikibase_from_database(
            async_session=async_session,
            wikibase_id=wikibase_id,
            join_sparql_quantity_observations=True,
            require_sparql_endpoint=True,
        )

        wikibase.sparql_quantity_observations.append(observation)

        await async_session.commit()

    logger.debug(
        "Quantity: Observation returned data: " + str(observation.returned_data),
        extra={"wikibase": wikibase_id},
    )

    return observation.returned_data


async def compile_sparql_quantity_observation(
    wikibase_id: int, sparql_endpoint_url: str
) -> WikibaseSPARQLQuantityObservationModel:
    """Compile Quantity Observation"""

    observation = WikibaseSPARQLQuantityObservationModel()
    try:
        logger.info("Fetching Property Count", extra={"wikibase": wikibase_id})
        property_count_results = await get_sparql_results(
            sparql_endpoint_url,
            COUNT_PROPERTIES_QUERY,
            "COUNT_PROPERTIES_QUERY",
        )
        observation.total_properties = int(
            property_count_results["results"]["bindings"][0]["count"]["value"]
        )

        logger.info("Fetching Item Count", extra={"wikibase": wikibase_id})
        item_count_results = await get_sparql_results(
            sparql_endpoint_url,
            COUNT_ITEMS_QUERY,
            "COUNT_ITEMS_QUERY",
        )
        observation.total_items = int(
            item_count_results["results"]["bindings"][0]["count"]["value"]
        )

        logger.info("Fetching Lexeme Count", extra={"wikibase": wikibase_id})
        lexeme_count_results = await get_sparql_results(
            sparql_endpoint_url,
            COUNT_LEXEMES_QUERY,
            "COUNT_LEXEMES_QUERY",
        )
        observation.total_lexemes = int(
            lexeme_count_results["results"]["bindings"][0]["count"]["value"]
        )

        logger.info("Fetching Triple Count", extra={"wikibase": wikibase_id})
        triple_count_results = await get_sparql_results(
            sparql_endpoint_url,
            COUNT_TRIPLES_QUERY,
            "COUNT_TRIPLES_QUERY",
        )
        observation.total_triples = int(
            triple_count_results["results"]["bindings"][0]["count"]["value"]
        )

        observation.returned_data = True
    except (
        ConnectTimeoutError,
        ConnectionError,
        EndPointNotFound,
        MaxRetryError,
        NameResolutionError,
        ReadTimeout,
        SSLError,
        TimeoutError,
        TooManyRedirects,
    ):
        logger.error("SuspectWikibaseOfflineError", extra={"wikibase": wikibase_id})
        observation.returned_data = False
    except (EndPointInternalError, HTTPError, SPARQLResponseMalformed, URLError):
        logger.warning(
            "QuantityDataError",
            extra={"wikibase": wikibase_id},
        )
        observation.returned_data = False

    return observation
