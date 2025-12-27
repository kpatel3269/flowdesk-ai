export const API_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export type Token = { access_token: string; token_type: string };

export async function apiFetch(path: string, opts: RequestInit = {}, token?: string) {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(opts.headers as any),
  };
  if (token) headers["Authorization"] = `Bearer ${token}`;
  const res = await fetch(`${API_URL}${path}`, { ...opts, headers, cache: "no-store" as any });
  if (!res.ok) {
    const txt = await res.text();
    throw new Error(txt || `Request failed: ${res.status}`);
  }
  if (res.status === 204) return null;
  return res.json();
}
