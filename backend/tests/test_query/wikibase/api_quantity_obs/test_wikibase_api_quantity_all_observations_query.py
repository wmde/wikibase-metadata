"""Test Wikibase All API Quantity Observations"""

from datetime import datetime, timezone

import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from model.database import WikibaseAPIQuantityObservationModel, WikibaseModel
from tests.test_query.wikibase.api_quantity_obs.api_quantity_fragment import (
    WIKIBASE_API_QUANTITY_OBSERVATION_FRAGMENT,
)
from tests.test_query.wikibase.api_quantity_obs.assert_api_quantity import (
    assert_api_quantity,
)
from tests.test_schema import test_schema
from tests.utils import assert_property_value

WIKIBASE_API_QUANTITY_ALL_OBSERVATIONS_QUERY = """
query MyQuery($wikibaseId: Int!) {
  wikibase(wikibaseId: $wikibaseId) {
    id
    apiQuantityObservations {
      allObservations {
        ...WikibaseAPIQuantityObservationFragment
      }
    }
  }
}

""" + WIKIBASE_API_QUANTITY_OBSERVATION_FRAGMENT


@pytest.fixture
async def wikibase_with_two_api_quantity_observations(db_session):
    """Create a wikibase with two api quantity observations"""
    async with AsyncSession(bind=db_session) as session:
        wikibase = WikibaseModel(
            wikibase_name="API Quantity All Observations Test Wikibase",
            base_url="https://api-quantity-all-obs-example.com",
            reuse=True,
            wikibase_type=None,
        )
        wikibase.checked = True
        session.add(wikibase)
        await session.flush()
        await session.refresh(wikibase)

        obs1 = WikibaseAPIQuantityObservationModel()
        obs1.wikibase_id = wikibase.id
        obs1.returned_data = True
        obs1.observation_date = datetime(2024, 3, 1, tzinfo=timezone.utc)
        obs1.total_items = 2
        obs1.total_lexemes = 4
        obs1.total_properties = 1
        session.add(obs1)
        await session.flush()
        await session.refresh(obs1)

        obs2 = WikibaseAPIQuantityObservationModel()
        obs2.wikibase_id = wikibase.id
        obs2.returned_data = True
        obs2.observation_date = datetime(2024, 3, 2, tzinfo=timezone.utc)
        obs2.total_items = 2
        obs2.total_lexemes = None
        obs2.total_properties = 1
        session.add(obs2)
        await session.flush()
        await session.refresh(obs2)

        wikibase_id = wikibase.id
        obs1_id = str(obs1.id)
        obs2_id = str(obs2.id)
    return wikibase_id, obs1_id, obs2_id


@pytest.mark.asyncio
@pytest.mark.query
@pytest.mark.quantity
async def test_wikibase_api_quantity_all_observations_query(
    wikibase_with_two_api_quantity_observations,
):  # pylint: disable=redefined-outer-name
    """Test Wikibase All API Quantity Observations"""

    wikibase_id, obs1_id, obs2_id = wikibase_with_two_api_quantity_observations

    result = await test_schema.execute(
        WIKIBASE_API_QUANTITY_ALL_OBSERVATIONS_QUERY,
        variable_values={"wikibaseId": wikibase_id},
    )

    assert result.errors is None
    assert result.data is not None
    assert "wikibase" in result.data
    result_wikibase = result.data["wikibase"]
    assert_property_value(result_wikibase, "id", str(wikibase_id))
    assert "apiQuantityObservations" in result_wikibase

    assert "allObservations" in result_wikibase["apiQuantityObservations"]
    assert (
        len(
            api_quantity_observation_list := result_wikibase["apiQuantityObservations"][
                "allObservations"
            ]
        )
        == 2
    )

    for index, (
        expected_id,
        expected_returned_data,
        expected_items,
        expected_lexemes,
        expected_properties,
    ) in enumerate([(obs1_id, True, 2, 4, 1), (obs2_id, True, 2, None, 1)]):
        assert_api_quantity(
            api_quantity_observation_list[index],
            expected_id,
            expected_returned_data,
            expected_items,
            expected_lexemes,
            expected_properties,
        )
