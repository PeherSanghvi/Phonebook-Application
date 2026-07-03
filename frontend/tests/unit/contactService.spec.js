import { describe, it, expect, vi } from 'vitest'

const mockGet = vi.fn()
const mockPost = vi.fn()
const mockPut = vi.fn()
const mockDelete = vi.fn()

vi.mock('axios', () => ({
  default: {
    create: vi.fn(() => ({
      get: mockGet,
      post: mockPost,
      put: mockPut,
      delete: mockDelete,
      interceptors: {
        response: {
          use: vi.fn(),
        },
      },
    })),
  },
}))

describe('contactService', () => {
  it('getAll calls GET /contacts with params', async () => {
    mockGet.mockResolvedValue({ data: { data: [] } })
    const { contactService } = await import('@/services/contact')

    await contactService.getAll({ page: 1, per_page: 10 })
    expect(mockGet).toHaveBeenCalledWith('/contacts', { params: { page: 1, per_page: 10 } })
  })

  it('create calls POST /contacts', async () => {
    mockPost.mockResolvedValue({ data: { data: {} } })
    const { contactService } = await import('@/services/contact')
    const payload = { name: 'John', phone_number: '+14155552671' }

    await contactService.create(payload)
    expect(mockPost).toHaveBeenCalledWith('/contacts', payload)
  })

  it('search calls GET /contacts with query param', async () => {
    mockGet.mockResolvedValue({ data: { data: [] } })
    const { contactService } = await import('@/services/contact')

    await contactService.search('john', { page: 1 })
    expect(mockGet).toHaveBeenCalledWith('/contacts', { params: { q: 'john', page: 1 } })
  })
})
