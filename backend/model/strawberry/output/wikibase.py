"""Wikibase Instance Strawberry Model"""

from typing import Optional
from sqlalchemy import select
from sqlalchemy.orm import joinedload
from sqlalchemy.orm.base import instance_state
import strawberry

from data.database_connection import get_async_session
from model.database import WikibaseModel
from model.enum import WikibaseCategory, WikibaseType
from model.strawberry.output.observation import (
    WikibaseAPIQuantityObservationStrawberryModel,
    WikibaseConnectivityObservationStrawberryModel,
    WikibaseExternalIdentifierObservationStrawberryModel,
    WikibaseLogObservationStrawberryModel,
    WikibaseObservationSetStrawberryModel,
    WikibasePropertyPopularityObservationStrawberryModel,
    WikibaseRecentChangesObservationStrawberryModel,
    WikibaseSoftwareVersionObservationStrawberryModel,
    WikibaseSPARQLQuantityObservationStrawberryModel,
    WikibaseStatisticsObservationStrawberryModel,
    WikibaseTimeToFirstValueObservationStrawberryModel,
    WikibaseUserObservationStrawberryModel,
)
from model.strawberry.output.wikibase_language_set import (
    WikibaseLanguageSetStrawberryModel,
)
from model.strawberry.output.wikibase_location import WikibaseLocationStrawberryModel
from model.strawberry.output.wikibase_url_set import WikibaseURLSetStrawberryModel


@strawberry.type(name="Wikibase")
class WikibaseStrawberryModel:
    """Wikibase Instance"""

    id: strawberry.ID
    title: str = strawberry.field(description="Wikibase Name")
    organization: Optional[str] = strawberry.field(description="Organization")
    description: Optional[str] = strawberry.field(description="Description")
    category: Optional[WikibaseCategory] = strawberry.field(
        description="Wikibase Category"
    )
    wikibase_type: WikibaseType = strawberry.field(description="Cloud, Suite, Other")

    location: WikibaseLocationStrawberryModel = strawberry.field(
        description="Wikibase Location"
    )
    languages: WikibaseLanguageSetStrawberryModel = strawberry.field(
        description="Languages"
    )
    urls: WikibaseURLSetStrawberryModel = strawberry.field(description="URLs")

    _api_quantity_observations: strawberry.Private[
        Optional[list[WikibaseAPIQuantityObservationStrawberryModel]]
    ]
    _connectivity_observations: strawberry.Private[
        Optional[list[WikibaseConnectivityObservationStrawberryModel]]
    ]
    _external_identifier_observations: strawberry.Private[
        Optional[list[WikibaseExternalIdentifierObservationStrawberryModel]]
    ]
    _log_observations: strawberry.Private[
        Optional[WikibaseLogObservationStrawberryModel]
    ]
    _property_popularity_observations: strawberry.Private[
        Optional[list[WikibasePropertyPopularityObservationStrawberryModel]]
    ]
    _sparql_quantity_observations: strawberry.Private[
        Optional[list[WikibaseSPARQLQuantityObservationStrawberryModel]]
    ]
    _recent_changes_observations: strawberry.Private[
        Optional[list[WikibaseRecentChangesObservationStrawberryModel]]
    ]
    _software_version_observations: strawberry.Private[
        Optional[list[WikibaseSoftwareVersionObservationStrawberryModel]]
    ]
    _statistics_observations: strawberry.Private[
        Optional[list[WikibaseStatisticsObservationStrawberryModel]]
    ]
    _time_to_first_value_observations: strawberry.Private[
        Optional[list[WikibaseTimeToFirstValueObservationStrawberryModel]]
    ]
    _user_observations: strawberry.Private[
        Optional[list[WikibaseUserObservationStrawberryModel]]
    ]

    @strawberry.field(description="API Quantity Data")
    async def api_quantity_observations(
        self,
    ) -> WikibaseObservationSetStrawberryModel[
        WikibaseAPIQuantityObservationStrawberryModel
    ]:
        """Summon API Quantity Data on Specific Request"""

        if self._api_quantity_observations is not None:
            return WikibaseObservationSetStrawberryModel.marshal(
                self._api_quantity_observations
            )
        async with get_async_session() as async_session:
            model = (
                (
                    await async_session.scalars(
                        select(WikibaseModel)
                        .options(joinedload(WikibaseModel.api_quantity_observations))
                        .where(WikibaseModel.id == int(self.id))
                    )
                )
                .unique()
                .one()
            )
            return WikibaseObservationSetStrawberryModel.marshal(
                WikibaseAPIQuantityObservationStrawberryModel.marshal(o)
                for o in model.api_quantity_observations
            )

    @strawberry.field(description="Connectivity Data")
    async def connectivity_observations(
        self,
    ) -> WikibaseObservationSetStrawberryModel[
        WikibaseConnectivityObservationStrawberryModel
    ]:
        """Summon Connectivity Data on Specific Request"""

        if self._connectivity_observations is not None:
            return WikibaseObservationSetStrawberryModel.marshal(
                self._connectivity_observations
            )
        async with get_async_session() as async_session:
            model = (
                (
                    await async_session.scalars(
                        select(WikibaseModel)
                        .options(joinedload(WikibaseModel.connectivity_observations))
                        .where(WikibaseModel.id == int(self.id))
                    )
                )
                .unique()
                .one()
            )
            return WikibaseObservationSetStrawberryModel.marshal(
                WikibaseConnectivityObservationStrawberryModel.marshal(o)
                for o in model.connectivity_observations
            )

    @strawberry.field(description="External Identifier Data")
    async def external_identifier_observations(
        self,
    ) -> WikibaseObservationSetStrawberryModel[
        WikibaseExternalIdentifierObservationStrawberryModel
    ]:
        """Summon External Identifier Data on Specific Request"""

        if self._external_identifier_observations is not None:
            return WikibaseObservationSetStrawberryModel.marshal(
                self._external_identifier_observations
            )
        async with get_async_session() as async_session:
            model = (
                (
                    await async_session.scalars(
                        select(WikibaseModel)
                        .options(
                            joinedload(WikibaseModel.external_identifier_observations)
                        )
                        .where(WikibaseModel.id == int(self.id))
                    )
                )
                .unique()
                .one()
            )
            return WikibaseObservationSetStrawberryModel.marshal(
                WikibaseExternalIdentifierObservationStrawberryModel.marshal(o)
                for o in model.external_identifier_observations
            )

    @strawberry.field(description="Log Data")
    async def log_observations(self) -> WikibaseLogObservationStrawberryModel:
        """Summon Log Data on Specific Request"""

        if self._log_observations is not None:
            return self._log_observations
        async with get_async_session() as async_session:
            model = (
                (
                    await async_session.scalars(
                        select(WikibaseModel)
                        .options(joinedload(WikibaseModel.log_month_observations))
                        .where(WikibaseModel.id == int(self.id))
                    )
                )
                .unique()
                .one()
            )
            return WikibaseLogObservationStrawberryModel.marshal(model)

    @strawberry.field(description="Property Popularity Data")
    async def property_popularity_observations(
        self,
    ) -> WikibaseObservationSetStrawberryModel[
        WikibasePropertyPopularityObservationStrawberryModel
    ]:
        """Summon Property Popularity Data on Specific Request"""

        if self._property_popularity_observations is not None:
            return WikibaseObservationSetStrawberryModel.marshal(
                self._property_popularity_observations
            )
        async with get_async_session() as async_session:
            model = (
                (
                    await async_session.scalars(
                        select(WikibaseModel)
                        .options(
                            joinedload(WikibaseModel.property_popularity_observations)
                        )
                        .where(WikibaseModel.id == int(self.id))
                    )
                )
                .unique()
                .one()
            )
            return WikibaseObservationSetStrawberryModel.marshal(
                WikibasePropertyPopularityObservationStrawberryModel.marshal(o)
                for o in model.property_popularity_observations
            )

    @strawberry.field(deprecation_reason="moved to sparqlQuantityObservations")
    async def quantity_observations(
        self,
    ) -> WikibaseObservationSetStrawberryModel[
        WikibaseSPARQLQuantityObservationStrawberryModel
    ]:
        """moved to sparqlQuantityObservations"""

        return await self.sparql_quantity_observations()

    @strawberry.field(description="Recent Changes Data")
    async def recent_changes_observations(
        self,
    ) -> WikibaseObservationSetStrawberryModel[
        WikibaseRecentChangesObservationStrawberryModel
    ]:
        """Summon Recent Changes Data on Specific Request"""

        if self._recent_changes_observations is not None:
            return WikibaseObservationSetStrawberryModel.marshal(
                self._recent_changes_observations
            )
        async with get_async_session() as async_session:
            model = (
                (
                    await async_session.scalars(
                        select(WikibaseModel)
                        .options(joinedload(WikibaseModel.recent_changes_observations))
                        .where(WikibaseModel.id == int(self.id))
                    )
                )
                .unique()
                .one()
            )
            return WikibaseObservationSetStrawberryModel.marshal(
                WikibaseRecentChangesObservationStrawberryModel.marshal(o)
                for o in model.recent_changes_observations
            )

    @strawberry.field(description="Software Version Data")
    async def software_version_observations(
        self,
    ) -> WikibaseObservationSetStrawberryModel[
        WikibaseSoftwareVersionObservationStrawberryModel
    ]:
        """Summon Software Version Data on Specific Request"""

        if self._software_version_observations is not None:
            return WikibaseObservationSetStrawberryModel.marshal(
                self._software_version_observations
            )
        async with get_async_session() as async_session:
            model = (
                (
                    await async_session.scalars(
                        select(WikibaseModel)
                        .options(
                            joinedload(WikibaseModel.software_version_observations)
                        )
                        .where(WikibaseModel.id == int(self.id))
                    )
                )
                .unique()
                .one()
            )
            return WikibaseObservationSetStrawberryModel.marshal(
                WikibaseSoftwareVersionObservationStrawberryModel.marshal(o)
                for o in model.software_version_observations
            )

    @strawberry.field(description="SPARQL Quantity Data")
    async def sparql_quantity_observations(
        self,
    ) -> WikibaseObservationSetStrawberryModel[
        WikibaseSPARQLQuantityObservationStrawberryModel
    ]:
        """Summon Quantity Data on Specific Request"""

        if self._sparql_quantity_observations is not None:
            return WikibaseObservationSetStrawberryModel.marshal(
                self._sparql_quantity_observations
            )
        async with get_async_session() as async_session:
            model = (
                (
                    await async_session.scalars(
                        select(WikibaseModel)
                        .options(joinedload(WikibaseModel.sparql_quantity_observations))
                        .where(WikibaseModel.id == int(self.id))
                    )
                )
                .unique()
                .one()
            )
            return WikibaseObservationSetStrawberryModel.marshal(
                WikibaseSPARQLQuantityObservationStrawberryModel.marshal(o)
                for o in model.sparql_quantity_observations
            )

    @strawberry.field(description="Statistics Data")
    async def statistics_observations(
        self,
    ) -> WikibaseObservationSetStrawberryModel[
        WikibaseStatisticsObservationStrawberryModel
    ]:
        """Summon Statistics Data on Specific Request"""

        if self._statistics_observations is not None:
            return WikibaseObservationSetStrawberryModel.marshal(
                self._statistics_observations
            )
        async with get_async_session() as async_session:
            model = (
                (
                    await async_session.scalars(
                        select(WikibaseModel)
                        .options(joinedload(WikibaseModel.statistics_observations))
                        .where(WikibaseModel.id == int(self.id))
                    )
                )
                .unique()
                .one()
            )
            return WikibaseObservationSetStrawberryModel.marshal(
                WikibaseStatisticsObservationStrawberryModel.marshal(o)
                for o in model.statistics_observations
            )

    @strawberry.field(description="Time to First Value Data")
    async def time_to_first_value_observations(
        self,
    ) -> WikibaseObservationSetStrawberryModel[
        WikibaseTimeToFirstValueObservationStrawberryModel
    ]:
        """Summon Time to First Value Data on Specific Request"""

        if self._time_to_first_value_observations is not None:
            return WikibaseObservationSetStrawberryModel.marshal(
                self._time_to_first_value_observations
            )
        async with get_async_session() as async_session:
            model = (
                (
                    await async_session.scalars(
                        select(WikibaseModel)
                        .options(
                            joinedload(WikibaseModel.time_to_first_value_observations)
                        )
                        .where(WikibaseModel.id == int(self.id))
                    )
                )
                .unique()
                .one()
            )
            return WikibaseObservationSetStrawberryModel.marshal(
                WikibaseTimeToFirstValueObservationStrawberryModel.marshal(o)
                for o in model.time_to_first_value_observations
            )

    @strawberry.field(description="User Data")
    async def user_observations(
        self,
    ) -> WikibaseObservationSetStrawberryModel[WikibaseUserObservationStrawberryModel]:
        """Summon User Data on Specific Request"""

        if self._user_observations is not None:
            return WikibaseObservationSetStrawberryModel.marshal(
                self._user_observations
            )
        async with get_async_session() as async_session:
            model = (
                (
                    await async_session.scalars(
                        select(WikibaseModel)
                        .options(joinedload(WikibaseModel.user_observations))
                        .where(WikibaseModel.id == int(self.id))
                    )
                )
                .unique()
                .one()
            )
            return WikibaseObservationSetStrawberryModel.marshal(
                WikibaseUserObservationStrawberryModel.marshal(o)
                for o in model.user_observations
            )

    @classmethod
    def marshal(cls, model: WikibaseModel) -> "WikibaseStrawberryModel":
        """Coerce Database Model to Strawberry Model"""
        state = instance_state(model)

        def get_preloaded(attr: str):
            return getattr(model, attr) if attr in state.dict else None

        api_quantity = get_preloaded("api_quantity_observations")
        connectivity = get_preloaded("connectivity_observations")
        external_identifier = get_preloaded("external_identifier_observations")
        log_month = get_preloaded("log_month_observations")
        property_popularity = get_preloaded("property_popularity_observations")
        recent_changes = get_preloaded("recent_changes_observations")
        software_version = get_preloaded("software_version_observations")
        sparql_quantity = get_preloaded("sparql_quantity_observations")
        statistics = get_preloaded("statistics_observations")
        time_to_first_value = get_preloaded("time_to_first_value_observations")
        user = get_preloaded("user_observations")

        return cls(
            id=strawberry.ID(model.id),
            title=model.wikibase_name,
            organization=model.organization,
            description=model.description,
            category=model.category.category if model.category is not None else None,
            location=WikibaseLocationStrawberryModel.marshal(model),
            languages=WikibaseLanguageSetStrawberryModel.marshal(model),
            urls=WikibaseURLSetStrawberryModel.marshal(model),
            wikibase_type=model.wikibase_type or WikibaseType.UNKNOWN,
            _api_quantity_observations=(
                [
                    WikibaseAPIQuantityObservationStrawberryModel.marshal(o)
                    for o in api_quantity
                ]
                if api_quantity is not None
                else None
            ),
            _connectivity_observations=(
                [
                    WikibaseConnectivityObservationStrawberryModel.marshal(o)
                    for o in connectivity
                ]
                if connectivity is not None
                else None
            ),
            _external_identifier_observations=(
                [
                    WikibaseExternalIdentifierObservationStrawberryModel.marshal(o)
                    for o in external_identifier
                ]
                if external_identifier is not None
                else None
            ),
            _log_observations=(
                WikibaseLogObservationStrawberryModel.marshal(model)
                if log_month is not None
                else None
            ),
            _property_popularity_observations=(
                [
                    WikibasePropertyPopularityObservationStrawberryModel.marshal(o)
                    for o in property_popularity
                ]
                if property_popularity is not None
                else None
            ),
            _recent_changes_observations=(
                [
                    WikibaseRecentChangesObservationStrawberryModel.marshal(o)
                    for o in recent_changes
                ]
                if recent_changes is not None
                else None
            ),
            _software_version_observations=(
                [
                    WikibaseSoftwareVersionObservationStrawberryModel.marshal(o)
                    for o in software_version
                ]
                if software_version is not None
                else None
            ),
            _sparql_quantity_observations=(
                [
                    WikibaseSPARQLQuantityObservationStrawberryModel.marshal(o)
                    for o in sparql_quantity
                ]
                if sparql_quantity is not None
                else None
            ),
            _statistics_observations=(
                [
                    WikibaseStatisticsObservationStrawberryModel.marshal(o)
                    for o in statistics
                ]
                if statistics is not None
                else None
            ),
            _time_to_first_value_observations=(
                [
                    WikibaseTimeToFirstValueObservationStrawberryModel.marshal(o)
                    for o in time_to_first_value
                ]
                if time_to_first_value is not None
                else None
            ),
            _user_observations=(
                [WikibaseUserObservationStrawberryModel.marshal(o) for o in user]
                if user is not None
                else None
            ),
        )
