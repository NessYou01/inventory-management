<template>
  <div class="app" :class="{ 'is-rail': isRail }">
    <AppSidebar
      sidebar-id="app-sidebar"
      @show-profile-details="showProfileDetails = true"
      @show-tasks="showTasks = true"
    />
    <div
      v-if="isOverlay"
      class="sidebar-backdrop"
      aria-hidden="true"
      @click="closeOverlay"
    ></div>

    <div class="main-column">
      <FilterBar />
      <main class="main-content">
        <router-view />
      </main>
    </div>

    <ProfileDetailsModal
      :is-open="showProfileDetails"
      @close="showProfileDetails = false"
    />

    <TasksModal
      :is-open="showTasks"
      :tasks="tasks"
      @close="showTasks = false"
      @add-task="addTask"
      @delete-task="deleteTask"
      @toggle-task="toggleTask"
    />
  </div>
</template>

<script>
import { ref, onMounted, onBeforeUnmount, computed } from 'vue'
import { useRouter } from 'vue-router'
import { api } from './api'
import { useAuth } from './composables/useAuth'
import { useI18n } from './composables/useI18n'
import { useSidebar } from './composables/useSidebar'
import FilterBar from './components/FilterBar.vue'
import AppSidebar from './components/AppSidebar.vue'
import ProfileDetailsModal from './components/ProfileDetailsModal.vue'
import TasksModal from './components/TasksModal.vue'

export default {
  name: 'App',
  components: {
    AppSidebar,
    FilterBar,
    ProfileDetailsModal,
    TasksModal
  },
  setup() {
    const { currentUser } = useAuth()
    const { t } = useI18n()
    const showProfileDetails = ref(false)
    const showTasks = ref(false)
    const apiTasks = ref([])
    const router = useRouter()
    const { isIconsOnly, isOverlay, closeOverlay } = useSidebar()

    // The grid column stays at rail width while the overlay is open,
    // so expanding on compact screens never reflows the content.
    const isRail = computed(() => isIconsOnly.value || isOverlay.value)

    const handleKeydown = (event) => {
      if (event.key === 'Escape' && isOverlay.value) {
        closeOverlay()
      }
    }

    const removeAfterEach = router.afterEach(() => closeOverlay())

    // Merge mock tasks from currentUser with API tasks
    const tasks = computed(() => {
      return [...currentUser.value.tasks, ...apiTasks.value]
    })

    const loadTasks = async () => {
      try {
        apiTasks.value = await api.getTasks()
      } catch (err) {
        console.error('Failed to load tasks:', err)
      }
    }

    const addTask = async (taskData) => {
      try {
        const newTask = await api.createTask(taskData)
        // Add new task to the beginning of the array
        apiTasks.value.unshift(newTask)
      } catch (err) {
        console.error('Failed to add task:', err)
      }
    }

    const deleteTask = async (taskId) => {
      try {
        // Check if it's a mock task (from currentUser)
        const isMockTask = currentUser.value.tasks.some(t => t.id === taskId)

        if (isMockTask) {
          // Remove from mock tasks
          const index = currentUser.value.tasks.findIndex(t => t.id === taskId)
          if (index !== -1) {
            currentUser.value.tasks.splice(index, 1)
          }
        } else {
          // Remove from API tasks
          await api.deleteTask(taskId)
          apiTasks.value = apiTasks.value.filter(t => t.id !== taskId)
        }
      } catch (err) {
        console.error('Failed to delete task:', err)
      }
    }

    const toggleTask = async (taskId) => {
      try {
        // Check if it's a mock task (from currentUser)
        const mockTask = currentUser.value.tasks.find(t => t.id === taskId)

        if (mockTask) {
          // Toggle mock task status
          mockTask.status = mockTask.status === 'pending' ? 'completed' : 'pending'
        } else {
          // Toggle API task
          const updatedTask = await api.toggleTask(taskId)
          const index = apiTasks.value.findIndex(t => t.id === taskId)
          if (index !== -1) {
            apiTasks.value[index] = updatedTask
          }
        }
      } catch (err) {
        console.error('Failed to toggle task:', err)
      }
    }

    onMounted(() => {
      loadTasks()
      window.addEventListener('keydown', handleKeydown)
    })

    onBeforeUnmount(() => {
      window.removeEventListener('keydown', handleKeydown)
      removeAfterEach()
    })

    return {
      t,
      isRail,
      isOverlay,
      closeOverlay,
      showProfileDetails,
      showTasks,
      tasks,
      addTask,
      deleteTask,
      toggleTask
    }
  }
}
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: var(--font-sans);
  font-size: var(--text-base);
  line-height: 1.5;
  background: var(--canvas);
  color: var(--text);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

button,
input,
select,
textarea {
  font-family: inherit;
}

:focus-visible {
  outline: none;
  box-shadow: var(--focus-ring);
}

.sr-only {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border: 0;
}

/* App shell: sidebar column + main column */
.app {
  --sidebar-w: var(--sidebar-expanded);
  display: grid;
  grid-template-columns: var(--sidebar-w) minmax(0, 1fr);
  align-items: start;
  min-height: 100vh;
  transition: grid-template-columns var(--duration) var(--ease-out);
}

.app.is-rail {
  --sidebar-w: var(--sidebar-rail);
}

.sidebar-backdrop {
  position: fixed;
  inset: 0;
  z-index: var(--z-backdrop);
  background: color-mix(in srgb, var(--graphite-950) 40%, transparent);
}

/* Explicit placement: in overlay mode the sidebar is position: fixed and
   leaves its cell, so auto-placement would pull this into the rail column. */
.main-column {
  grid-column: 2;
  grid-row: 1;
  min-width: 0;
  min-height: 100vh;
}

.main-content {
  max-width: var(--content-max);
  padding: var(--space-8);
}

@media (max-width: 639px) {
  .app.is-rail {
    --sidebar-w: var(--sidebar-rail-sm);
  }

  .main-content {
    padding: var(--space-4);
  }
}

/* Page header */
.page-header {
  margin-bottom: var(--space-6);
}

.page-header h2 {
  font-size: var(--text-xl);
  font-weight: 600;
  line-height: 1.2;
  color: var(--text);
  margin-bottom: var(--space-1);
  letter-spacing: -0.01em;
}

.page-header p {
  color: var(--text-muted);
  font-size: var(--text-sm);
}

/* KPI strip: one panel split by 1px rules. Each cell draws an INSET rule on
   its left and top edge and is pulled -1px up/left, so the rules on the first
   row/column slide under the clipped edge. Inset shadows can't be painted over
   by sibling backgrounds, and a partly filled last row leaves plain surface
   instead of a grey block. */
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 0;
  background: var(--surface);
  border: 1px solid var(--rule);
  border-radius: var(--radius-card);
  overflow: hidden;
  margin-bottom: var(--space-6);
}

.stat-card {
  background: var(--surface);
  box-shadow: inset 1px 0 0 var(--rule), inset 0 1px 0 var(--rule);
  margin: -1px 0 0 -1px;
  padding: var(--space-4) var(--space-6);
  /* Lets .stat-value size itself against the card's width (cqi units) */
  container-type: inline-size;
}

.stat-label {
  color: var(--text-muted);
  font-size: var(--text-sm);
  font-weight: 500;
  margin-bottom: var(--space-2);
}

.stat-value {
  /* Full size when there's room; shrinks in narrow cards so long currency
     figures like "$31,166,853" fit instead of being clipped. 15cqi fits about
     11 tabular digits/separators across the card's content width. */
  font-size: min(var(--text-2xl), 15cqi);
  white-space: nowrap;
  font-weight: 500;
  line-height: 1.1;
  color: var(--text);
  font-variant-numeric: tabular-nums;
  letter-spacing: -0.01em;
}

.stat-card.warning .stat-value {
  color: var(--warn);
}

.stat-card.success .stat-value {
  color: var(--ok);
}

.stat-card.danger .stat-value {
  color: var(--danger);
}

.stat-card.info .stat-value {
  color: var(--info);
}

/* Cards */
.card {
  background: var(--surface);
  border: 1px solid var(--rule);
  border-radius: var(--radius-card);
  padding: var(--space-6);
  margin-bottom: var(--space-6);
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: var(--space-4);
  margin-bottom: var(--space-4);
  padding-bottom: var(--space-3);
  border-bottom: 1px solid var(--rule);
}

.card-title {
  font-size: var(--text-lg);
  font-weight: 600;
  color: var(--text);
}

/* Tables */
.table-container {
  overflow-x: auto;
}

table {
  width: 100%;
  border-collapse: collapse;
  font-variant-numeric: tabular-nums;
}

thead {
  background: var(--canvas-sunken);
  border-top: 1px solid var(--rule);
  border-bottom: 1px solid var(--rule);
}

th {
  text-align: left;
  padding: var(--space-2) var(--space-3);
  font-weight: 500;
  color: var(--text-muted);
  font-size: var(--text-xs);
}

td {
  padding: var(--space-2) var(--space-3);
  border-top: 1px solid var(--rule);
  color: var(--text);
  font-size: var(--text-sm);
}

tbody tr {
  transition: background-color var(--duration) var(--ease-out);
}

tbody tr:hover {
  background: var(--canvas);
}

/* Badges: sentence case, status colour always paired with its text */
.badge {
  display: inline-block;
  padding: 2px var(--space-2);
  border-radius: var(--radius-sm);
  font-size: var(--text-xs);
  font-weight: 500;
  line-height: 1.5;
  white-space: nowrap;
}

.badge.success,
.badge.increasing {
  background: var(--ok-bg);
  color: var(--ok);
}

.badge.warning,
.badge.medium {
  background: var(--warn-bg);
  color: var(--warn);
}

.badge.danger,
.badge.decreasing,
.badge.high {
  background: var(--danger-bg);
  color: var(--danger);
}

.badge.info,
.badge.low {
  background: var(--info-bg);
  color: var(--info);
}

.badge.stable {
  background: var(--canvas-sunken);
  color: var(--text-muted);
}

/* Loading and error states */
.loading {
  text-align: center;
  padding: var(--space-12);
  color: var(--text-muted);
  font-size: var(--text-sm);
}

.error {
  background: var(--danger-bg);
  border: 1px solid var(--danger);
  color: var(--danger);
  padding: var(--space-4);
  border-radius: var(--radius-card);
  margin: var(--space-4) 0;
  font-size: var(--text-sm);
}
</style>
