import { describe, it, expect } from 'vitest'
import { mount } from '@vue/test-utils'
import EmptyState from '@/components/EmptyState.vue'

describe('EmptyState', () => {
  it('renders title and description', () => {
    const wrapper = mount(EmptyState, {
      props: {
        title: 'No contacts yet',
        description: 'Add your first contact.',
      },
    })

    expect(wrapper.text()).toContain('No contacts yet')
    expect(wrapper.text()).toContain('Add your first contact.')
  })

  it('renders action slot content', () => {
    const wrapper = mount(EmptyState, {
      props: { title: 'Empty' },
      slots: {
        action: '<button>Add Contact</button>',
      },
    })

    expect(wrapper.text()).toContain('Add Contact')
  })

  it('renders icon slot content', () => {
    const wrapper = mount(EmptyState, {
      props: { title: 'Empty' },
      slots: {
        icon: '<span data-testid="custom-icon">Icon</span>',
      },
    })

    expect(wrapper.find('[data-testid="custom-icon"]').exists()).toBe(true)
  })
})
