import { describe, it, expect, vi, beforeEach } from 'vitest'
import { useContacts } from '@/composables/useContacts'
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

describe('useContacts', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('fetchContacts loads contacts and pagination data', async () => {
    contactService.getAll.mockResolvedValue({
      data: {
        data: [{ id: 1, name: 'John' }],
        total: 1,
        total_pages: 1,
      },
    })

    const { contacts, total, totalPages, fetchContacts } = useContacts()
    await fetchContacts()

    expect(contacts.value).toHaveLength(1)
    expect(total.value).toBe(1)
    expect(totalPages.value).toBe(1)
  })

  it('deleteContact removes contact from local list', async () => {
    contactService.delete.mockResolvedValue({})
    contactService.getAll.mockResolvedValue({
      data: {
        data: [{ id: 1, name: 'John' }, { id: 2, name: 'Jane' }],
        total: 2,
        total_pages: 1,
      },
    })

    const { contacts, total, fetchContacts, deleteContact } = useContacts()
    await fetchContacts()
    await deleteContact(1)

    expect(contacts.value).toHaveLength(1)
    expect(total.value).toBe(1)
  })

  it('setPage and setPerPage update pagination state', () => {
    const { currentPage, perPage, setPage, setPerPage } = useContacts()

    setPage(3)
    expect(currentPage.value).toBe(3)

    setPerPage(25)
    expect(perPage.value).toBe(25)
    expect(currentPage.value).toBe(1)
  })
})
