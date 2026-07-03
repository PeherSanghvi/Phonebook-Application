import { ref, computed } from 'vue'
import { defineStore } from 'pinia'
import { contactService } from '@/services/contact'

export const useContactStore = defineStore('contact', () => {
  const contacts = ref([])
  const currentContact = ref(null)
  const total = ref(0)
  const totalPages = ref(0)
  const isLoading = ref(false)
  const error = ref(null)

  const hasContacts = computed(() => contacts.value.length > 0)

  async function fetchContacts(params = {}) {
    isLoading.value = true
    error.value = null

    try {
      const response = await contactService.getAll(params)
      contacts.value = response.data.data
      total.value = response.data.total
      totalPages.value = response.data.total_pages
      return response.data
    } catch (err) {
      error.value = err.response?.data?.detail || err.message || 'Failed to fetch contacts'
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
      contacts.value.unshift(response.data.data)
      total.value++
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
      total.value--
      if (currentContact.value?.id === id) {
        currentContact.value = null
      }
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
    contacts,
    currentContact,
    total,
    totalPages,
    isLoading,
    error,
    hasContacts,
    fetchContacts,
    fetchContact,
    createContact,
    updateContact,
    deleteContact,
    clearCurrentContact,
    clearError,
  }
})
