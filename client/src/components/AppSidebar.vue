<template>
  <aside
    :id="sidebarId"
    class="sidebar"
    :class="{ 'is-icons-only': isIconsOnly, 'is-overlay': isOverlay }"
  >
    <div class="sidebar-brand">
      <span v-if="isIconsOnly" class="brand-monogram" aria-hidden="true">C</span>
      <span :class="isIconsOnly ? 'sr-only' : 'brand-name'">{{ t('nav.companyName') }}</span>
    </div>

    <nav class="sidebar-nav" :aria-label="t('nav.mainNavigation')">
      <ul class="nav-list">
        <li v-for="item in navItems" :key="item.to">
          <router-link
            :to="item.to"
            class="nav-link"
            :active-class="item.exact ? 'router-link-active' : 'is-active'"
            exact-active-class="is-active"
            :title="isIconsOnly ? t(item.labelKey) : null"
          >
            <svg
              class="nav-icon"
              viewBox="0 0 24 24"
              fill="none"
              stroke="currentColor"
              stroke-width="1.75"
              stroke-linecap="round"
              stroke-linejoin="round"
              aria-hidden="true"
              focusable="false"
            >
              <path v-for="d in item.paths" :key="d" :d="d" />
            </svg>
            <span :class="isIconsOnly ? 'sr-only' : 'nav-label'">{{ t(item.labelKey) }}</span>
          </router-link>
        </li>
      </ul>
    </nav>

    <div class="sidebar-footer">
      <ProfileMenu
        placement="top-start"
        :compact="isIconsOnly"
        @show-profile-details="$emit('show-profile-details')"
        @show-tasks="$emit('show-tasks')"
      />
      <LanguageSwitcher placement="top-start" :compact="isIconsOnly" />
      <button
        type="button"
        class="collapse-toggle"
        :aria-expanded="String(!isIconsOnly)"
        :aria-controls="sidebarId"
        :aria-label="toggleLabel"
        :title="toggleLabel"
        @click="toggle"
      >
        <svg
          class="toggle-chevron"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="1.75"
          stroke-linecap="round"
          stroke-linejoin="round"
          aria-hidden="true"
          focusable="false"
        >
          <path d="M15 6l-6 6 6 6" />
        </svg>
      </button>
    </div>
  </aside>
</template>

<script>
import { computed } from 'vue'
import { useI18n } from '../composables/useI18n'
import { useSidebar } from '../composables/useSidebar'
import ProfileMenu from './ProfileMenu.vue'
import LanguageSwitcher from './LanguageSwitcher.vue'

const NAV_ITEMS = [
  {
    to: '/',
    labelKey: 'nav.overview',
    exact: true,
    paths: ['M4 4h7v7H4z', 'M13 4h7v4h-7z', 'M13 10h7v10h-7z', 'M4 13h7v7H4z']
  },
  {
    to: '/inventory',
    labelKey: 'nav.inventory',
    paths: ['M3 7.5L12 3l9 4.5v9L12 21l-9-4.5z', 'M3 7.5l9 4.5 9-4.5', 'M12 12v9']
  },
  {
    to: '/orders',
    labelKey: 'nav.orders',
    paths: ['M7 3h10l2 3v15H5V6z', 'M5 6h14', 'M9 11h6', 'M9 15h6']
  },
  {
    to: '/spending',
    labelKey: 'nav.finance',
    paths: ['M4 20h16', 'M7 16v-5', 'M12 16V7', 'M17 16v-8']
  },
  {
    to: '/demand',
    labelKey: 'nav.demandForecast',
    paths: ['M3 17l5-5 4 4 8-8', 'M15 8h5v5']
  },
  {
    to: '/reports',
    labelKey: 'nav.reports',
    paths: ['M14 3H6v18h12V7z', 'M14 3v4h4', 'M9 13h6', 'M9 17h4']
  }
]

export default {
  name: 'AppSidebar',
  components: { ProfileMenu, LanguageSwitcher },
  props: {
    sidebarId: { type: String, default: 'app-sidebar' }
  },
  emits: ['show-profile-details', 'show-tasks'],
  setup() {
    const { t } = useI18n()
    const { isIconsOnly, isOverlay, toggle } = useSidebar()

    const toggleLabel = computed(() =>
      isIconsOnly.value ? t('nav.expandSidebar') : t('nav.collapseSidebar')
    )

    return { t, navItems: NAV_ITEMS, isIconsOnly, isOverlay, toggle, toggleLabel }
  }
}
</script>

<style scoped>
.sidebar {
  position: sticky;
  top: 0;
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: var(--graphite-900);
  color: var(--graphite-400);
  z-index: var(--z-sidebar);
  width: 100%;
  transition: width var(--duration) var(--ease-out);
}

/* Overlay: expanded panel floats over content; grid column stays at rail width */
.sidebar.is-overlay {
  position: fixed;
  left: 0;
  top: 0;
  width: var(--sidebar-expanded);
  box-shadow: var(--shadow-overlay);
}

.sidebar-brand {
  display: flex;
  align-items: center;
  min-height: 64px;
  padding: var(--space-4) var(--space-6);
  border-bottom: 1px solid var(--graphite-800);
}

.brand-name {
  color: var(--surface);
  font-size: var(--text-base);
  font-weight: 600;
  letter-spacing: -0.01em;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.brand-monogram {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 32px;
  height: 32px;
  border-radius: var(--radius-control);
  background: var(--amber-500);
  color: var(--graphite-900);
  font-weight: 600;
  font-size: var(--text-base);
}

.sidebar-nav {
  flex: 1;
  min-height: 0;
  overflow-y: auto;
  padding: var(--space-4) 0;
}

.nav-list {
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
}

.nav-link {
  position: relative;
  display: flex;
  align-items: center;
  gap: var(--space-3);
  min-height: 40px;
  margin: 0 var(--space-3);
  padding: var(--space-2) var(--space-3);
  border-radius: var(--radius-control);
  color: var(--graphite-400);
  text-decoration: none;
  font-size: var(--text-sm);
  font-weight: 500;
  white-space: nowrap;
  transition: background var(--duration) var(--ease-out), color var(--duration) var(--ease-out);
}

.nav-link:hover {
  background: var(--graphite-800);
  color: var(--graphite-300);
}

.nav-link.is-active {
  background: var(--graphite-800);
  color: var(--surface);
}

/* Amber marker pinned to the sidebar's left edge */
.nav-link.is-active::before {
  content: '';
  position: absolute;
  left: calc(-1 * var(--space-3));
  top: 0;
  bottom: 0;
  width: 3px;
  background: var(--amber-500);
  border-radius: 0 var(--radius-sm) var(--radius-sm) 0;
}

.nav-icon {
  width: 20px;
  height: 20px;
  flex-shrink: 0;
}

.nav-label {
  overflow: hidden;
  text-overflow: ellipsis;
}

.sidebar-footer {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: var(--space-2);
  padding: var(--space-3);
  border-top: 1px solid var(--graphite-800);
}

/* Expanded: profile on its own row, language + toggle below */
.sidebar-footer > :first-child {
  flex: 1 1 100%;
  min-width: 0;
}

.sidebar-footer > :nth-child(2) {
  flex: 1;
  min-width: 0;
}

.collapse-toggle {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 40px;
  height: 40px;
  flex-shrink: 0;
  background: none;
  border: none;
  border-radius: var(--radius-control);
  color: var(--graphite-400);
  cursor: pointer;
  transition: background var(--duration) var(--ease-out), color var(--duration) var(--ease-out);
}

.collapse-toggle:hover {
  background: var(--graphite-800);
  color: var(--surface);
}

.toggle-chevron {
  width: 20px;
  height: 20px;
  transition: transform var(--duration) var(--ease-out);
}

.is-icons-only .toggle-chevron {
  transform: rotate(180deg);
}

/* Focus ring tuned for the dark background */
.nav-link:focus-visible,
.collapse-toggle:focus-visible,
.sidebar-footer :deep(.profile-button:focus-visible),
.sidebar-footer :deep(.language-button:focus-visible) {
  outline: none;
  box-shadow: 0 0 0 2px var(--graphite-900), 0 0 0 4px var(--amber-500);
}

/* Icons-only rail */
.is-icons-only .sidebar-brand {
  justify-content: center;
  padding: var(--space-4) 0;
}

.is-icons-only .nav-link {
  justify-content: center;
  width: 40px;
  height: 40px;
  padding: 0;
  margin: 0 auto;
}

.is-icons-only .nav-link.is-active::before {
  /* Rail is centred, so offset the marker to the sidebar edge */
  left: calc((40px - var(--sidebar-rail)) / 2);
}

.is-icons-only .sidebar-footer {
  flex-direction: column;
  flex-wrap: nowrap;
  padding: var(--space-3) 0;
}

.is-icons-only .sidebar-footer > :first-child,
.is-icons-only .sidebar-footer > :nth-child(2) {
  flex: none;
}

@media (max-width: 639px) {
  .is-icons-only .nav-link.is-active::before {
    left: calc((40px - var(--sidebar-rail-sm)) / 2);
  }
}
</style>
