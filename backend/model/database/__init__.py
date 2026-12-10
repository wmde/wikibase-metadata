"""Database Models"""

from model.database.base import ModelBase
from model.database.wikibase_category_model import WikibaseCategoryModel
from model.database.wikibase_language_model import WikibaseLanguageModel
from model.database.wikibase_model import WikibaseModel
from model.database.wikibase_observation import (
    WikibaseAPIQuantityObservationModel,
    WikibaseConnectivityObservationItemRelationshipCountModel,
    WikibaseConnectivityObservationObjectRelationshipCountModel,
    WikibaseConnectivityObservationModel,
    WikibaseExternalIdentifierObservationModel,
    WikibaseItemDateModel,
    WikibaseLogMonthLogTypeObservationModel,
    WikibaseLogMonthObservationModel,
    WikibaseLogMonthUserTypeObservationModel,
    WikibasePropertyPopularityCountModel,
    WikibasePropertyPopularityObservationModel,
    WikibaseRecentChangesObservationModel,
    WikibaseSoftwareVersionModel,
    WikibaseSoftwareVersionObservationModel,
    WikibaseSPARQLQuantityObservationModel,
    WikibaseStatisticsObservationModel,
    WikibaseTimeToFirstValueObservationModel,
    WikibaseUserGroupModel,
    WikibaseUserObservationGroupModel,
    WikibaseUserObservationModel,
)
from model.database.wikibase_software import (
    WikibaseSoftwareModel,
    WikibaseSoftwareTagModel,
)
from model.database.wikibase_url_model import WikibaseURLModel
