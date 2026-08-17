import request from '@/utils/request'

export function getBanners() {
  return request({ url: '/admin/banners', method: 'get' })
}
export function createBanner(data) {
  return request({ url: '/admin/banners', method: 'post', data })
}
export function updateBanner(id, data) {
  return request({ url: `/admin/banners/${id}`, method: 'put', data })
}
export function deleteBanner(id) {
  return request({ url: `/admin/banners/${id}`, method: 'delete' })
}
