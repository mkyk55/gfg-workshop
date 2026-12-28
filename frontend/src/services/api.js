const API_URL = (import.meta.env.VITE_API_URL || 'http://127.0.0.1:8000').replace(/\/$/, '');

async function request(path, { token, body, ...options } = {}) {
  const headers = new Headers(options.headers);
  if (token) headers.set('Authorization', `Bearer ${token}`);
  if (body && !(body instanceof FormData)) {
    headers.set('Content-Type', 'application/json');
    body = JSON.stringify(body);
  }
  let response;
  try {
    response = await fetch(`${API_URL}${path}`, { ...options, headers, body });
  } catch {
    throw new Error('Could not reach the server. Check that the backend is running.');
  }
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const message = typeof data.detail === 'string' ? data.detail : 'Please check your input and try again.';
    throw new Error(message);
  }
  return data;
}

export const api = {
  signUp: (email, password) => request('/api/auth/signup', { method: 'POST', body: { email, password } }),
  signIn: (email, password) => request('/api/auth/signin', { method: 'POST', body: { email, password } }),
  documents: (token) => request('/api/documents', { token }),
  upload: (token, file) => {
    const form = new FormData();
    form.append('file', file);
    return request('/api/documents', { method: 'POST', token, body: form });
  },
  ask: (token, question) => request('/api/questions', { method: 'POST', token, body: { question } }),
};
