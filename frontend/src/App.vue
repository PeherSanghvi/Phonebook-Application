<template>
  <div class="min-h-screen bg-gray-50">
    <nav class="bg-white shadow-sm border-b border-gray-200">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex justify-between h-16">
          <div class="flex items-center">
            <router-link
              to="/"
              class="flex items-center gap-2"
            >
              <PhoneIcon class="h-8 w-8 text-indigo-600" />
              <span class="text-xl font-bold text-gray-900">Phonebook</span>
            </router-link>
          </div>
          <div class="flex items-center gap-4">
            <router-link
              to="/"
              class="text-gray-600 hover:text-indigo-600 px-3 py-2 rounded-md text-sm font-medium transition-colors"
              :class="{ 'text-indigo-600 bg-indigo-50': $route.path === '/' }"
            >
              Contacts
            </router-link>
            <router-link
              to="/add"
              class="bg-indigo-600 text-white hover:bg-indigo-700 px-4 py-2 rounded-md text-sm font-medium transition-colors"
            >
              Add Contact
            </router-link>
          </div>
        </div>
      </div>
    </nav>

    <main class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
      <router-view v-slot="{ Component }">
        <transition
          name="fade"
          mode="out-in"
        >
          <component :is="Component" />
        </transition>
      </router-view>
    </main>

    <ToastNotification />

    <footer class="bg-white border-t border-gray-200 mt-auto">
      <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
        <p class="text-center text-sm text-gray-500">
          Phonebook v{{ version }} — Built with Vue 3 & FastAPI
        </p>
      </div>
    </footer>
  </div>
</template>

<script setup>
import { PhoneIcon } from '@heroicons/vue/24/outline'
import ToastNotification from '@/components/ToastNotification.vue'

const version = import.meta.env.VITE_APP_VERSION || '1.0.0'
</script>

<style scoped>
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>