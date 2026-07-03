import { ref } from 'vue'
import { defineStore } from 'pinia'

let nextId = 0

export const useToastStore = defineStore('toast', () => {
  const toasts = ref([])

  function addToast(type, title, message, duration = 5000) {
    const id = nextId++
    toasts.value.push({ id, type, title, message })

    if (duration > 0) {
      setTimeout(() => removeToast(id), duration)
    }
  }

  function success(title, message) {
    addToast('success', title, message)
  }

  function error(title, message) {
    addToast('error', title, message)
  }

  function info(title, message) {
    addToast('info', title, message)
  }

  function removeToast(id) {
    toasts.value = toasts.value.filter(toast => toast.id !== id)
  }

  function clearAll() {
    toasts.value = []
  }

  return {
    toasts,
    success,
    error,
    info,
    removeToast,
    clearAll,
  }
})
