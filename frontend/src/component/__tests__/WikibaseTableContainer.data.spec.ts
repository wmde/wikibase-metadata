import { ResizeObserverMock } from '@/__tests__/global-mocks'
import testWikibases from '@/component/wikibase-table/__tests__/test-wikibases'
import WikibaseTableContainer from '@/component/WikibaseTableContainer.vue'
import vuetify from '@/plugin/vuetify'
import mockWikiPageStore from '@/stores/__tests__/mock-wikibase-page-store'
import mockWikiTotalStore from '@/stores/__tests__/mock-wikibase-total-store'
import type { WikibasePageStoreType } from '@/stores/wikibase-page-store'
import type { WikibaseTotalStoreType } from '@/stores/wikibase-total-store'
import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { beforeEach, describe, expect, it, vi } from 'vitest'

vi.stubGlobal('ResizeObserver', ResizeObserverMock)

const { mockFetchWikibasePage, mockFetchWikibaseTotal } = vi.hoisted(() => ({
	mockFetchWikibasePage: vi.fn().mockName('fetchWikibasePage'),
	mockFetchWikibaseTotal: vi.fn().mockName('fetchWikibaseTotal')
}))

vi.mock('@/stores/wikibase-page-store', () => ({
	useWikiPageStore: (): WikibasePageStoreType => ({
		...mockWikiPageStore,
		fetchWikibasePage: mockFetchWikibasePage,
		wikibasePage: {
			...mockWikiPageStore.wikibasePage,
			data: {
				data: testWikibases.slice(2),
				meta: { totalCount: testWikibases.length, totalPages: Math.ceil(testWikibases.length / 3) }
			}
		}
	})
}))
vi.mock('@/stores/wikibase-total-store', () => ({
	useWikiTotalStore: (): WikibaseTotalStoreType => ({
		...mockWikiTotalStore,
		fetchWikibaseTotal: mockFetchWikibaseTotal,
		wikibaseTotal: {
			...mockWikiTotalStore.wikibaseTotal,
			data: {
				totalCount: testWikibases.length,
				totalEdits: testWikibases
					.map((w) => w.recentChangesObservations.mostRecent)
					.reduce(
						(sum: number, current) =>
							sum + (current?.botChangeCount ?? 0) + (current?.humanChangeCount ?? 0),
						0
					),
				totalTriples: testWikibases
					.map((w) => w.sparqlQuantityObservations.mostRecent)
					.reduce((sum: number, current) => sum + (current?.totalTriples ?? 0), 0)
			}
		}
	})
}))

describe('WikibaseTableContainer', async () => {
	beforeEach(() => setActivePinia(createPinia()))

	it('renders properly', async () => {
		const wrapper = mount(WikibaseTableContainer, { global: { plugins: [vuetify] } })

		const tableContainer = wrapper.find('div.wikibase-table-container')
		expect(tableContainer.exists()).toEqual(true)

		const alert = wrapper.find('div.v-alert')
		expect(alert.exists()).toEqual(false)

		const showing = wrapper.find('div.show-count')
		expect(showing.exists()).toEqual(true)
		expect(showing.text()).toEqual('Showing 3 of 5 instances')

		const search = wrapper.find('div.search-text')
		expect(search.exists()).toEqual(true)

		const table = tableContainer.find('div.wikibase-table')
		expect(table.exists()).toEqual(true)
	})
})
