import { http } from './http'

export const adminApi = {
  status: () => http.get('/admin/status'),
  info: () => http.get('/admin/info'),
  reset: (dataset) => http.post('/admin/reset', dataset ? { dataset } : {}),
  save: () => http.post('/admin/save'),
  switch: (storeType, dataset, dataFile) => {
    const params = new URLSearchParams()
    params.append('store_type', storeType)
    if (dataset) params.append('dataset', dataset)
    if (dataFile) params.append('data_file', dataFile)
    return http.post(`/admin/switch?${params.toString()}`)
  },
}
