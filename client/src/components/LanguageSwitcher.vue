<template>
  <div class="language-switcher" :class="{ 'is-compact': compact }">
    <button
      type="button"
      class="language-button"
      :aria-expanded="String(isDropdownOpen)"
      :aria-label="compact ? localeName : null"
      :title="compact ? localeName : null"
      @click="toggleDropdown"
      @blur="handleBlur"
    >
      <svg
        v-if="!compact"
        width="20"
        height="20"
        viewBox="0 0 20 20"
        fill="none"
        class="globe-icon"
        aria-hidden="true"
      >
        <circle cx="10" cy="10" r="7.5" stroke="currentColor" stroke-width="1.5"/>
        <path d="M3 10H17" stroke="currentColor" stroke-width="1.5"/>
        <path d="M10 3C10 3 7.5 5.5 7.5 10C7.5 14.5 10 17 10 17" stroke="currentColor" stroke-width="1.5"/>
        <path d="M10 3C10 3 12.5 5.5 12.5 10C12.5 14.5 10 17 10 17" stroke="currentColor" stroke-width="1.5"/>
      </svg>
      <span v-if="compact" class="language-code" aria-hidden="true">{{ currentLocale.toUpperCase() }}</span>
      <template v-else>
        <span class="language-label">{{ localeName }}</span>
        <svg
          class="chevron"
          :class="{ 'chevron-open': isDropdownOpen }"
          width="16"
          height="16"
          viewBox="0 0 16 16"
          fill="none"
          aria-hidden="true"
        >
          <path d="M4 6L8 10L12 6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        </svg>
      </template>
    </button>

    <div v-if="isDropdownOpen" class="dropdown-menu" :class="`placement-${placement}`">
      <button
        v-for="locale in availableLocales"
        :key="locale"
        class="dropdown-item"
        :class="{ active: currentLocale === locale }"
        @mousedown.prevent="selectLanguage(locale)"
      >
        <span class="language-name">{{ getLanguageName(locale) }}</span>
        <svg
          v-if="currentLocale === locale"
          width="18"
          height="18"
          viewBox="0 0 18 18"
          fill="none"
          class="check-icon"
          aria-hidden="true"
        >
          <path d="M4 9L7.5 12.5L14 6" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
      </button>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useI18n } from '../composables/useI18n'

defineProps({
  placement: {
    type: String,
    default: 'bottom-end',
    validator: (value) => ['bottom-end', 'top-start'].includes(value)
  },
  compact: { type: Boolean, default: false }
})

const { currentLocale, setLocale, availableLocales, localeName } = useI18n()

const isDropdownOpen = ref(false)

const languageNames = {
  en: 'English',
  ja: '日本語'
}

const getLanguageName = (locale) => {
  return languageNames[locale] || locale
}

const toggleDropdown = () => {
  isDropdownOpen.value = !isDropdownOpen.value
}

const handleBlur = () => {
  // Delay to allow mousedown events on dropdown items to fire first
  setTimeout(() => {
    isDropdownOpen.value = false
  }, 200)
}

const selectLanguage = (locale) => {
  setLocale(locale)
  isDropdownOpen.value = false
}
</script>

<style scoped>
.language-switcher {
  position: relative;
}

.language-button {
  display: flex;
  align-items: center;
  gap: var(--space-2);
  width: 100%;
  min-height: 40px;
  padding: var(--space-2) var(--space-3);
  background: none;
  border: none;
  border-radius: var(--radius-control);
  cursor: pointer;
  font-family: inherit;
  font-size: var(--text-sm);
  color: var(--graphite-300);
  transition: background var(--duration) var(--ease-out), color var(--duration) var(--ease-out);
}

.language-button:hover {
  background: var(--graphite-800);
  color: var(--surface);
}

.is-compact .language-button {
  width: 40px;
  height: 40px;
  padding: 0;
  justify-content: center;
}

.globe-icon {
  color: var(--graphite-400);
  flex-shrink: 0;
}

.language-label {
  flex: 1;
  min-width: 0;
  text-align: left;
  font-weight: 500;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.language-code {
  font-size: var(--text-xs);
  font-weight: 600;
  letter-spacing: 0.04em;
}

.chevron {
  color: var(--graphite-400);
  transition: transform var(--duration) var(--ease-out);
  flex-shrink: 0;
}

.chevron-open {
  transform: rotate(180deg);
}

.dropdown-menu {
  position: absolute;
  min-width: 160px;
  padding: var(--space-1) 0;
  background: var(--surface);
  border: 1px solid var(--rule);
  border-radius: var(--radius-card);
  box-shadow: var(--shadow-overlay);
  z-index: var(--z-dropdown);
}

.placement-bottom-end {
  top: calc(100% + 8px);
  right: 0;
}

.placement-top-start {
  bottom: calc(100% + 8px);
  left: 0;
  top: auto;
  right: auto;
}

.dropdown-item {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: var(--space-3);
  padding: var(--space-3) var(--space-4);
  background: none;
  border: none;
  text-align: left;
  cursor: pointer;
  transition: background var(--duration) var(--ease-out);
  font-family: inherit;
  font-size: var(--text-sm);
  font-weight: 500;
  color: var(--text);
}

.dropdown-item:hover {
  background: var(--canvas);
}

.dropdown-item:focus-visible {
  outline: none;
  box-shadow: inset 0 0 0 2px var(--amber-500);
}

.dropdown-item.active {
  font-weight: 600;
}

.language-name {
  flex: 1;
}

.check-icon {
  color: var(--amber-700);
  flex-shrink: 0;
}
</style>
