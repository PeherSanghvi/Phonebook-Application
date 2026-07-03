<template>
  <div class="flex items-center justify-center py-12">
    <div class="relative">
      <div class="h-12 w-12 rounded-full border-4 border-indigo-200" />
      <div class="absolute top-0 left-0 h-12 w-12 rounded-full border-4 border-indigo-600 border-t-transparent animate-spin" />
    </div>
    <p
      v-if="message"
      class="ml-4 text-sm text-gray-600"
    >
      {{ message }}
    </p>
  </div>
</template>

<script setup>
defineProps({
  message: {
    type: String,
    default: 'Loading...',
  },
})
</script>