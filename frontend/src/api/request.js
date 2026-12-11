import axios from 'axios'

// 统一请求封装：baseURL 走 Vite proxy → http://localhost:8080/api
const request = axios.create({
  baseURL: '/api',
  timeout: 10000
})

// 响应拦截：后端统一 Result{code,message,data}，成功直接返回 data
request.interceptors.response.use(
  (res) => {
    const { code, message, data } = res.data
    if (code === 200) {
      return data
    }
    return Promise.reject(new Error(message || '接口返回异常'))
  },
  (err) => Promise.reject(err)
)

export default request