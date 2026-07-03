import { ref, computed } from 'vue'
import { defineStore } from 'pinia'
import { contactService } from '@/services/contact'

export const useContactStore = defineStore('contact', () => {
  // ── Contact list state ────────────────────────────────────────────────────
  const contacts = ref([])
  const currentContact = ref(null)

  // ── Pagination state ──────────────────────────────────────────────────────
  const total = ref(0)
  const totalPages = ref(0)
  const currentPage = ref(1)
  const perPage = ref(10)
  const searchQuery = ref('')

  // ── UI state ──────────────────────────────────────────────────────────────
  const isLoading = ref(false)
  const error = ref(null)

  // ── Computed ──────────────────────────────────────────────────────────────
  const hasContacts = computed(() => contacts.value.length > 0)

  // ── Actions ───────────────────────────────────────────────────────────────

  /**
   * Primary fetch — always uses the current store pagination + search state.
   * Accepts an optional `params` override for one-off overrides.
   */
  async function fetchContacts(params = {}) {
    isLoading.value = true
    error.value = null

    try {
      const response = await contactService.getAll({
        page: currentPage.value,
        limit: perPage.value,
        search: searchQuery.value || undefined,
        ...params,
      })

      // New API shape: { items, page, limit, total, total_pages }
      const data = response.data
      contacts.value = data.items ?? data.data ?? []
      total.value = data.total ?? 0
      totalPages.value = data.total_pages ?? 0

      return data
    } catch (err) {
      error.value = err.response?.data?.detail || err.message || 'Failed to fetch contacts'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  /** Navigate to a specific page (preserves current search). */
  function goToPage(page) {
    if (page < 1 || page > totalPages.value) return
    currentPage.value = page
  }

  /** Update the search query and reset to page 1. */
  function setSearch(query) {
    searchQuery.value = query
    currentPage.value = 1
  }

  // ── Single-contact actions ─────────────────────────────────────────────────

  async function fetchContact(id) {
    isLoading.value = true
    error.value = null

    try {
      const response = await contactService.getById(id)
      currentContact.value = response.data.data
      return response.data.data
    } catch (err) {
      error.value = err.response?.data?.detail || err.message || 'Failed to fetch contact'
      currentContact.value = null
      throw err
    } finally {
      isLoading.value = false
    }
  }

  async function createContact(data) {
    isLoading.value = true
    error.value = null

    try {
      const response = await contactService.create(data)
      return response.data
    } catch (err) {
      error.value = err.response?.data?.detail || err.message || 'Failed to create contact'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  async function updateContact(id, data) {
    isLoading.value = true
    error.value = null

    try {
      const response = await contactService.update(id, data)
      const index = contacts.value.findIndex(c => c.id === id)
      if (index !== -1) {
        contacts.value[index] = response.data.data
      }
      if (currentContact.value?.id === id) {
        currentContact.value = response.data.data
      }
      return response.data
    } catch (err) {
      error.value = err.response?.data?.detail || err.message || 'Failed to update contact'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  async function deleteContact(id) {
    isLoading.value = true
    error.value = null

    try {
      await contactService.delete(id)
      contacts.value = contacts.value.filter(c => c.id !== id)
      total.value = Math.max(0, total.value - 1)

      if (currentContact.value?.id === id) {
        currentContact.value = null
      }

      // If the current page is now empty (and it isn't page 1), go back one page
      if (contacts.value.length === 0 && currentPage.value > 1) {
        currentPage.value--
      }

      // Re-sync with server to get accurate count + new page content
      await fetchContacts()
    } catch (err) {
      error.value = err.response?.data?.detail || err.message || 'Failed to delete contact'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  function clearCurrentContact() {
    currentContact.value = null
  }

  function clearError() {
    error.value = null
  }

  return {
    // state
    contacts,
    currentContact,
    total,
    totalPages,
    currentPage,
    perPage,
    searchQuery,
    isLoading,
    error,
    // computed
    hasContacts,
    // actions
    fetchContacts,
    goToPage,
    setSearch,
    fetchContact,
    createContact,
    updateContact,
    deleteContact,
    clearCurrentContact,
    clearError,
  }
})
