import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import { useToastStore } from '@/stores/toast'

describe('toast store', () => {
  beforeEach(() => {
    vi.useFakeTimers()
    setActivePinia(createPinia())
  })

  afterEach(() => {
    vi.useRealTimers()
  })

  it('adds success toast', () => {
    const store = useToastStore()
    store.success('Saved', 'Contact saved.')

    expect(store.toasts).toHaveLength(1)
    expect(store.toasts[0].type).toBe('success')
    expect(store.toasts[0].title).toBe('Saved')
  })

  it('adds error toast', () => {
    const store = useToastStore()
    store.error('Error', 'Something failed.')

    expect(store.toasts[0].type).toBe('error')
    expect(store.toasts[0].message).toBe('Something failed.')
  })

  it('auto-removes toast after timeout', () => {
    const store = useToastStore()
    store.success('Saved', 'Done')

    expect(store.toasts).toHaveLength(1)
    vi.advanceTimersByTime(5000)
    expect(store.toasts).toHaveLength(0)
  })

  it('removeToast removes specific toast', () => {
    const store = useToastStore()
    store.info('Info', 'Message')
    const toastId = store.toasts[0].id

    store.removeToast(toastId)
    expect(store.toasts).toHaveLength(0)
  })
})
