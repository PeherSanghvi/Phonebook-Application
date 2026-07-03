import { describe, it, expect, vi } from 'vitest'
import { mount, flushPromises } from '@vue/test-utils'
import { createRouter, createWebHistory } from 'vue-router'
import ContactAdd from '@/views/ContactAdd.vue'
import ContactForm from '@/components/ContactForm.vue'
import { useContactStore } from '@/stores/contact'

vi.mock('@/stores/toast', () => ({
  useToastStore: () => ({
    success: vi.fn(),
    error: vi.fn(),
  }),
}))

describe('ContactAdd', () => {
  it('renders add contact form', async () => {
    const router = createRouter({
      history: createWebHistory(),
      routes: [{ path: '/add', component: ContactAdd }],
    })
    await router.push('/add')
    await router.isReady()

    const wrapper = mount(ContactAdd, {
      global: {
        plugins: [router],
        stubs: {
          ContactForm: {
            template: '<form data-testid="contact-form"><button type="submit">Create</button></form>',
          },
        },
      },
    })

    expect(wrapper.text()).toContain('Add Contact')
    expect(wrapper.find('[data-testid="contact-form"]').exists()).toBe(true)
  })

  it('submits contact through store', async () => {
    const router = createRouter({
      history: createWebHistory(),
      routes: [
        { path: '/add', component: ContactAdd },
        { path: '/', component: { template: '<div>Home</div>' } },
      ],
    })
    await router.push('/add')
    await router.isReady()

    const store = useContactStore()
    vi.spyOn(store, 'createContact').mockResolvedValue({ data: { id: 1, name: 'John' } })

    const wrapper = mount(ContactAdd, {
      global: { plugins: [router] },
    })

    await wrapper.findComponent(ContactForm).vm.$emit('submit', {
      name: 'John Doe',
      phone_number: '+14155552671',
      email: null,
      address: null,
    })
    await flushPromises()

    expect(store.createContact).toHaveBeenCalled()
  })
})
