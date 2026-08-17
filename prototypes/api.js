const API_BASE = 'http://localhost:8000/api/v1';

async function fetchAPI(endpoint, options = {}) {
  const token = localStorage.getItem('admin_token');
  const headers = {
    'Content-Type': 'application/json',
    ...options.headers,
  };

  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }

  const response = await fetch(`${API_BASE}${endpoint}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    let errMessage = '请求失败';
    try {
      const errData = await response.json();
      errMessage = errData.detail || errMessage;
    } catch(e) {}
    throw new Error(errMessage);
  }

  return response.json();
}
