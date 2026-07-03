import { ref, computed } from 'vue'
import { contactService } from '@/services/contact'

export function useContacts() {
  const contacts = ref([])
  const total = ref(0)
  const totalPages = ref(0)
  const currentPage = ref(1)
  const perPage = ref(10)
  const isLoading = ref(false)
  const error = ref(null)

  const hasContacts = computed(() => contacts.value.length > 0)
  const hasError = computed(() => error.value !== null)

  async function fetchContacts(params = {}) {
    isLoading.value = true
    error.value = null

    try {
      const response = await contactService.getAll({
        page: currentPage.value,
        per_page: perPage.value,
        ...params,
      })

      contacts.value = response.data.data
      total.value = response.data.total
      totalPages.value = response.data.total_pages
    } catch (err) {
      error.value = err.response?.data?.detail || 'Failed to fetch contacts'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  async function fetchContact(id) {
    isLoading.value = true
    error.value = null

    try {
      const response = await contactService.getById(id)
      return response.data.data
    } catch (err) {
      error.value = err.response?.data?.detail || 'Failed to fetch contact'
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
      error.value = err.response?.data?.detail || 'Failed to create contact'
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
      return response.data
    } catch (err) {
      error.value = err.response?.data?.detail || 'Failed to update contact'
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
      total.value--
    } catch (err) {
      error.value = err.response?.data?.detail || 'Failed to delete contact'
      throw err
    } finally {
      isLoading.value = false
    }
  }

  function setPage(page) {
    currentPage.value = page
  }

  function setPerPage(limit) {
    perPage.value = limit
    currentPage.value = 1
  }

  function clearError() {
    error.value = null
  }

  return {
    contacts,
    total,
    totalPages,
    currentPage,
    perPage,
    isLoading,
    error,
    hasContacts,
    hasError,
    fetchContacts,
    fetchContact,
    createContact,
    updateContact,
    deleteContact,
    setPage,
    setPerPage,
    clearError,
  }
}