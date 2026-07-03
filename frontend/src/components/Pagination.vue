<template>
  <div class="pagination-wrapper">
    <!-- Summary row ─────────────────────────────────────────────────────── -->
    <p class="pagination-summary">
      <template v-if="total === 0">
        No contacts found
      </template>
      <template v-else>
        Showing
        <span class="font-semibold text-gray-900">{{ startItem }}</span>
        –
        <span class="font-semibold text-gray-900">{{ endItem }}</span>
        of
        <span class="font-semibold text-gray-900">{{ total.toLocaleString() }}</span>
        {{ total === 1 ? 'contact' : 'contacts' }}
      </template>
    </p>

    <!-- Controls row ────────────────────────────────────────────────────── -->
    <nav
      class="pagination-nav"
      aria-label="Pagination"
    >
      <!-- Previous -------------------------------------------------------- -->
      <button
        class="page-btn page-btn--arrow"
        :class="{ 'page-btn--disabled': currentPage <= 1 }"
        :disabled="currentPage <= 1"
        aria-label="Go to previous page"
        @click="emit('change-page', currentPage - 1)"
      >
        <ChevronLeftIcon class="h-4 w-4" />
        <span class="hidden sm:inline ml-1">Prev</span>
      </button>

      <!-- Page numbers ----------------------------------------------------- -->
      <template
        v-for="(item, idx) in pageItems"
        :key="idx"
      >
        <!-- Ellipsis -->
        <span
          v-if="item === '…'"
          class="page-btn page-btn--ellipsis"
          aria-hidden="true"
        >…</span>

        <!-- Number -->
        <button
          v-else
          class="page-btn"
          :class="{ 'page-btn--active': item === currentPage }"
          :aria-current="item === currentPage ? 'page' : undefined"
          :aria-label="`Page ${item}`"
          @click="emit('change-page', item)"
        >
          {{ item }}
        </button>
      </template>

      <!-- Next ------------------------------------------------------------- -->
      <button
        class="page-btn page-btn--arrow"
        :class="{ 'page-btn--disabled': currentPage >= totalPages }"
        :disabled="currentPage >= totalPages"
        aria-label="Go to next page"
        @click="emit('change-page', currentPage + 1)"
      >
        <span class="hidden sm:inline mr-1">Next</span>
        <ChevronRightIcon class="h-4 w-4" />
      </button>
    </nav>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { ChevronLeftIcon, ChevronRightIcon } from '@heroicons/vue/20/solid'

const props = defineProps({
  currentPage: {
    type: Number,
    required: true,
  },
  totalPages: {
    type: Number,
    required: true,
  },
  total: {
    type: Number,
    required: true,
  },
  perPage: {
    type: Number,
    default: 10,
  },
})

const emit = defineEmits(['change-page'])

// ── Derived display values ─────────────────────────────────────────────────

const startItem = computed(() => {
  if (props.total === 0) return 0
  return (props.currentPage - 1) * props.perPage + 1
})

const endItem = computed(() =>
  Math.min(props.currentPage * props.perPage, props.total),
)

/**
 * Build the array of page items to render.
 * Items are either numbers or the string '…' (ellipsis sentinel).
 *
 * Strategy (7-slot window):
 *   1  …  [n-1]  [n]  [n+1]  …  last
 * Always show first & last; show up to 3 pages around currentPage.
 */
const pageItems = computed(() => {
  const total = props.totalPages
  if (total <= 1) return []

  const current = props.currentPage
  const SIBLINGS = 1 // pages shown on each side of current
  const items = []

  // Small total — just show all pages
  if (total <= 7) {
    for (let i = 1; i <= total; i++) items.push(i)
    return items
  }

  const leftSibling = Math.max(current - SIBLINGS, 2)
  const rightSibling = Math.min(current + SIBLINGS, total - 1)

  const showLeftDots = leftSibling > 2
  const showRightDots = rightSibling < total - 1

  items.push(1)

  if (showLeftDots) items.push('…')

  for (let i = leftSibling; i <= rightSibling; i++) items.push(i)

  if (showRightDots) items.push('…')

  items.push(total)

  return items
})
</script>

<style scoped>
/* ── Wrapper ────────────────────────────────────────────────────────────── */
.pagination-wrapper {
  @apply flex flex-col items-center gap-3 border-t border-gray-200 bg-white px-4 py-4 sm:flex-row sm:items-center sm:justify-between sm:px-6;
}

/* ── Summary text ────────────────────────────────────────────────────────── */
.pagination-summary {
  @apply text-sm text-gray-600 text-center sm:text-left shrink-0;
}

/* ── Nav container ───────────────────────────────────────────────────────── */
.pagination-nav {
  @apply flex items-center gap-1;
}

/* ── Base page button ────────────────────────────────────────────────────── */
.page-btn {
  @apply relative inline-flex items-center justify-center min-w-[2.25rem] h-9 px-2
         rounded-md text-sm font-medium
         text-gray-700 bg-white
         ring-1 ring-inset ring-gray-300
         hover:bg-indigo-50 hover:text-indigo-600 hover:ring-indigo-300
         focus:outline-none focus-visible:ring-2 focus-visible:ring-indigo-500 focus-visible:ring-offset-1
         transition-all duration-150 select-none;
}

/* ── Active (current) page ───────────────────────────────────────────────── */
.page-btn--active {
  @apply bg-indigo-600 text-white ring-indigo-600
         hover:bg-indigo-700 hover:text-white hover:ring-indigo-700;
}

/* ── Arrow (Prev / Next) ─────────────────────────────────────────────────── */
.page-btn--arrow {
  @apply px-3 font-medium;
}

/* ── Disabled state ──────────────────────────────────────────────────────── */
.page-btn--disabled,
.page-btn:disabled {
  @apply opacity-40 cursor-not-allowed pointer-events-none;
}

/* ── Ellipsis (non-interactive) ──────────────────────────────────────────── */
.page-btn--ellipsis {
  @apply text-gray-400 ring-0 shadow-none cursor-default
         hover:bg-transparent hover:text-gray-400 hover:ring-0
         pointer-events-none;
}
</style>