import { describe, it, expect } from 'vitest'
import { mount } from '@vue/test-utils'
import SpinnerIcon from '@/components/SpinnerIcon.vue'

describe('SpinnerIcon', () => {
  it('renders an svg element', () => {
    const wrapper = mount(SpinnerIcon)
    expect(wrapper.find('svg').exists()).toBe(true)
  })

  it('passes attributes to svg', () => {
    const wrapper = mount(SpinnerIcon, {
      attrs: { class: 'h-4 w-4 animate-spin' },
    })
    expect(wrapper.find('svg').classes()).toContain('animate-spin')
  })
})
