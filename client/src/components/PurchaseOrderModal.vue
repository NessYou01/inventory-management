<template>
  <Teleport to="body">
    <Transition name="modal">
      <div v-if="isOpen && backlogItem" class="modal-overlay" @click="close">
        <div
          class="modal-container"
          role="dialog"
          aria-modal="true"
          aria-labelledby="po-modal-title"
          @click.stop
        >
          <div class="modal-header">
            <h3 id="po-modal-title" class="modal-title">
              {{ mode === 'view' ? t('purchaseOrder.viewTitle') : t('purchaseOrder.createTitle') }}
            </h3>
            <button class="close-button" :aria-label="t('common.close')" @click="close">
              <svg width="20" height="20" viewBox="0 0 20 20" fill="none">
                <path d="M15 5L5 15M5 5L15 15" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
            </button>
          </div>

          <div class="modal-body">
            <div class="item-summary">
              <div class="item-name">{{ translateProductName(backlogItem.item_name) }}</div>
              <div class="item-meta">
                <span class="item-sku">{{ backlogItem.item_sku }}</span>
                <span class="item-shortage">{{ t('purchaseOrder.shortage') }}: {{ shortage }} {{ t('purchaseOrder.units') }}</span>
              </div>
            </div>

            <!-- View mode -->
            <template v-if="mode === 'view'">
              <div v-if="loading" class="state-message">{{ t('common.loading') }}</div>
              <div v-else-if="loadError" class="form-error" role="alert">{{ loadError }}</div>
              <dl v-else-if="purchaseOrder" class="info-grid">
                <div class="info-item">
                  <dt class="info-label">{{ t('purchaseOrder.supplier') }}</dt>
                  <dd class="info-value">{{ purchaseOrder.supplier_name }}</dd>
                </div>
                <div class="info-item">
                  <dt class="info-label">{{ t('purchaseOrder.status') }}</dt>
                  <dd class="info-value">
                    <span :class="['status-badge', statusClass]">{{ statusLabel }}</span>
                  </dd>
                </div>
                <div class="info-item">
                  <dt class="info-label">{{ t('purchaseOrder.quantity') }}</dt>
                  <dd class="info-value">{{ purchaseOrder.quantity }} {{ t('purchaseOrder.units') }}</dd>
                </div>
                <div class="info-item">
                  <dt class="info-label">{{ t('purchaseOrder.unitCost') }}</dt>
                  <dd class="info-value">{{ formatUnitCost(purchaseOrder.unit_cost) }}</dd>
                </div>
                <div class="info-item">
                  <dt class="info-label">{{ t('purchaseOrder.totalCost') }}</dt>
                  <dd class="info-value">{{ formatCurrency(purchaseOrder.quantity * purchaseOrder.unit_cost, currentCurrency) }}</dd>
                </div>
                <div class="info-item">
                  <dt class="info-label">{{ t('purchaseOrder.expectedDelivery') }}</dt>
                  <dd class="info-value">{{ formatDate(purchaseOrder.expected_delivery_date) }}</dd>
                </div>
                <div class="info-item">
                  <dt class="info-label">{{ t('purchaseOrder.createdDate') }}</dt>
                  <dd class="info-value">{{ formatDate(purchaseOrder.created_date) }}</dd>
                </div>
                <div class="info-item info-wide">
                  <dt class="info-label">{{ t('purchaseOrder.notes') }}</dt>
                  <dd class="info-value notes">{{ purchaseOrder.notes || t('purchaseOrder.noNotes') }}</dd>
                </div>
              </dl>
            </template>

            <!-- Create mode -->
            <form v-else id="po-form" class="po-form" novalidate @submit.prevent="submit">
              <div class="form-group">
                <label for="po-supplier">{{ t('purchaseOrder.supplier') }}</label>
                <input
                  id="po-supplier"
                  v-model="form.supplier_name"
                  type="text"
                  class="field"
                  :aria-invalid="!!errors.supplier_name"
                  @blur="touched.supplier_name = true"
                />
                <p v-if="touched.supplier_name && errors.supplier_name" class="field-error">{{ errors.supplier_name }}</p>
              </div>

              <div class="form-row">
                <div class="form-group">
                  <label for="po-quantity">{{ t('purchaseOrder.quantity') }}</label>
                  <input
                    id="po-quantity"
                    v-model="form.quantity"
                    type="number"
                    min="1"
                    step="1"
                    class="field numeric"
                    :aria-invalid="!!errors.quantity"
                    @blur="touched.quantity = true"
                  />
                  <p v-if="touched.quantity && errors.quantity" class="field-error">{{ errors.quantity }}</p>
                </div>
                <div class="form-group">
                  <label for="po-unit-cost">{{ t('purchaseOrder.unitCostUsd') }}</label>
                  <input
                    id="po-unit-cost"
                    v-model="form.unit_cost"
                    type="number"
                    min="0"
                    step="0.01"
                    class="field numeric"
                    :aria-invalid="!!errors.unit_cost"
                    @blur="touched.unit_cost = true"
                  />
                  <p v-if="touched.unit_cost && errors.unit_cost" class="field-error">{{ errors.unit_cost }}</p>
                </div>
              </div>

              <div class="form-group">
                <label for="po-delivery">{{ t('purchaseOrder.expectedDelivery') }}</label>
                <input
                  id="po-delivery"
                  v-model="form.expected_delivery_date"
                  type="date"
                  :min="today"
                  class="field"
                  :aria-invalid="!!errors.expected_delivery_date"
                  @blur="touched.expected_delivery_date = true"
                />
                <p v-if="touched.expected_delivery_date && errors.expected_delivery_date" class="field-error">{{ errors.expected_delivery_date }}</p>
              </div>

              <div class="form-group">
                <label for="po-notes">{{ t('purchaseOrder.notesOptional') }}</label>
                <textarea id="po-notes" v-model="form.notes" rows="3" class="field"></textarea>
              </div>

              <div class="total-row">
                <span class="total-label">{{ t('purchaseOrder.totalCost') }}</span>
                <span class="total-value">{{ formattedTotal }}</span>
              </div>

              <div v-if="submitError" class="form-error" role="alert">{{ submitError }}</div>
            </form>
          </div>

          <div class="modal-footer">
            <button type="button" class="btn-secondary" @click="close">{{ t('common.close') }}</button>
            <button
              v-if="mode !== 'view'"
              type="submit"
              form="po-form"
              class="btn-primary"
              :disabled="!isValid || submitting"
            >
              {{ submitting ? t('purchaseOrder.submitting') : t('purchaseOrder.submit') }}
            </button>
          </div>
        </div>
      </div>
    </Transition>
  </Teleport>
</template>

<script>
import { ref, reactive, computed, watch, onMounted, onUnmounted } from 'vue'
import { api } from '../api'
import { useI18n } from '../composables/useI18n'
import { formatCurrency, formatCurrencyWithDecimals } from '../utils/currency'

// Local (not UTC) YYYY-MM-DD so "today" matches the user's calendar day
const toDateInputValue = (date) => {
  const pad = (n) => String(n).padStart(2, '0')
  return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`
}

const STATUS_CLASSES = {
  pending: 'info',
  ordered: 'info',
  received: 'ok',
  cancelled: 'danger'
}

export default {
  name: 'PurchaseOrderModal',
  props: {
    isOpen: { type: Boolean, default: false },
    backlogItem: { type: Object, default: null },
    mode: { type: String, default: 'create', validator: (v) => ['create', 'view'].includes(v) }
  },
  emits: ['close', 'po-created'],
  setup(props, { emit }) {
    const { t, currentCurrency, currentLocale, translateProductName } = useI18n()

    const form = reactive({
      supplier_name: '',
      quantity: 1,
      unit_cost: '',
      expected_delivery_date: '',
      notes: ''
    })
    const touched = reactive({
      supplier_name: false,
      quantity: false,
      unit_cost: false,
      expected_delivery_date: false
    })
    const submitting = ref(false)
    const submitError = ref(null)
    const loading = ref(false)
    const loadError = ref(null)
    const purchaseOrder = ref(null)
    const today = ref(toDateInputValue(new Date()))

    const shortage = computed(() => {
      if (!props.backlogItem) return 0
      return Math.max(props.backlogItem.quantity_needed - props.backlogItem.quantity_available, 0)
    })

    const errors = computed(() => {
      const result = {}
      if (!form.supplier_name.trim()) {
        result.supplier_name = t('purchaseOrder.errors.supplierRequired')
      }
      const qty = Number(form.quantity)
      if (form.quantity === '' || !Number.isInteger(qty) || qty < 1) {
        result.quantity = t('purchaseOrder.errors.quantityInvalid')
      }
      const cost = Number(form.unit_cost)
      if (form.unit_cost === '' || !Number.isFinite(cost) || cost <= 0) {
        result.unit_cost = t('purchaseOrder.errors.unitCostInvalid')
      }
      if (!form.expected_delivery_date) {
        result.expected_delivery_date = t('purchaseOrder.errors.deliveryRequired')
      } else if (form.expected_delivery_date < today.value) {
        result.expected_delivery_date = t('purchaseOrder.errors.deliveryPast')
      }
      return result
    })

    const isValid = computed(() => Object.keys(errors.value).length === 0)

    const total = computed(() => {
      const qty = Number(form.quantity)
      const cost = Number(form.unit_cost)
      if (!Number.isFinite(qty) || !Number.isFinite(cost) || qty < 0 || cost < 0) return 0
      return qty * cost
    })
    const formattedTotal = computed(() => formatCurrency(total.value, currentCurrency.value))

    const statusClass = computed(() => STATUS_CLASSES[purchaseOrder.value?.status] || 'info')
    const statusLabel = computed(() => {
      const status = purchaseOrder.value?.status
      if (!status) return ''
      const key = `purchaseOrder.statuses.${status}`
      const label = t(key)
      return label === key ? status : label
    })

    const formatUnitCost = (value) => formatCurrencyWithDecimals(value, currentCurrency.value, 2)

    const formatDate = (dateString) => {
      if (!dateString) return t('purchaseOrder.notAvailable')
      // Date-only strings are parsed as local to avoid off-by-one-day in negative UTC offsets
      const date = /^\d{4}-\d{2}-\d{2}$/.test(dateString)
        ? new Date(`${dateString}T00:00:00`)
        : new Date(dateString)
      if (isNaN(date.getTime())) return dateString
      return date.toLocaleDateString(currentLocale.value === 'ja' ? 'ja-JP' : 'en-US', {
        year: 'numeric',
        month: 'long',
        day: 'numeric'
      })
    }

    const errorMessageFrom = (err, fallback) => {
      const detail = err?.response?.data?.detail
      if (typeof detail === 'string' && detail) return detail
      // FastAPI 422 returns an array of {msg, loc}
      if (Array.isArray(detail) && detail.length) {
        return detail.map((d) => d.msg).filter(Boolean).join('; ') || fallback
      }
      return fallback
    }

    const resetForm = () => {
      form.supplier_name = ''
      form.quantity = shortage.value >= 1 ? shortage.value : 1
      form.unit_cost = ''
      form.expected_delivery_date = ''
      form.notes = ''
      Object.keys(touched).forEach((k) => { touched[k] = false })
      submitting.value = false
      submitError.value = null
      today.value = toDateInputValue(new Date())
    }

    const loadPurchaseOrder = async () => {
      loading.value = true
      loadError.value = null
      purchaseOrder.value = null
      const requestedId = props.backlogItem.id
      try {
        const result = await api.getPurchaseOrderByBacklogItem(requestedId)
        // Ignore stale responses if the modal moved on to another item
        if (props.backlogItem?.id === requestedId) purchaseOrder.value = result
      } catch (err) {
        console.error('Failed to load purchase order:', err)
        if (props.backlogItem?.id === requestedId) {
          loadError.value = errorMessageFrom(err, t('purchaseOrder.errors.loadFailed'))
        }
      } finally {
        if (props.backlogItem?.id === requestedId) loading.value = false
      }
    }

    const submit = async () => {
      Object.keys(touched).forEach((k) => { touched[k] = true })
      if (!isValid.value || submitting.value) return
      submitting.value = true
      submitError.value = null
      try {
        const payload = {
          backlog_item_id: props.backlogItem.id,
          supplier_name: form.supplier_name.trim(),
          quantity: Number(form.quantity),
          unit_cost: Number(form.unit_cost),
          expected_delivery_date: form.expected_delivery_date
        }
        const notes = form.notes.trim()
        if (notes) payload.notes = notes
        const result = await api.createPurchaseOrder(payload)
        emit('po-created', result)
      } catch (err) {
        console.error('Failed to create purchase order:', err)
        submitError.value = errorMessageFrom(err, t('purchaseOrder.errors.createFailed'))
      } finally {
        submitting.value = false
      }
    }

    const close = () => emit('close')

    const onKeydown = (event) => {
      if (event.key === 'Escape' && props.isOpen) close()
    }

    // (Re)initialise whenever the modal opens or targets a different item/mode
    watch(
      () => [props.isOpen, props.backlogItem?.id, props.mode],
      ([open]) => {
        if (!open || !props.backlogItem) return
        if (props.mode === 'view') {
          loadPurchaseOrder()
        } else {
          resetForm()
        }
      },
      { immediate: true }
    )

    onMounted(() => document.addEventListener('keydown', onKeydown))
    onUnmounted(() => document.removeEventListener('keydown', onKeydown))

    return {
      t,
      currentCurrency,
      translateProductName,
      form,
      touched,
      errors,
      isValid,
      shortage,
      today,
      submitting,
      submitError,
      loading,
      loadError,
      purchaseOrder,
      formattedTotal,
      statusClass,
      statusLabel,
      formatCurrency,
      formatUnitCost,
      formatDate,
      submit,
      close
    }
  }
}
</script>

<style scoped>
.modal-overlay {
  position: fixed;
  inset: 0;
  background: rgba(20, 22, 26, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: var(--z-modal);
  padding: var(--space-4);
}

.modal-container {
  background: var(--surface);
  border-radius: var(--radius-card);
  box-shadow: var(--shadow-overlay);
  max-width: 560px;
  width: 100%;
  max-height: 90vh;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  color: var(--text);
}

.modal-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--space-4) var(--space-6);
  border-bottom: 1px solid var(--rule);
}

.modal-title {
  font-size: var(--text-lg);
  font-weight: 600;
  margin: 0;
}

.close-button {
  background: none;
  border: none;
  color: var(--text-subtle);
  cursor: pointer;
  padding: var(--space-2);
  display: flex;
  border-radius: var(--radius-control);
  transition: background-color var(--duration) var(--ease-out), color var(--duration) var(--ease-out);
}

.close-button:hover {
  background: var(--canvas-sunken);
  color: var(--text);
}

.close-button:focus-visible,
.btn-secondary:focus-visible,
.btn-primary:focus-visible,
.field:focus-visible {
  outline: none;
  box-shadow: var(--focus-ring);
}

.modal-body {
  flex: 1;
  overflow-y: auto;
  padding: var(--space-6);
}

.modal-footer {
  padding: var(--space-4) var(--space-6);
  border-top: 1px solid var(--rule);
  display: flex;
  justify-content: flex-end;
  gap: var(--space-3);
}

.btn-secondary,
.btn-primary {
  padding: var(--space-2) var(--space-4);
  border-radius: var(--radius-control);
  font-weight: 500;
  font-size: var(--text-sm);
  font-family: inherit;
  cursor: pointer;
  transition: background-color var(--duration) var(--ease-out);
}

.btn-secondary {
  background: var(--surface);
  border: 1px solid var(--rule-strong);
  color: var(--text);
}

.btn-secondary:hover {
  background: var(--canvas-sunken);
}

.btn-primary {
  background: var(--amber-500);
  border: 1px solid var(--amber-600);
  color: var(--graphite-900);
}

.btn-primary:hover:not(:disabled) {
  background: var(--amber-600);
}

.btn-primary:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.item-summary {
  padding: var(--space-4);
  border: 1px solid var(--rule);
  border-radius: var(--radius-card);
  background: var(--canvas);
  margin-bottom: var(--space-6);
}

.item-name {
  font-weight: 600;
  margin-bottom: var(--space-1);
}

.item-meta {
  display: flex;
  flex-wrap: wrap;
  gap: var(--space-4);
  font-size: var(--text-sm);
  color: var(--text-muted);
}

.item-sku {
  font-family: var(--font-mono);
}

.item-shortage {
  color: var(--danger);
  font-weight: 500;
  font-variant-numeric: tabular-nums;
}

.po-form {
  display: flex;
  flex-direction: column;
  gap: var(--space-4);
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: var(--space-4);
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  min-width: 0;
}

.form-group label {
  font-size: var(--text-sm);
  font-weight: 500;
  color: var(--text);
}

.field {
  width: 100%;
  box-sizing: border-box;
  padding: var(--space-2) var(--space-3);
  border: 1px solid var(--rule-strong);
  border-radius: var(--radius-control);
  background: var(--surface);
  color: var(--text);
  font-family: inherit;
  font-size: var(--text-sm);
}

.field.numeric {
  font-variant-numeric: tabular-nums;
}

.field[aria-invalid="true"] {
  border-color: var(--danger);
}

textarea.field {
  resize: vertical;
}

.field-error {
  margin: 0;
  font-size: var(--text-xs);
  color: var(--danger);
}

.form-error {
  padding: var(--space-3) var(--space-4);
  border: 1px solid var(--danger);
  border-radius: var(--radius-control);
  background: var(--danger-bg);
  color: var(--danger);
  font-size: var(--text-sm);
}

.total-row {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  padding-top: var(--space-4);
  border-top: 1px solid var(--rule);
}

.total-label {
  font-size: var(--text-sm);
  color: var(--text-muted);
}

.total-value {
  font-size: var(--text-lg);
  font-weight: 600;
  font-variant-numeric: tabular-nums;
}

.state-message {
  color: var(--text-muted);
  font-size: var(--text-sm);
  padding: var(--space-4) 0;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: var(--space-4) var(--space-6);
  margin: 0;
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: var(--space-1);
  min-width: 0;
}

.info-wide {
  grid-column: 1 / -1;
}

.info-label {
  font-size: var(--text-xs);
  font-weight: 500;
  color: var(--text-muted);
}

.info-value {
  margin: 0;
  font-size: var(--text-sm);
  font-weight: 500;
  font-variant-numeric: tabular-nums;
  overflow-wrap: anywhere;
}

.info-value.notes {
  font-weight: 400;
  white-space: pre-wrap;
}

.status-badge {
  display: inline-block;
  padding: var(--space-1) var(--space-3);
  border-radius: var(--radius-sm);
  font-size: var(--text-sm);
  font-weight: 600;
}

.status-badge.info { background: var(--info-bg); color: var(--info); }
.status-badge.ok { background: var(--ok-bg); color: var(--ok); }
.status-badge.danger { background: var(--danger-bg); color: var(--danger); }

@media (max-width: 520px) {
  .form-row,
  .info-grid {
    grid-template-columns: 1fr;
  }
}

.modal-enter-active,
.modal-leave-active {
  transition: opacity var(--duration) var(--ease-out);
}

.modal-enter-from,
.modal-leave-to {
  opacity: 0;
}

.modal-enter-active .modal-container,
.modal-leave-active .modal-container {
  transition: transform var(--duration) var(--ease-out);
}

.modal-enter-from .modal-container,
.modal-leave-to .modal-container {
  transform: scale(0.95);
}
</style>
