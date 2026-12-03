"""Test update_out_of_date_api_quantity_observations"""

from datetime import UTC, datetime

from freezegun import freeze_time
import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from fetch_data import update_out_of_date_api_quantity_observations
from model.database import WikibaseAPIQuantityObservationModel, WikibaseModel
from tests.test_create_observation.api_quantity.test_create_api_quantity_observation import (
    ALL_PAGES_API_URL,
    DATA_DIRECTORY,
    NAMESPACE_API_URL,
)
from tests.test_schema import test_schema
from tests.utils import (
    MockResponse,
    assert_layered_property_count,
    assert_layered_property_value,
)

API_QUANTITY_QUERY = """
query APIQuantityObservationQuery($wikibaseId: Int!) {
  wikibase(wikibaseId: $wikibaseId) {
    id
    apiQuantityObservations {
      allObservations {
        id
        observationDate
        returnedData
        totalItems
        totalLexemes
        totalProperties
      }
      mostRecent {
        id
        observationDate
      }
    }
  }
}
"""


@pytest.fixture
async def wikibase_no_api_quantity(db_session):
    """Create 1 wikibase with no api quantity observations (out of date)"""

    async with AsyncSession(bind=db_session) as session:
        wikibase = WikibaseModel(
            wikibase_name="No API Quantity Wikibase",
            base_url="https://no-api-quantity-example.com",
            script_path="w",
            reuse=True,
            wikibase_type=None,
        )
        wikibase.checked = True
        session.add(wikibase)
        await session.flush()
        await session.refresh(wikibase)

        return wikibase


@pytest.fixture
async def wikibase_out_of_date_api_quantity(db_session):
    """Create 1 wikibase with no api quantity observations (out of date)"""

    async with AsyncSession(bind=db_session) as session:
        wikibase = WikibaseModel(
            wikibase_name="Out of Date API Quantity Wikibase",
            base_url="https://out-of-date-api-quantity-example.com",
            script_path="w",
            reuse=True,
            wikibase_type=None,
        )
        wikibase.checked = True
        session.add(wikibase)
        old_observation = WikibaseAPIQuantityObservationModel()
        old_observation.observation_date = datetime(2021, 1, 1, tzinfo=UTC)
        old_observation.returned_data = True
        old_observation.total_items = 25
        old_observation.total_lexemes = 36
        old_observation.total_properties = 16
        wikibase.api_quantity_observations.append(old_observation)
        await session.flush()
        await session.refresh(wikibase)

        return wikibase


@pytest.mark.asyncio
@pytest.mark.quantity
async def test_update_no_api_quantity_observations(
    wikibase_no_api_quantity, mocker
):  # pylint: disable=redefined-outer-name
    """Test - Wikibase has no existing observations"""

    def mock_get(*args, **kwargs):
        assert kwargs.get("timeout") == 300
        query = args[0]
        if (all_pages_match := ALL_PAGES_API_URL.match(query)) is not None:
            if all_pages_match.group(1) == "120":
                with open(f"{DATA_DIRECTORY}/allpages/items.json", mode="rb") as data:
                    return MockResponse(query, 200, data.read())
            if all_pages_match.group(1) == "146":
                with open(f"{DATA_DIRECTORY}/allpages/lexemes.json", mode="rb") as data:
                    return MockResponse(query, 200, data.read())
            if all_pages_match.group(1) == "122":
                with open(
                    f"{DATA_DIRECTORY}/allpages/properties.json", mode="rb"
                ) as data:
                    return MockResponse(query, 200, data.read())
        if NAMESPACE_API_URL.match(query) is not None:
            with open(f"{DATA_DIRECTORY}/namespaces/full.json", mode="rb") as data:
                return MockResponse(query, 200, data.read())

        raise NotImplementedError(query)

    mocker.patch(
        "fetch_data.utils.fetch_data_from_api.requests.get", side_effect=mock_get
    )

    before_result = await test_schema.execute(
        API_QUANTITY_QUERY, variable_values={"wikibaseId": wikibase_no_api_quantity.id}
    )
    assert_layered_property_count(
        before_result.data,
        ["wikibase", "apiQuantityObservations", "allObservations"],
        0,
    )

    update_result = await update_out_of_date_api_quantity_observations()
    assert update_result.failure == 0
    assert update_result.success == 1
    assert update_result.total == 1

    after_result = await test_schema.execute(
        API_QUANTITY_QUERY, variable_values={"wikibaseId": wikibase_no_api_quantity.id}
    )
    assert_layered_property_count(
        after_result.data, ["wikibase", "apiQuantityObservations", "allObservations"], 1
    )

    assert_layered_property_value(
        after_result.data,
        ["wikibase", "apiQuantityObservations", "allObservations", 0, "returnedData"],
        True,
    )
    assert_layered_property_value(
        after_result.data,
        ["wikibase", "apiQuantityObservations", "allObservations", 0, "totalItems"],
        10,
    )
    assert_layered_property_value(
        after_result.data,
        ["wikibase", "apiQuantityObservations", "allObservations", 0, "totalLexemes"],
        7,
    )
    assert_layered_property_value(
        after_result.data,
        [
            "wikibase",
            "apiQuantityObservations",
            "allObservations",
            0,
            "totalProperties",
        ],
        5,
    )


@freeze_time(datetime(2026, 1, 1, tzinfo=UTC))
@pytest.mark.asyncio
@pytest.mark.quantity
async def test_update_out_of_date_api_quantity_observations(
    wikibase_out_of_date_api_quantity, mocker
):  # pylint: disable=redefined-outer-name
    """Test - Wikibase has old observations"""

    def mock_get(*args, **kwargs):
        assert kwargs.get("timeout") == 300
        query = args[0]
        if (all_pages_match := ALL_PAGES_API_URL.match(query)) is not None:
            if all_pages_match.group(1) == "120":
                with open(f"{DATA_DIRECTORY}/allpages/items.json", mode="rb") as data:
                    return MockResponse(query, 200, data.read())
            if all_pages_match.group(1) == "146":
                with open(f"{DATA_DIRECTORY}/allpages/lexemes.json", mode="rb") as data:
                    return MockResponse(query, 200, data.read())
            if all_pages_match.group(1) == "122":
                with open(
                    f"{DATA_DIRECTORY}/allpages/properties.json", mode="rb"
                ) as data:
                    return MockResponse(query, 200, data.read())
        if NAMESPACE_API_URL.match(query) is not None:
            with open(f"{DATA_DIRECTORY}/namespaces/full.json", mode="rb") as data:
                return MockResponse(query, 200, data.read())

        raise NotImplementedError(query)

    mocker.patch(
        "fetch_data.utils.fetch_data_from_api.requests.get", side_effect=mock_get
    )

    before_result = await test_schema.execute(
        API_QUANTITY_QUERY,
        variable_values={"wikibaseId": wikibase_out_of_date_api_quantity.id},
    )
    assert_layered_property_count(
        before_result.data,
        ["wikibase", "apiQuantityObservations", "allObservations"],
        1,
    )

    update_result = await update_out_of_date_api_quantity_observations()
    assert update_result.failure == 0
    assert update_result.success == 1
    assert update_result.total == 1

    after_result = await test_schema.execute(
        API_QUANTITY_QUERY,
        variable_values={"wikibaseId": wikibase_out_of_date_api_quantity.id},
    )
    assert_layered_property_count(
        after_result.data, ["wikibase", "apiQuantityObservations", "allObservations"], 2
    )

    assert_layered_property_value(
        after_result.data,
        [
            "wikibase",
            "apiQuantityObservations",
            "allObservations",
            0,
            "observationDate",
        ],
        "2021-01-01T00:00:00+00:00",
    )
    assert_layered_property_value(
        after_result.data,
        ["wikibase", "apiQuantityObservations", "allObservations", 0, "returnedData"],
        True,
    )
    assert_layered_property_value(
        after_result.data,
        ["wikibase", "apiQuantityObservations", "allObservations", 0, "totalItems"],
        25,
    )
    assert_layered_property_value(
        after_result.data,
        ["wikibase", "apiQuantityObservations", "allObservations", 0, "totalLexemes"],
        36,
    )
    assert_layered_property_value(
        after_result.data,
        [
            "wikibase",
            "apiQuantityObservations",
            "allObservations",
            0,
            "totalProperties",
        ],
        16,
    )

    assert_layered_property_value(
        after_result.data,
        ["wikibase", "apiQuantityObservations", "allObservations", 1, "returnedData"],
        True,
    )
    assert_layered_property_value(
        after_result.data,
        ["wikibase", "apiQuantityObservations", "allObservations", 1, "totalItems"],
        10,
    )
    assert_layered_property_value(
        after_result.data,
        ["wikibase", "apiQuantityObservations", "allObservations", 1, "totalLexemes"],
        7,
    )
    assert_layered_property_value(
        after_result.data,
        [
            "wikibase",
            "apiQuantityObservations",
            "allObservations",
            1,
            "totalProperties",
        ],
        5,
    )
