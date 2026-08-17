import { request } from '@/utils/request'

export function getProducts(params) {
  return request({
    url: '/products',
    method: 'GET',
    data: params
  })
}

export function getProductDetail(id) {
  return request({
    url: `/products/${id}`,
    method: 'GET'
  })
}
