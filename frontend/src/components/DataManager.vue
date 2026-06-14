<template>
  <div class="data-manager">
    <div class="dm-status-row">
      <div class="dm-status">
        <span
          class="dm-pill dm-pill-store"
          :class="{ persistent: currentStoreType.value === 'json' }"
          :title="currentStoreType.value === 'json' ? '数据持久化到文件，重启服务后仍保留' : '数据仅在内存中，服务重启后丢失'"
        >
          <span class="dm-pill-icon">{{ currentStoreType.value === 'json' ? '💾' : '⚡' }}</span>
          {{ currentStoreType.value === 'json' ? '文件存储' : '内存存储' }}
        </span>
        <span class="dm-dataset">
          {{ dsLabels[currentDataset.value] || currentDataset.value }}
        </span>
      </div>

      <div v-if="status" class="dm-counts">
        <span>会员 {{ status.counts.members }}</span>
        <span>预售 {{ status.counts.presales }}</span>
        <span>积分 {{ status.counts.point_records }}</span>
      </div>
    </div>

    <div class="dm-actions">
      <select v-model="selectedDataset" :disabled="loading" class="dm-select dm-select-dataset">
        <option v-for="ds in datasets" :key="ds" :value="ds">
          {{ dsLabels[ds] || ds }}
        </option>
      </select>

      <button
        class="dm-btn dm-btn-switch"
        :disabled="loading || selectedDataset === currentDataset.value"
        @click="switchDataset"
      >
        切换数据集
      </button>

      <button
        class="dm-btn dm-btn-reset"
        :disabled="loading"
        @click="resetData"
      >
        重置当前数据
      </button>

      <span class="dm-divider"></span>

      <button
        class="dm-btn dm-btn-store"
        :class="{ active: currentStoreType.value === 'memory' }"
        :disabled="loading || currentStoreType.value === 'memory'"
        :title="currentStoreType.value === 'memory' ? '当前已使用内存存储' : '切换到内存存储：数据仅在内存中，服务重启后丢失'"
        @click="switchStore('memory')"
      >
        ⚡ 内存
      </button>

      <button
        class="dm-btn dm-btn-store"
        :class="{ active: currentStoreType.value === 'json' }"
        :disabled="loading || currentStoreType.value === 'json'"
        :title="currentStoreType.value === 'json' ? '当前已使用文件存储' : '切换到文件存储：数据持久化到文件，服务重启后仍保留'"
        @click="switchStore('json')"
      >
        💾 文件
      </button>
    </div>

    <transition name="fade">
      <div v-if="message" class="dm-message" :class="messageType">
        <span class="dm-message-icon">{{ messageType === 'success' ? '✓' : '✕' }}</span>
        <span class="dm-message-text">{{ message }}</span>
        <span v-if="messageDetail" class="dm-message-detail">{{ messageDetail }}</span>
      </div>
    </transition>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'

import { adminApi } from '../api/admin'
import { useDataRefresh } from '../utils/refreshState'

const {
  refreshCounter,
  currentDataset,
  currentStoreType,
  storeStatus,
  isForcedRefresh,
  lastRefreshTime,
  lastAction,
  triggerRefresh,
} = useDataRefresh()

const status = ref(null)
const datasets = ref(['demo', 'dev', 'minimal'])
const selectedDataset = ref('demo')
const loading = ref(false)
const message = ref('')
const messageType = ref('success')
const messageDetail = ref('')
let messageTimer = null

const dsLabels = {
  demo: '演示数据',
  dev: '开发数据',
  minimal: '最小（空）数据',
}

const storeTypeLabels = {
  memory: '内存存储',
  json: '文件存储',
}

function showMessage(text, type = 'success', detail = '') {
  message.value = text
  messageType.value = type
  messageDetail.value = detail
  if (messageTimer) clearTimeout(messageTimer)
  messageTimer = setTimeout(() => {
    message.value = ''
    messageDetail.value = ''
  }, type === 'error' ? 5000 : 3500)
}

function extractError(e) {
  if (!e) return '未知错误'
  if (e.response?.data?.detail) {
    const detail = e.response.data.detail
    if (typeof detail === 'string') return detail
    if (detail.msg) return detail.msg
  }
  if (e.message) return e.message
  return '网络请求失败'
}

async function loadStatus() {
  try {
    const info = await adminApi.info()
    status.value = info
    datasets.value = info.available_datasets || ['demo', 'dev', 'minimal']
    currentDataset.value = info.seed_dataset
    selectedDataset.value = info.seed_dataset
    currentStoreType.value = info.store_type || 'json'
    storeStatus.value = info
  } catch (e) {
    status.value = null
    showMessage('无法连接到后端服务', 'error', extractError(e))
  }
}

async function switchDataset() {
  if (selectedDataset.value === currentDataset.value) return
  loading.value = true
  message.value = ''
  messageDetail.value = ''
  try {
    const result = await adminApi.reset(selectedDataset.value)
    currentDataset.value = result.seed_dataset
    status.value = {
      ...status.value,
      ...result,
      available_datasets: datasets.value,
      seed_dataset: result.seed_dataset,
    }
    storeStatus.value = status.value
    const label = dsLabels[selectedDataset.value] || selectedDataset.value
    showMessage(`已切换到「${label}」，所有数据已刷新`, 'success')
    triggerRefresh('switch')
  } catch (e) {
    const errMsg = extractError(e)
    showMessage('切换数据集失败，已保留当前数据', 'error', errMsg)
  } finally {
    loading.value = false
  }
}

async function resetData() {
  loading.value = true
  message.value = ''
  messageDetail.value = ''
  try {
    const result = await adminApi.reset(currentDataset.value)
    status.value = {
      ...status.value,
      ...result,
      available_datasets: datasets.value,
    }
    storeStatus.value = status.value
    const label = dsLabels[currentDataset.value] || currentDataset.value
    showMessage(`数据已重置为「${label}」初始状态`, 'success')
    triggerRefresh('reset')
  } catch (e) {
    const errMsg = extractError(e)
    showMessage('重置数据失败，已保留当前数据', 'error', errMsg)
  } finally {
    loading.value = false
  }
}

async function switchStore(storeType) {
  if (storeType === currentStoreType.value) return
  loading.value = true
  message.value = ''
  messageDetail.value = ''
  try {
    const result = await adminApi.switch(storeType, currentDataset.value)
    currentStoreType.value = result.store_type
    status.value = {
      ...status.value,
      ...result,
    }
    storeStatus.value = status.value
    const label = storeTypeLabels[storeType] || storeType
    showMessage(`已切换到「${label}」，${storeType === 'json' ? '数据将持久化保存，服务重启后不会丢失' : '注意：数据仅在内存中，服务重启后会丢失'}`, 'success')
    triggerRefresh('switch-store')
  } catch (e) {
    const errMsg = extractError(e)
    showMessage('切换存储方式失败', 'error', errMsg)
  } finally {
    loading.value = false
  }
}

onMounted(loadStatus)
</script>

<style scoped>
.data-manager {
  display: flex;
  flex-direction: column;
  align-items: flex-end;
  gap: 8px;
}

.dm-status-row {
  display: flex;
  align-items: center;
  gap: 12px;
  flex-wrap: wrap;
  justify-content: flex-end;
}

.dm-status {
  display: flex;
  align-items: center;
  gap: 8px;
}

.dm-pill {
  padding: 3px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 800;
  background: #fff1f0;
  color: #b42318;
  letter-spacing: 0.3px;
  display: inline-flex;
  align-items: center;
  gap: 4px;
}

.dm-pill-icon {
  font-size: 13px;
}

.dm-pill.persistent {
  background: #e8f3e4;
  color: #236229;
}

.dm-pill-store {
  cursor: help;
}

.dm-dataset {
  font-size: 13px;
  color: #667085;
  font-weight: 700;
}

.dm-counts {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 12px;
  color: #98a2b3;
  font-weight: 600;
}

.dm-counts span {
  background: #f9fafb;
  padding: 2px 8px;
  border-radius: 6px;
}

.dm-actions {
  display: flex;
  align-items: center;
  gap: 6px;
  flex-wrap: wrap;
  justify-content: flex-end;
}

.dm-select {
  min-height: 34px;
  font-size: 13px;
  border-radius: 6px;
  padding: 0 10px;
  border: 1px solid #d0d5dd;
  background: #fff;
  color: #101828;
  font-weight: 600;
  cursor: pointer;
  outline: none;
}

.dm-select:focus {
  border-color: #2f7d32;
  box-shadow: 0 0 0 2px rgba(47, 125, 50, 0.15);
}

.dm-select-dataset {
  min-width: 120px;
}

.dm-divider {
  width: 1px;
  height: 20px;
  background: #e4e7ec;
  margin: 0 4px;
}

.dm-btn {
  border: 0;
  border-radius: 6px;
  min-height: 34px;
  padding: 0 14px;
  font-size: 13px;
  font-weight: 700;
  cursor: pointer;
  transition: all 0.15s ease;
  letter-spacing: 0.2px;
  display: inline-flex;
  align-items: center;
  gap: 4px;
}

.dm-btn:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}

.dm-btn-switch {
  background: #2f7d32;
  color: #fff;
}

.dm-btn-switch:hover:not(:disabled) {
  background: #236229;
}

.dm-btn-reset {
  background: #edf6e9;
  color: #236229;
}

.dm-btn-reset:hover:not(:disabled) {
  background: #d8ecd0;
}

.dm-btn-store {
  background: #f2f4f7;
  color: #475467;
  border: 1px solid transparent;
}

.dm-btn-store:hover:not(:disabled) {
  background: #e4e7ec;
  color: #344054;
}

.dm-btn-store.active {
  background: #e8f3e4;
  color: #236229;
  border-color: #2f7d32;
  cursor: default;
}

.dm-btn-store.active:disabled {
  opacity: 1;
}

.dm-message {
  font-size: 12px;
  font-weight: 700;
  padding: 6px 14px;
  border-radius: 8px;
  background: #e8f3e4;
  color: #236229;
  letter-spacing: 0.2px;
  display: flex;
  align-items: center;
  gap: 6px;
  box-shadow: 0 1px 2px rgba(16, 24, 40, 0.06);
  max-width: 500px;
}

.dm-message-icon {
  font-weight: 900;
  font-size: 14px;
}

.dm-message-text {
  flex-shrink: 0;
}

.dm-message-detail {
  color: inherit;
  opacity: 0.75;
  font-weight: 500;
  font-size: 11px;
  margin-left: 4px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.dm-message.error {
  background: #fff1f0;
  color: #b42318;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.25s ease, transform 0.25s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
  transform: translateY(-4px);
}
</style>
