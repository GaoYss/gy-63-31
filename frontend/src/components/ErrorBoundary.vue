<template>
  <slot v-if="!error" />
  <section v-else class="panel">
    <div class="panel-header">
      <h2>页面加载异常</h2>
      <button class="secondary-button" type="button" @click="reset">重试</button>
    </div>
    <p class="error-text">{{ errorMessage }}</p>
  </section>
</template>

<script setup>
import { computed, onErrorCaptured, ref, watch } from 'vue'
import { useRoute } from 'vue-router'

const route = useRoute()
const error = ref(null)

const errorMessage = computed(() => error.value?.message || '当前页面渲染失败，请重试。')

function reset() {
  error.value = null
}

watch(
  () => route.fullPath,
  () => {
    error.value = null
  },
)

onErrorCaptured((err) => {
  error.value = err
  console.error(err)
  return false
})
</script>
