/**
 * Extracts the exact real duration from a video File or Blob using HTML5 Video loadedmetadata.
 * Returns formatted "mm:ss" string (e.g. 5 seconds -> "00:05", 85 seconds -> "01:25").
 */
export function getVideoDuration(file) {
  return new Promise((resolve) => {
    try {
      const video = document.createElement('video');
      video.preload = 'metadata';
      const objUrl = URL.createObjectURL(file);

      video.onloadedmetadata = function () {
        URL.revokeObjectURL(objUrl);
        const durationSec = Math.round(video.duration || 0);
        const mins = Math.floor(durationSec / 60);
        const secs = durationSec % 60;
        const formatted = `${String(mins).padStart(2, '0')}:${String(secs).padStart(2, '0')}`;
        resolve(formatted);
      };

      video.onerror = function () {
        URL.revokeObjectURL(objUrl);
        resolve('00:05');
      };

      video.src = objUrl;
    } catch (e) {
      resolve('00:05');
    }
  });
}

/**
 * Resolves any image/avatar/media path into a browser-loadable URL using API_URL for /uploads or /api paths,
 * while preserving Vercel public static paths (/images/, /assets/) and external URLs.
 */
export function resolveMediaUrl(url, apiUrl = '') {
  if (!url) return '';
  const trimmed = String(url).trim();
  if (!trimmed) return '';
  if (
    trimmed.startsWith('http://') ||
    trimmed.startsWith('https://') ||
    trimmed.startsWith('blob:') ||
    trimmed.startsWith('data:')
  ) {
    return trimmed;
  }
  if (trimmed.startsWith('/images/') || trimmed.startsWith('/assets/')) {
    return trimmed;
  }
  const base = String(apiUrl || '').replace(/\/+$/, '');
  if (!base) return trimmed.startsWith('/') ? trimmed : `/${trimmed}`;
  return `${base}${trimmed.startsWith('/') ? '' : '/'}${trimmed}`;
}

/**
 * Resolves any video URL (Cloudinary, local /uploads, /api/media/telegram, or legacy raw Telegram file_id)
 * into a playable URL for <video>.
 */
export function resolveVideoUrl(url, apiUrl) {
  if (!url) return '';
  const trimmed = String(url).trim();
  if (!trimmed) return '';
  if (trimmed.startsWith('http://') || trimmed.startsWith('https://') || trimmed.startsWith('blob:')) {
    return trimmed;
  }
  // Eski bazada qolib ketgan sof Telegram file_id (masalan BAACAgIAAxk...)
  if (!trimmed.includes('/') && !trimmed.includes('.') && trimmed.length >= 15) {
    return `${apiUrl}/api/media/telegram/${trimmed}`;
  }
  return resolveMediaUrl(trimmed, apiUrl);
}

/**
 * Returns true when URL points to an external webpage (YouTube/Telegram/Instagram) rather than a raw video stream.
 */
export function isExternalPageVideo(url) {
  if (!url) return false;
  const lower = String(url).toLowerCase();
  return (
    lower.includes('youtube.com') ||
    lower.includes('youtu.be') ||
    lower.includes('t.me/') ||
    lower.includes('instagram.com') ||
    lower.includes('tiktok.com')
  );
}

/**
 * Builds a clean readable video title even if user did not enter one or phone saved a numeric filename.
 */
export function buildVideoTitle(customTitle, filename) {
  const manual = (customTitle || '').trim();
  if (manual) return manual;

  const rawStem = (filename || '').replace(/\.[^/.]+$/, '').trim();
  const cleaned = rawStem.replace(/[_-]+/g, ' ').trim();
  const isGeneric =
    !cleaned ||
    /^\d+$/.test(cleaned) ||
    /^(vid|video|img|mov|pxl|rpreplay|screen[\s_]?recording|1000\d+)[\d\s_-]*$/i.test(cleaned);

  if (isGeneric) {
    const d = new Date();
    const dd = String(d.getDate()).padStart(2, '0');
    const mm = String(d.getMonth() + 1).padStart(2, '0');
    const yyyy = d.getFullYear();
    return `Mahorat videosi (${dd}.${mm}.${yyyy})`;
  }
  return cleaned;
}
