import { describe, it, expect } from 'vitest'
import { mount } from '@vue/test-utils'
import LoadingSpinner from '@/components/LoadingSpinner.vue'

describe('LoadingSpinner', () => {
  it('renders default loading message', () => {
    const wrapper = mount(LoadingSpinner)
    expect(wrapper.text()).toContain('Loading...')
  })

  it('renders custom message', () => {
    const wrapper = mount(LoadingSpinner, {
      props: { message: 'Fetching contacts...' },
    })
    expect(wrapper.text()).toContain('Fetching contacts...')
  })

  it('renders spinner element', () => {
    const wrapper = mount(LoadingSpinner)
    expect(wrapper.find('.animate-spin').exists()).toBe(true)
  })
})
