import gql from 'graphql-tag'

export const singleWikibaseQuery = gql`
	query SingleWikibase($wikibaseId: Int!) {
		wikibase(wikibaseId: $wikibaseId) {
			...SingleWikibase
		}
	}

	fragment SingleWikibase on Wikibase {
		id
		title
		category
		description
		urls {
			baseUrl
			scriptPath
			sparqlFrontendUrl
		}
		wikibaseType
		apiQuantityObservations {
			mostRecent {
				id
				observationDate
				totalItems
				totalLexemes
				totalProperties
			}
		}
		externalIdentifierObservations {
			mostRecent {
				id
				observationDate
				totalExternalIdentifierStatements
			}
		}
		sparqlQuantityObservations {
			mostRecent {
				id
				observationDate
				totalItems
				totalLexemes
				totalProperties
				totalTriples
			}
		}
		recentChangesObservations {
			mostRecent {
				id
				observationDate
				botChangeCount
				humanChangeCount
			}
		}
		timeToFirstValueObservations {
			mostRecent {
				id
				initiationDate
				itemDates {
					id
					q
					creationDate
				}
			}
		}
	}
`
