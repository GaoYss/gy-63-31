import { ref } from 'vue'

const refreshCounter = ref(0)
const currentDataset = ref('demo')
const currentStoreType = ref('json')
const storeStatus = ref(null)
const isForcedRefresh = ref(false)
const lastRefreshTime = ref(null)
const lastAction = ref(null)

function triggerRefresh(action = 'refresh') {
  refreshCounter.value += 1
  isForcedRefresh.value = true
  lastRefreshTime.value = new Date().toISOString()
  lastAction.value = action
  setTimeout(() => {
    isForcedRefresh.value = false
  }, 500)
}

export function useDataRefresh() {
  return {
    refreshCounter,
    currentDataset,
    currentStoreType,
    storeStatus,
    isForcedRefresh,
    lastRefreshTime,
    lastAction,
    triggerRefresh,
  }
}
