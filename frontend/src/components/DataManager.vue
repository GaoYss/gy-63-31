<template>
  <div class="data-manager">
    <div class="dm-status-row">
      <div class="dm-status">
        <span class="dm-pill" :class="{ persistent: status?.store_type === 'JsonFileStore' }">
          {{ status?.store_type === 'JsonFileStore' ? '持久化存储' : '内存存储' }}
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
      <select v-model="selectedDataset" :disabled="loading" class="dm-select">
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
    </div>

    <transition name="fade">
      <div v-if="message" class="dm-message" :class="messageType">
        {{ message }}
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
let messageTimer = null

const dsLabels = {
  demo: '演示数据',
  dev: '开发数据',
  minimal: '最小（空）数据',
}

function showMessage(text, type = 'success') {
  message.value = text
  messageType.value = type
  if (messageTimer) clearTimeout(messageTimer)
  messageTimer = setTimeout(() => {
    message.value = ''
  }, 3500)
}

async function loadStatus() {
  try {
    const info = await adminApi.info()
    status.value = info
    datasets.value = info.available_datasets || ['demo', 'dev', 'minimal']
    currentDataset.value = info.seed_dataset
    selectedDataset.value = info.seed_dataset
    storeStatus.value = info
  } catch {
    status.value = null
  }
}

async function switchDataset() {
  if (selectedDataset.value === currentDataset.value) return
  loading.value = true
  message.value = ''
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
    showMessage(e.message || '切换失败，请稍后重试', 'error')
  } finally {
    loading.value = false
  }
}

async function resetData() {
  loading.value = true
  message.value = ''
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
    showMessage(e.message || '重置失败，请稍后重试', 'error')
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
}

.dm-pill.persistent {
  background: #e8f3e4;
  color: #236229;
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

.dm-message {
  font-size: 12px;
  font-weight: 700;
  padding: 4px 12px;
  border-radius: 999px;
  background: #e8f3e4;
  color: #236229;
  letter-spacing: 0.2px;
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
