<template>
  <div class="card hover:shadow-md transition-shadow">
    <div class="card-body">
      <div class="flex items-start justify-between">
        <div class="flex items-center gap-3">
          <div class="h-10 w-10 rounded-full bg-indigo-100 flex items-center justify-center flex-shrink-0">
            <UserIcon class="h-5 w-5 text-indigo-600" />
          </div>
          <div class="min-w-0">
            <h3 class="text-sm font-semibold text-gray-900 text-ellipsis">
              {{ contact.name }}
            </h3>
            <p class="text-xs text-gray-500 mt-0.5">
              {{ formatDate(contact.created_at) }}
            </p>
          </div>
        </div>
        <div class="flex items-center gap-1">
          <router-link
            :to="`/edit/${contact.id}`"
            class="p-1.5 text-gray-400 hover:text-indigo-600 hover:bg-indigo-50 rounded-md transition-colors"
            title="Edit"
          >
            <PencilIcon class="h-4 w-4" />
          </router-link>
          <button
            class="p-1.5 text-gray-400 hover:text-red-600 hover:bg-red-50 rounded-md transition-colors"
            title="Delete"
            @click="$emit('delete', contact.id)"
          >
            <TrashIcon class="h-4 w-4" />
          </button>
        </div>
      </div>

      <div class="mt-4 space-y-2">
        <div class="flex items-center gap-2 text-sm text-gray-600">
          <PhoneIcon class="h-4 w-4 text-gray-400 flex-shrink-0" />
          <a
            :href="`tel:${contact.phone_number}`"
            class="hover:text-indigo-600 transition-colors"
          >
            {{ contact.phone_number }}
          </a>
        </div>

        <div
          v-if="contact.email"
          class="flex items-center gap-2 text-sm text-gray-600"
        >
          <EnvelopeIcon class="h-4 w-4 text-gray-400 flex-shrink-0" />
          <a
            :href="`mailto:${contact.email}`"
            class="hover:text-indigo-600 transition-colors text-ellipsis"
          >
            {{ contact.email }}
          </a>
        </div>

        <div
          v-if="contact.address"
          class="flex items-start gap-2 text-sm text-gray-600"
        >
          <MapPinIcon class="h-4 w-4 text-gray-400 flex-shrink-0 mt-0.5" />
          <span class="line-clamp-2">{{ contact.address }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import {
  UserIcon,
  PhoneIcon,
  EnvelopeIcon,
  MapPinIcon,
  PencilIcon,
  TrashIcon,
} from '@heroicons/vue/24/outline'

defineProps({
  contact: {
    type: Object,
    required: true,
  },
})

defineEmits(['delete'])

function formatDate(dateString) {
  if (!dateString) return ''
  const date = new Date(dateString)
  return date.toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
  })
}
</script>