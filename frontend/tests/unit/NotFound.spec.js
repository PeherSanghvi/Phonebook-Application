import { describe, it, expect } from 'vitest'
import { mount } from '@vue/test-utils'
import { createRouter, createWebHistory } from 'vue-router'
import NotFound from '@/views/NotFound.vue'

describe('NotFound', () => {
  it('renders 404 message', async () => {
    const router = createRouter({
      history: createWebHistory(),
      routes: [
        { path: '/missing', component: NotFound },
        { path: '/', component: { template: '<div>Home</div>' } },
      ],
    })
    await router.push('/missing')
    await router.isReady()

    const wrapper = mount(NotFound, {
      global: { plugins: [router] },
    })

    expect(wrapper.text()).toContain('404')
    expect(wrapper.text()).toContain('Page not found')
    expect(wrapper.text()).toContain('Back to Contacts')
  })
})
