import { describe, it, expect, vi, beforeEach } from 'vitest'
import { setActivePinia, createPinia } from 'pinia'
import { useContactStore } from '@/stores/contact'
import { contactService } from '@/services/contact'

vi.mock('@/services/contact', () => ({
  contactService: {
    getAll: vi.fn(),
    getById: vi.fn(),
    create: vi.fn(),
    update: vi.fn(),
    delete: vi.fn(),
  },
}))

describe('contact store', () => {
  beforeEach(() => {
    setActivePinia(createPinia())
    vi.clearAllMocks()
  })

  it('fetchContacts updates state', async () => {
    contactService.getAll.mockResolvedValue({
      data: {
        data: [{ id: 1, name: 'John' }],
        total: 1,
        total_pages: 1,
      },
    })

    const store = useContactStore()
    await store.fetchContacts()

    expect(store.contacts).toHaveLength(1)
    expect(store.total).toBe(1)
    expect(store.isLoading).toBe(false)
  })

  it('createContact prepends new contact', async () => {
    contactService.create.mockResolvedValue({
      data: { data: { id: 2, name: 'Jane' } },
    })

    const store = useContactStore()
    store.total = 1
    await store.createContact({ name: 'Jane', phone_number: '+14155552672' })

    expect(store.contacts[0].name).toBe('Jane')
    expect(store.total).toBe(2)
  })

  it('deleteContact removes contact and decrements total', async () => {
    contactService.delete.mockResolvedValue({})
    const store = useContactStore()
    store.contacts = [{ id: 1, name: 'John' }]
    store.total = 1

    await store.deleteContact(1)

    expect(store.contacts).toHaveLength(0)
    expect(store.total).toBe(0)
  })

  it('sets error when fetch fails', async () => {
    contactService.getAll.mockRejectedValue({
      response: { data: { detail: 'Server error' } },
    })

    const store = useContactStore()

    await expect(store.fetchContacts()).rejects.toBeTruthy()
    expect(store.error).toBe('Server error')
  })
})
