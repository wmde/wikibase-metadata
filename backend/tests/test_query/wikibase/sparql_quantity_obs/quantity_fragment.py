"""Quantity Observation Fragment"""

WIKIBASE_SPARQL_QUANTITY_OBSERVATION_FRAGMENT = """
fragment WikibaseQuantityObservationFragment on WikibaseSparqlQuantityObservation {
  id
  observationDate
  returnedData
  totalItems
  totalLexemes
  totalProperties
  totalTriples
}
"""
