import { describe, it, expect } from 'vitest'
import { mount } from '@vue/test-utils'
import ConfirmModal from '@/components/ConfirmModal.vue'

describe('ConfirmModal', () => {
  it('does not render when closed', () => {
    const wrapper = mount(ConfirmModal, {
      props: { isOpen: false },
      attachTo: document.body,
    })

    expect(wrapper.text()).toBe('')
    wrapper.unmount()
  })

  it('renders title and message when open', () => {
    const wrapper = mount(ConfirmModal, {
      props: {
        isOpen: true,
        title: 'Delete Contact',
        message: 'Are you sure?',
      },
      attachTo: document.body,
    })

    expect(document.body.textContent).toContain('Delete Contact')
    expect(document.body.textContent).toContain('Are you sure?')
    wrapper.unmount()
  })

  it('emits confirm and cancel events', async () => {
    const wrapper = mount(ConfirmModal, {
      props: {
        isOpen: true,
        confirmLabel: 'Delete',
      },
      attachTo: document.body,
    })

    const buttons = document.body.querySelectorAll('button')
    buttons[0].click()
    expect(wrapper.emitted('confirm')).toBeTruthy()

    buttons[1].click()
    expect(wrapper.emitted('cancel')).toBeTruthy()
    wrapper.unmount()
  })
})
