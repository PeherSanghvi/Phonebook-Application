import { describe, it, expect, beforeEach } from 'vitest'
import { mount } from '@vue/test-utils'
import { createPinia, setActivePinia } from 'pinia'
import { nextTick } from 'vue'
import ToastNotification from '@/components/ToastNotification.vue'
import { useToastStore } from '@/stores/toast'

describe('ToastNotification', () => {
  let pinia

  beforeEach(() => {
    pinia = createPinia()
    setActivePinia(pinia)
  })

  it('renders toasts from the store', async () => {
    const wrapper = mount(ToastNotification, {
      global: { plugins: [pinia] },
    })
    const toastStore = useToastStore()

    toastStore.success('Saved', 'Contact saved successfully.')
    await nextTick()

    expect(wrapper.text()).toContain('Saved')
    expect(wrapper.text()).toContain('Contact saved successfully.')
  })

  it('removes toast when close button is clicked', async () => {
    const wrapper = mount(ToastNotification, {
      global: { plugins: [pinia] },
    })
    const toastStore = useToastStore()

    toastStore.error('Error', 'Something went wrong.')
    await nextTick()
    expect(wrapper.text()).toContain('Error')

    await wrapper.find('button').trigger('click')
    await nextTick()
    expect(wrapper.text()).not.toContain('Something went wrong.')
  })
})
