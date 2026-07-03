<template>
  <div class="min-h-[60vh] flex items-center justify-center px-4">
    <div class="text-center max-w-md">
      <p class="text-6xl font-bold text-indigo-600">
        404
      </p>
      <h1 class="mt-4 text-2xl font-bold text-gray-900">
        Page not found
      </h1>
      <p class="mt-2 text-sm text-gray-500">
        The page you're looking for doesn't exist or has been moved.
      </p>
      <router-link
        to="/"
        class="btn-primary mt-8 inline-flex items-center"
      >
        <ArrowLeftIcon class="-ml-1 mr-2 h-5 w-5" />
        Back to Contacts
      </router-link>
    </div>
  </div>
</template>

<script setup>
import { ArrowLeftIcon } from '@heroicons/vue/24/outline'
</script>
