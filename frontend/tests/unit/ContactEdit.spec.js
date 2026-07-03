import { describe, it, expect, vi } from 'vitest'
import { mount, flushPromises } from '@vue/test-utils'
import { createRouter, createWebHistory } from 'vue-router'
import ContactEdit from '@/views/ContactEdit.vue'
import { useContactStore } from '@/stores/contact'

vi.mock('@/stores/toast', () => ({
  useToastStore: () => ({
    success: vi.fn(),
    error: vi.fn(),
  }),
}))

describe('ContactEdit', () => {
  it('shows loading state initially', async () => {
    const router = createRouter({
      history: createWebHistory(),
      routes: [{ path: '/edit/:id', component: ContactEdit, props: true }],
    })
    await router.push('/edit/1')
    await router.isReady()

    const store = useContactStore()
    store.isLoading = true
    vi.spyOn(store, 'fetchContact').mockImplementation(() => new Promise(() => {}))

    const wrapper = mount(ContactEdit, {
      props: { id: '1' },
      global: {
        plugins: [router],
        stubs: { ContactForm: true },
      },
    })

    expect(wrapper.text()).toContain('Loading contact...')
  })

  it('shows not found when contact is missing', async () => {
    const router = createRouter({
      history: createWebHistory(),
      routes: [{ path: '/edit/:id', component: ContactEdit, props: true }],
    })
    await router.push('/edit/1')
    await router.isReady()

    const store = useContactStore()
    store.isLoading = false
    store.currentContact = null
    vi.spyOn(store, 'fetchContact').mockRejectedValue({ response: { status: 404 } })

    const wrapper = mount(ContactEdit, {
      props: { id: '1' },
      global: {
        plugins: [router],
        stubs: { ContactForm: true },
      },
    })

    await flushPromises()
    expect(wrapper.text()).toContain('Contact not found')
  })
})
