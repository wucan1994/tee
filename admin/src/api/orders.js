import request from '@/utils/request'

export function getOrders(params) {
  return request({ url: '/admin/orders', method: 'get', params })
}
export function getOrder(orderNo) {
  return request({ url: `/admin/orders/${orderNo}`, method: 'get' })
}
export function shipOrder(orderNo, data) {
  return request({ url: `/admin/orders/${orderNo}/ship`, method: 'post', data })
}
export function approveRefund(orderNo) {
  return request({ url: `/admin/orders/${orderNo}/refund/approve`, method: 'post' })
}
export function rejectRefund(orderNo, data) {
  return request({ url: `/admin/orders/${orderNo}/refund/reject`, method: 'post', data })
}
