
const API_URL = process.env.NEXT_PUBLIC_API_URL;

let refreshPromise: Promise<string | null> | null = null;

function clearSession() {
  sessionStorage.removeItem("access_token");
  sessionStorage.removeItem("user");
  window.dispatchEvent(new Event("auth:unauthorized"));
}

async function refreshAccessToken(): Promise<string | null> {
  try {
    const response = await fetch(`${API_URL}/auth/refresh`, {
      method: "POST",
      credentials: "include",
    });

    if (!response.ok) {
      return null;
    }

    const data = await response.json();

    sessionStorage.setItem("access_token", data.access_token);

    return data.access_token;
  } catch {
    return null;
  }
}

export async function apiRequest(
  endpoint: string,
  options: RequestInit = {},
  retry = true,
): Promise<Response> {
  const token = sessionStorage.getItem("access_token");
  const headers = new Headers(options.headers);

  if (options.body && !headers.has("Content-Type")) {
    headers.set("Content-Type", "application/json");
  }

  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(`${API_URL}${endpoint}`, {
    ...options,
    headers,
    credentials: "include",
  });

  const excludedEndpoints = [
    "/auth/login",
    "/auth/register",
    "/auth/refresh",
    "/auth/logout",
  ];

  if (
    response.status !== 401 ||
    !retry ||
    excludedEndpoints.includes(endpoint)
  ) {
    return response;
  }

  // Share one refresh request when multiple API calls fail together.
  if (!refreshPromise) {
    refreshPromise = refreshAccessToken();
  }

  const newToken = await refreshPromise;
  refreshPromise = null;

  if (!newToken) {
    clearSession();
    return response;
  }

  // Retry the original request with the new access token.
  const retryHeaders = new Headers(options.headers);
  retryHeaders.set("Authorization", `Bearer ${newToken}`);

  if (options.body && !retryHeaders.has("Content-Type")) {
    retryHeaders.set("Content-Type", "application/json");
  }

  const retryResponse = await fetch(`${API_URL}${endpoint}`, {
    ...options,
    headers: retryHeaders,
    credentials: "include",
  });

  if (retryResponse.status === 401) {
    clearSession();
  }

  return retryResponse;
}
