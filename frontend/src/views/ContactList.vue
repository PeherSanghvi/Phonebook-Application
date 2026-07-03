<template>
  <div>
    <!-- Header ──────────────────────────────────────────────────────────── -->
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

    <!-- Search bar ──────────────────────────────────────────────────────── -->
    <div class="mb-6">
      <SearchBar
        v-model="localSearch"
        placeholder="Search by name or phone number…"
      />
    </div>

    <!-- Error banner ────────────────────────────────────────────────────── -->
    <div
      v-if="store.error && !store.isLoading"
      class="mb-6 rounded-md bg-red-50 p-4 border border-red-200"
      role="alert"
    >
      <p class="text-sm text-red-700">
        {{ store.error }}
      </p>
      <button
        type="button"
        class="mt-2 text-sm font-medium text-red-700 hover:text-red-800 underline"
        @click="store.fetchContacts()"
      >
        Try again
      </button>
    </div>

    <!-- Loading skeleton (first load) ───────────────────────────────────── -->
    <LoadingSpinner v-if="store.isLoading && !store.hasContacts" />

    <!-- Contact grid + pagination ───────────────────────────────────────── -->
    <div
      v-else-if="store.hasContacts"
      class="space-y-0"
    >
      <!-- Subtle overlay while page-changing ────────────────────────────── -->
      <div
        class="relative"
        :class="{ 'opacity-60 pointer-events-none': store.isLoading }"
        style="transition: opacity 150ms ease"
      >
        <div class="grid gap-4 sm:grid-cols-2 lg:grid-cols-3 mb-2">
          <ContactCard
            v-for="contact in store.contacts"
            :key="contact.id"
            :contact="contact"
            @delete="confirmDelete"
          />
        </div>
      </div>

      <!-- Pagination ───────────────────────────────────────────────────── -->
      <Pagination
        :current-page="store.currentPage"
        :total-pages="store.totalPages"
        :total="store.total"
        :per-page="store.perPage"
        @change-page="onChangePage"
      />
    </div>

    <!-- Empty – no search results ─────────────────────────────────────── -->
    <EmptyState
      v-else-if="!store.isLoading && localSearch"
      title="No contacts found"
      :description="`No contacts match '${localSearch}'. Try a different search term.`"
    >
      <template #icon>
        <MagnifyingGlassIcon class="h-24 w-24" />
      </template>
    </EmptyState>

    <!-- Empty – phonebook is empty ─────────────────────────────────────── -->
    <EmptyState
      v-else-if="!store.isLoading && !store.error"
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

    <!-- Delete confirm modal ────────────────────────────────────────────── -->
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
import { ref, watch, onMounted } from 'vue'
import { PlusIcon, MagnifyingGlassIcon } from '@heroicons/vue/24/outline'
import { useContactStore } from '@/stores/contact'
import { useToastStore } from '@/stores/toast'

import ContactCard from '@/components/ContactCard.vue'
import SearchBar from '@/components/SearchBar.vue'
import Pagination from '@/components/Pagination.vue'
import LoadingSpinner from '@/components/LoadingSpinner.vue'
import EmptyState from '@/components/EmptyState.vue'
import ConfirmModal from '@/components/ConfirmModal.vue'

const store = useContactStore()
const toastStore = useToastStore()

// ── Local UI state ────────────────────────────────────────────────────────
const localSearch = ref(store.searchQuery)  // mirrors store.searchQuery
const showDeleteModal = ref(false)
const contactToDelete = ref(null)
const isDeleting = ref(false)

// ── Debounced search ──────────────────────────────────────────────────────
let searchTimer = null

watch(localSearch, (query) => {
  clearTimeout(searchTimer)
  searchTimer = setTimeout(async () => {
    store.setSearch(query)
    try {
      await store.fetchContacts()
    } catch {
      toastStore.error('Error', store.error || 'Failed to search contacts.')
    }
  }, 300)
})

// ── Fetch on mount ────────────────────────────────────────────────────────
onMounted(async () => {
  store.clearError()
  try {
    await store.fetchContacts()
  } catch {
    toastStore.error('Error', store.error || 'Failed to load contacts.')
  }
})

// ── Page navigation ───────────────────────────────────────────────────────
async function onChangePage(page) {
  store.goToPage(page)
  window.scrollTo({ top: 0, behavior: 'smooth' })
  try {
    await store.fetchContacts()
  } catch {
    toastStore.error('Error', store.error || 'Failed to load page.')
  }
}

// ── Delete flow ───────────────────────────────────────────────────────────
function confirmDelete(contactId) {
  contactToDelete.value = store.contacts.find(c => c.id === contactId)
  showDeleteModal.value = true
}

async function handleDelete() {
  if (!contactToDelete.value) return

  isDeleting.value = true
  try {
    await store.deleteContact(contactToDelete.value.id)
    toastStore.success('Contact deleted', `${contactToDelete.value.name} has been removed.`)
    showDeleteModal.value = false
    contactToDelete.value = null
  } catch {
    toastStore.error('Error', 'Failed to delete contact. Please try again.')
  } finally {
    isDeleting.value = false
  }
}
</script>
