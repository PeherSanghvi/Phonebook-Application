import { describe, it, expect, vi, beforeEach } from 'vitest'
import { mount, flushPromises } from '@vue/test-utils'
import { createRouter, createWebHistory } from 'vue-router'
import ContactList from '@/views/ContactList.vue'
import { useContactStore } from '@/stores/contact'

vi.mock('@/stores/toast', () => ({
  useToastStore: () => ({
    success: vi.fn(),
    error: vi.fn(),
  }),
}))

const routes = [
  { path: '/', component: { template: '<div>Home</div>' } },
  { path: '/add', component: { template: '<div>Add</div>' } },
]

function createTestRouter() {
  return createRouter({
    history: createWebHistory(),
    routes,
  })
}

describe('ContactList', () => {
  beforeEach(() => {
    vi.restoreAllMocks()
  })

  it('renders heading and search bar', async () => {
    const router = createTestRouter()
    await router.push('/')
    await router.isReady()

    const store = useContactStore()
    vi.spyOn(store, 'fetchContacts').mockResolvedValue({
      data: [],
      total: 0,
      total_pages: 0,
    })

    const wrapper = mount(ContactList, {
      global: {
        plugins: [router],
        stubs: {
          ContactCard: true,
          Pagination: true,
          EmptyState: true,
          ConfirmModal: true,
        },
      },
    })

    await flushPromises()

    expect(wrapper.text()).toContain('Contacts')
    expect(wrapper.find('input').exists()).toBe(true)
  })

  it('shows empty state when no contacts', async () => {
    const router = createTestRouter()
    await router.push('/')
    await router.isReady()

    const store = useContactStore()
    vi.spyOn(store, 'fetchContacts').mockResolvedValue({
      data: [],
      total: 0,
      total_pages: 0,
    })
    store.contacts = []
    store.total = 0
    store.totalPages = 0
    store.isLoading = false
    store.error = null

    const wrapper = mount(ContactList, {
      global: {
        plugins: [router],
        stubs: {
          ContactCard: true,
          Pagination: true,
          ConfirmModal: true,
          SearchBar: {
            template: '<input />',
            props: ['modelValue', 'placeholder'],
          },
        },
      },
    })

    await flushPromises()
    expect(wrapper.text()).toContain('No contacts yet')
  })
})
