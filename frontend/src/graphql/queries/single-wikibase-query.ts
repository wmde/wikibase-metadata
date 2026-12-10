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
		recentChangesObservations {
			mostRecent {
				id
				observationDate
				botChangeCount
				humanChangeCount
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
