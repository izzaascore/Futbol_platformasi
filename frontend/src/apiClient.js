import { API_URL } from './config';

const DEFAULT_TIMEOUT_MS = 15000;

export class ApiError extends Error {
  constructor(message, status = 0, data = null) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.data = data;
  }
}

export async function apiRequest(path, options = {}) {
  const controller = options.signal ? null : new AbortController();
  const signal = options.signal || controller?.signal;
  const timeoutId = controller
    ? window.setTimeout(() => controller.abort(), options.timeoutMs || DEFAULT_TIMEOUT_MS)
    : null;

  const token = localStorage.getItem('token') || localStorage.getItem('adminToken');
  const headers = new Headers(options.headers || {});
  if (token) headers.set('Authorization', `Bearer ${token}`);
  if (options.body && !headers.has('Content-Type')) headers.set('Content-Type', 'application/json');

  try {
    const response = await fetch(`${API_URL}${path}`, {
      ...options,
      headers,
      signal,
    });
    const contentType = response.headers.get('content-type') || '';
    const data = contentType.includes('application/json')
      ? await response.json().catch(() => null)
      : await response.text().catch(() => null);

    if (!response.ok) {
      throw new ApiError(
        data?.detail || data?.message || `Server ${response.status} javob qaytardi`,
        response.status,
        data,
      );
    }
    return data;
  } catch (error) {
    if (error?.name === 'AbortError') {
      throw new ApiError('So‘rov vaqti tugadi. Qayta urinib ko‘ring.', 408);
    }
    if (error instanceof ApiError) throw error;
    throw new ApiError('Server bilan aloqa o‘rnatib bo‘lmadi.', 0);
  } finally {
    if (timeoutId) window.clearTimeout(timeoutId);
  }
}
