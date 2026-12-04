"""API Quantity Observation Fragment"""

WIKIBASE_API_QUANTITY_OBSERVATION_FRAGMENT = """
fragment WikibaseAPIQuantityObservationFragment on WikibaseAPIQuantityObservation {
  id
  observationDate
  returnedData
  totalItems
  totalLexemes
  totalProperties
}
"""
