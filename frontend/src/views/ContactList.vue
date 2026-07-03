<template>
  <div>
    <div class="mb-6 flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
      <div>
        <h1 class="text-2xl font-bold text-gray-900">
          Contacts
        </h1>
        <p class="mt-1 text-sm text-gray-500">
          Manage your phonebook contacts
        </p>
      </div>
      <router-link
        to="/add"
        class="btn-primary inline-flex items-center"
      >
        <PlusIcon class="-ml-1 mr-2 h-5 w-5" />
        Add Contact
      </router-link>
    </div>

    <div class="mb-6">
      <SearchBar
        v-model="searchQuery"
        placeholder="Search by name or phone number..."
      />
    </div>

    <div
      v-if="contactStore.error && !contactStore.isLoading"
      class="mb-6 rounded-md bg-red-50 p-4 border border-red-200"
      role="alert"
    >
      <p class="text-sm text-red-700">
        {{ contactStore.error }}
      </p>
      <button
        type="button"
        class="mt-2 text-sm font-medium text-red-700 hover:text-red-800 underline"
        @click="retryFetch"
      >
        Try again
      </button>
    </div>

    <LoadingSpinner v-if="contactStore.isLoading && !contacts.length" />

    <div
      v-else-if="contacts.length"
      class="space-y-4"
    >
      <div class="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        <ContactCard
          v-for="contact in contacts"
          :key="contact.id"
          :contact="contact"
          @delete="confirmDelete"
        />
      </div>

      <Pagination
        v-if="totalPages > 1"
        :current-page="currentPage"
        :total-pages="totalPages"
        :total="total"
        :per-page="perPage"
        @change-page="changePage"
      />
    </div>

    <EmptyState
      v-else-if="!contactStore.isLoading && searchQuery"
      title="No contacts found"
      :description="`No contacts match your search for '${searchQuery}'. Try a different search term.`"
    >
      <template #icon>
        <MagnifyingGlassIcon class="h-24 w-24" />
      </template>
    </EmptyState>

    <EmptyState
      v-else-if="!contactStore.isLoading && !contactStore.error"
      title="No contacts yet"
      description="Get started by adding your first contact to the phonebook."
    >
      <template #action>
        <router-link
          to="/add"
          class="btn-primary inline-flex items-center"
        >
          <PlusIcon class="-ml-1 mr-2 h-5 w-5" />
          Add Contact
        </router-link>
      </template>
    </EmptyState>

    <ConfirmModal
      :is-open="showDeleteModal"
      title="Delete Contact"
      :message="`Are you sure you want to delete ${contactToDelete?.name}? This action cannot be undone.`"
      confirm-label="Delete"
      :is-loading="isDeleting"
      @confirm="handleDelete"
      @cancel="showDeleteModal = false"
    />
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted } from 'vue'
import { PlusIcon, MagnifyingGlassIcon } from '@heroicons/vue/24/outline'
import { useContactStore } from '@/stores/contact'
import { useToastStore } from '@/stores/toast'

import ContactCard from '@/components/ContactCard.vue'
import SearchBar from '@/components/SearchBar.vue'
import Pagination from '@/components/Pagination.vue'
import LoadingSpinner from '@/components/LoadingSpinner.vue'
import EmptyState from '@/components/EmptyState.vue'
import ConfirmModal from '@/components/ConfirmModal.vue'

const contactStore = useContactStore()
const toastStore = useToastStore()

const searchQuery = ref('')
const currentPage = ref(1)
const perPage = ref(10)
const showDeleteModal = ref(false)
const contactToDelete = ref(null)
const isDeleting = ref(false)

const contacts = computed(() => contactStore.contacts)
const total = computed(() => contactStore.total)
const totalPages = computed(() => contactStore.totalPages)

let searchTimeout = null

watch(searchQuery, () => {
  clearTimeout(searchTimeout)
  searchTimeout = setTimeout(() => {
    currentPage.value = 1
    fetchContacts()
  }, 300)
})

watch(currentPage, () => {
  fetchContacts()
})

onMounted(() => {
  fetchContacts()
})

async function fetchContacts() {
  contactStore.clearError()
  try {
    await contactStore.fetchContacts({
      q: searchQuery.value || undefined,
      page: currentPage.value,
      per_page: perPage.value,
    })
  } catch {
    toastStore.error('Error', contactStore.error || 'Failed to load contacts.')
  }
}

function retryFetch() {
  fetchContacts()
}

function changePage(page) {
  currentPage.value = page
}

function confirmDelete(contactId) {
  contactToDelete.value = contacts.value.find(c => c.id === contactId)
  showDeleteModal.value = true
}

async function handleDelete() {
  if (!contactToDelete.value) return

  isDeleting.value = true
  try {
    await contactStore.deleteContact(contactToDelete.value.id)
    toastStore.success('Contact deleted', `${contactToDelete.value.name} has been removed.`)
    showDeleteModal.value = false
    contactToDelete.value = null

    if (contacts.value.length === 0 && currentPage.value > 1) {
      currentPage.value--
    } else {
      fetchContacts()
    }
  } catch {
    toastStore.error('Error', 'Failed to delete contact. Please try again.')
  } finally {
    isDeleting.value = false
  }
}
</script>
