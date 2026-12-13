const API_BASE =
  import.meta.env.VITE_API_BASE_URL || "http://localhost:8000";

export function resolveMediaUrl(url) {
  if (!url) return "";
  if (url.startsWith("http://") || url.startsWith("https://")) {
    return url;
  }
  const normalizedPath = url.startsWith("/") ? url : `/${url}`;
  return `${API_BASE}${normalizedPath}`;
}