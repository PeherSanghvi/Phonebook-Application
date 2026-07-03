<template>
  <form
    class="space-y-6"
    @submit.prevent="handleSubmit"
  >
    <div>
      <label
        for="name"
        class="block text-sm font-medium text-gray-700"
      >
        Name <span class="text-red-500">*</span>
      </label>
      <div class="mt-1">
        <input
          id="name"
          v-model="form.name"
          type="text"
          required
          maxlength="255"
          class="input-field"
          placeholder="Enter full name"
          :class="{ 'border-red-300 focus:border-red-500 focus:ring-red-500': errors.name }"
        >
      </div>
      <p
        v-if="errors.name"
        class="mt-1 text-sm text-red-600"
      >
        {{ errors.name }}
      </p>
    </div>

    <div>
      <label
        for="phone_number"
        class="block text-sm font-medium text-gray-700"
      >
        Phone Number <span class="text-red-500">*</span>
      </label>
      <div class="mt-1">
        <input
          id="phone_number"
          v-model="form.phone_number"
          type="text"
          required
          maxlength="20"
          class="input-field"
          placeholder="+1234567890"
          :class="{ 'border-red-300 focus:border-red-500 focus:ring-red-500': errors.phone_number }"
        >
      </div>
      <p class="mt-1 text-xs text-gray-500">
        Format: + followed by 5-19 digits (e.g., +1234567890)
      </p>
      <p
        v-if="errors.phone_number"
        class="mt-1 text-sm text-red-600"
      >
        {{ errors.phone_number }}
      </p>
    </div>

    <div>
      <label
        for="email"
        class="block text-sm font-medium text-gray-700"
      >
        Email
      </label>
      <div class="mt-1">
        <input
          id="email"
          v-model="form.email"
          type="email"
          maxlength="255"
          class="input-field"
          placeholder="john.doe@example.com"
          :class="{ 'border-red-300 focus:border-red-500 focus:ring-red-500': errors.email }"
        >
      </div>
      <p
        v-if="errors.email"
        class="mt-1 text-sm text-red-600"
      >
        {{ errors.email }}
      </p>
    </div>

    <div>
      <label
        for="address"
        class="block text-sm font-medium text-gray-700"
      >
        Address
      </label>
      <div class="mt-1">
        <textarea
          id="address"
          v-model="form.address"
          rows="3"
          maxlength="1000"
          class="input-field"
          placeholder="Enter physical address"
          :class="{ 'border-red-300 focus:border-red-500 focus:ring-red-500': errors.address }"
        />
      </div>
      <p
        v-if="errors.address"
        class="mt-1 text-sm text-red-600"
      >
        {{ errors.address }}
      </p>
    </div>

    <div class="flex items-center justify-end gap-3 pt-4 border-t border-gray-200">
      <router-link
        to="/"
        class="btn-secondary"
      >
        Cancel
      </router-link>
      <button
        type="submit"
        :disabled="isSubmitting"
        class="btn-primary inline-flex items-center"
      >
        <SpinnerIcon
          v-if="isSubmitting"
          class="animate-spin -ml-1 mr-2 h-4 w-4"
        />
        {{ submitLabel }}
      </button>
    </div>
  </form>
</template>

<script setup>
import { ref, reactive, watch } from 'vue'
import SpinnerIcon from '@/components/SpinnerIcon.vue'

const props = defineProps({
  initialData: {
    type: Object,
    default: () => ({}),
  },
  isSubmitting: {
    type: Boolean,
    default: false,
  },
  submitLabel: {
    type: String,
    default: 'Save',
  },
  serverErrors: {
    type: Object,
    default: () => ({}),
  },
})

const emit = defineEmits(['submit'])

const form = reactive({
  name: '',
  phone_number: '',
  email: '',
  address: '',
})

const errors = ref({})

watch(() => props.initialData, (newVal) => {
  if (newVal && Object.keys(newVal).length > 0) {
    form.name = newVal.name || ''
    form.phone_number = newVal.phone_number || ''
    form.email = newVal.email || ''
    form.address = newVal.address || ''
  }
}, { immediate: true })

watch(() => props.serverErrors, (newVal) => {
  if (newVal && Object.keys(newVal).length > 0) {
    errors.value = { ...newVal }
  }
})

function validate() {
  errors.value = {}

  if (!form.name || !form.name.trim()) {
    errors.value.name = 'Name is required'
  }

  if (!form.phone_number) {
    errors.value.phone_number = 'Phone number is required'
  } else if (!/^\+\d{5,19}$/.test(form.phone_number)) {
    errors.value.phone_number = 'Phone number must start with + followed by 5-19 digits'
  }

  if (form.email && form.email.trim()) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
    if (!emailRegex.test(form.email)) {
      errors.value.email = 'Please enter a valid email address'
    }
  }

  return Object.keys(errors.value).length === 0
}

function handleSubmit() {
  if (!validate()) return

  const payload = {
    name: form.name.trim(),
    phone_number: form.phone_number.trim(),
    email: form.email?.trim() || null,
    address: form.address?.trim() || null,
  }

  emit('submit', payload)
}
</script>