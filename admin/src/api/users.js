import request from '@/utils/request'

export function getUsers(params) {
  return request({ url: '/admin/users', method: 'get', params })
}
export function disableUser(id) {
  return request({ url: `/admin/users/${id}/disable`, method: 'post' })
}
export function enableUser(id) {
  return request({ url: `/admin/users/${id}/enable`, method: 'post' })
}
