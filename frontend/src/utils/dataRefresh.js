import { reactive } from 'vue'

export const refreshState = reactive({
  version: 0,
  lastAction: null,
  lastActionTime: null,
})

export function triggerRefresh(action) {
  refreshState.version += 1
  refreshState.lastAction = action
  refreshState.lastActionTime = new Date().toISOString()
}
