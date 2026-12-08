import { ref, computed } from 'vue'

const STORAGE_KEY = 'app-sidebar-collapsed'
// Below this width the sidebar is an icons-only rail by default and
// expanding it opens an overlay instead of pushing content.
const COMPACT_QUERY = '(max-width: 1279px)'

const readStoredPreference = () => {
  try {
    return localStorage.getItem(STORAGE_KEY) === 'true'
  } catch {
    return false
  }
}

const mediaQuery = typeof window !== 'undefined' && window.matchMedia
  ? window.matchMedia(COMPACT_QUERY)
  : null

// Shared state (module singleton, same pattern as useFilters)
const userCollapsed = ref(readStoredPreference()) // desktop preference only
const isCompactViewport = ref(mediaQuery ? mediaQuery.matches : false)
const isOverlayOpen = ref(false) // temporary expand on compact screens

// Listen once for the lifetime of the app. The sidebar is always mounted,
// so there is nothing to clean up. Leaving compact mode closes any overlay.
if (mediaQuery) {
  mediaQuery.addEventListener('change', (event) => {
    isCompactViewport.value = event.matches
    isOverlayOpen.value = false
  })
}

export function useSidebar() {
  const isIconsOnly = computed(() =>
    isCompactViewport.value ? !isOverlayOpen.value : userCollapsed.value
  )

  const isOverlay = computed(() => isCompactViewport.value && isOverlayOpen.value)

  // On compact screens the toggle only opens/closes the overlay, so it never
  // overwrites the saved desktop preference.
  const toggle = () => {
    if (isCompactViewport.value) {
      isOverlayOpen.value = !isOverlayOpen.value
      return
    }
    userCollapsed.value = !userCollapsed.value
    try {
      localStorage.setItem(STORAGE_KEY, String(userCollapsed.value))
    } catch (err) {
      console.warn('Could not persist sidebar preference:', err)
    }
  }

  const closeOverlay = () => {
    isOverlayOpen.value = false
  }

  return {
    isIconsOnly,
    isOverlay,
    isCompactViewport,
    toggle,
    closeOverlay
  }
}
