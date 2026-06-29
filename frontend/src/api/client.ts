import axios from 'axios';

// API base: 使用相对路径 /api/v1
// 适用于所有同源部署场景：localhost / ngrok / 服务器
// 后端通过 FastAPI 托管前端 dist，前后端同源
//
// 如果单独部署前端到 GitHub Pages 等静态托管，
// 取消下面注释并替换为实际后端地址：
// const API_BASE = 'https://your-backend.com/api/v1'
const API_BASE = '/api/v1'

const apiClient = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json',
  },
});

apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('access_token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      const isLoginRequest = error.config?.url?.includes('/auth/login');
      if (!isLoginRequest) {
        localStorage.removeItem('access_token');
        window.location.href = '/login';
      }
    }
    return Promise.reject(error);
  }
);

export default apiClient;
