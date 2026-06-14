<template>
  <div class="page-stack">
    <section class="stats-grid">
      <StatCard label="活动数量" :value="presales.length" hint="当前预售批次" :icon="CalendarClock" />
      <StatCard label="总名额" :value="totalQuota" hint="可预约库存" :icon="Package" />
      <StatCard label="已预约" :value="totalReserved" hint="会员预订份数" :icon="ShoppingBag" />
      <StatCard label="订单数" :value="orders.length" hint="预售订单" :icon="ClipboardList" />
    </section>

    <div class="content-grid two-columns">
      <section class="panel">
        <div class="panel-header">
          <h2>预售活动</h2>
          <span class="count-badge">{{ presales.length }} 场</span>
        </div>

        <div class="card-grid">
          <article v-for="presale in presales" :key="presale.id" class="presale-card">
            <div>
              <strong>{{ presale.title }}</strong>
              <span>{{ presale.start_date }} 至 {{ presale.end_date }}</span>
            </div>
            <div class="price-row">
              <b>￥{{ money(presale.price) }}</b>
              <span>原价 ￥{{ money(presale.original_price) }}</span>
            </div>
            <div class="progress-track">
              <div :style="{ width: `${progressOf(presale)}%` }"></div>
            </div>
            <small>
              已预约 {{ presale.reserved }} / {{ presale.quota }}，{{ presale.pickup_date }} 提货
            </small>
            <button class="secondary-button" type="button" @click="reserve(presale.id)">预约一份</button>
          </article>
        </div>

        <div class="order-list">
          <h3>预约订单</h3>
          <article v-for="order in enrichedOrders" :key="order.id" class="compact-card">
            <div>
              <strong>订单 #{{ order.id }}</strong>
              <span>{{ order.member_name }} · {{ order.presale_title }}</span>
            </div>
            <b>￥{{ money(order.amount) }} / {{ order.quantity }}份</b>
          </article>
          <EmptyState v-if="!orders.length" text="暂无预约订单" />
        </div>
      </section>

      <section class="panel">
        <div class="panel-header">
          <h2>新增预售</h2>
        </div>
        <MessageBanner :message="message" :type="messageType" />
        <form class="form-stack" @submit.prevent="submit">
          <label>活动标题<input v-model="form.title" required /></label>
          <label>水果名称<input v-model="form.fruit_name" required /></label>
          <div class="form-row">
            <label>预售价<input v-model.number="form.price" min="0" step="0.1" type="number" /></label>
            <label>原价<input v-model.number="form.original_price" min="0" step="0.1" type="number" /></label>
          </div>
          <div class="form-row">
            <label>开始日期<input v-model="form.start_date" type="date" /></label>
            <label>结束日期<input v-model="form.end_date" type="date" /></label>
          </div>
          <label>提货日期<input v-model="form.pickup_date" type="date" /></label>
          <label>名额<input v-model.number="form.quota" min="1" type="number" /></label>
          <button class="primary-button" type="submit">发布活动</button>
        </form>
      </section>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref, watch } from 'vue'
import { CalendarClock, ClipboardList, Package, ShoppingBag } from 'lucide-vue-next'

import { presaleApi } from '../api/presales'
import { memberApi } from '../api/members'
import { fallbackPresales, fallbackMembers } from '../api/fallback'
import EmptyState from '../components/EmptyState.vue'
import MessageBanner from '../components/MessageBanner.vue'
import StatCard from '../components/StatCard.vue'
import { keepList } from '../utils/dataState'
import { useDataRefresh } from '../utils/refreshState'

const presales = ref([...fallbackPresales])
const orders = ref([])
const members = ref([...fallbackMembers])
const message = ref('')
const messageType = ref('success')

const defaultForm = {
  title: '',
  fruit_name: '',
  price: 39.9,
  original_price: 49.9,
  start_date: '2026-06-01',
  end_date: '2026-06-15',
  pickup_date: '2026-06-18',
  quota: 100,
}

const form = reactive({ ...defaultForm })

const totalQuota = computed(() => presales.value.reduce((sum, item) => sum + numberOf(item.quota), 0))
const totalReserved = computed(() => presales.value.reduce((sum, item) => sum + numberOf(item.reserved), 0))

const enrichedOrders = computed(() =>
  orders.value.map((order) => ({
    ...order,
    member_name: members.value.find((m) => m.id === order.member_id)?.name || `会员${order.member_id}`,
    presale_title: presales.value.find((p) => p.id === order.presale_id)?.title || `预售${order.presale_id}`,
  }))
)

function numberOf(value) {
  const result = Number(value)
  return Number.isFinite(result) ? result : 0
}

function money(value) {
  return numberOf(value).toFixed(1)
}

function progressOf(presale) {
  const quota = numberOf(presale.quota)
  if (quota <= 0) return 0
  return Math.min(100, Math.round((numberOf(presale.reserved) / quota) * 100))
}

async function loadData(forceReplace = false) {
  let hasError = false
  const [presaleList, orderList, memberList] = await Promise.all([
    presaleApi.list().catch((e) => {
      hasError = true
      return forceReplace ? presales.value : fallbackPresales
    }),
    presaleApi.orders().catch(() => []),
    memberApi.list().catch((e) => {
      hasError = true
      return forceReplace ? members.value : fallbackMembers
    }),
  ])
  if (hasError && forceReplace) {
    throw new Error('后端响应失败，已保留当前数据')
  }
  presales.value = keepList(presaleList, presales.value, forceReplace)
  orders.value = Array.isArray(orderList) ? orderList : []
  members.value = keepList(memberList, members.value, forceReplace)
}

async function submit() {
  try {
    await presaleApi.create({ ...form })
    Object.assign(form, defaultForm)
    message.value = '预售活动已发布'
    messageType.value = 'success'
    await loadData()
  } catch (error) {
    message.value = error.message
    messageType.value = 'error'
  }
}

async function reserve(presaleId) {
  const member = members.value[0]
  if (!member) {
    message.value = '暂无会员可预约'
    messageType.value = 'error'
    return
  }
  try {
    await presaleApi.reserve({ member_id: member.id, presale_id: presaleId, quantity: 1 })
    message.value = '预约成功'
    messageType.value = 'success'
    await loadData()
  } catch (error) {
    message.value = error.message
    messageType.value = 'error'
  }
}

onMounted(loadData)

const { refreshCounter, isForcedRefresh } = useDataRefresh()
watch(refreshCounter, () => loadData(isForcedRefresh.value))
</script>
