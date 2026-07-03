<template>
  <div class="text-center py-16 px-4">
    <div class="mx-auto flex items-center justify-center text-gray-300 mb-4">
      <slot name="icon">
        <UserGroupIcon class="h-24 w-24" />
      </slot>
    </div>
    <h3 class="text-lg font-medium text-gray-900">
      {{ title }}
    </h3>
    <p
      v-if="description"
      class="mt-2 text-sm text-gray-500 max-w-md mx-auto"
    >
      {{ description }}
    </p>
    <div
      v-if="$slots.action"
      class="mt-6"
    >
      <slot name="action" />
    </div>
  </div>
</template>

<script setup>
import { UserGroupIcon } from '@heroicons/vue/24/outline'

defineProps({
  title: {
    type: String,
    required: true,
  },
  description: {
    type: String,
    default: '',
  },
})
</script>
