"use client";

export function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("flowdesk_token");
}

export function setToken(token: string) {
  localStorage.setItem("flowdesk_token", token);
}

export function clearToken() {
  localStorage.removeItem("flowdesk_token");
}
