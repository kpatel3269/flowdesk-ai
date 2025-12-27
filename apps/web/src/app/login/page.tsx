"use client";

import { useState } from "react";
import { apiFetch } from "@/lib/api";
import { setToken } from "@/lib/auth";
import Link from "next/link";

export default function LoginPage() {
  const [email, setEmail] = useState("admin@flowdesk.local");
  const [password, setPassword] = useState("admin123");
  const [err, setErr] = useState("");

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setErr("");
    try {
      const data = await apiFetch("/auth/login", {
        method: "POST",
        body: JSON.stringify({ email, password }),
      });
      setToken(data.access_token);
      location.href = "/";
    } catch (e: any) {
      setErr(e.message || String(e));
    }
  }

  return (
    <div className="container">
      <div className="card" style={{ maxWidth: 520, margin: "0 auto" }}>
        <h1>Login</h1>
        <form onSubmit={onSubmit}>
          <label>Email</label>
          <input value={email} onChange={(e) => setEmail(e.target.value)} />
          <div style={{ height: 10 }} />
          <label>Password</label>
          <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} />
          <div style={{ height: 14 }} />
          <button type="submit">Sign in</button>
          {err ? <p><small>{err}</small></p> : <p><small>Use the seeded admin or register a requester in the API docs.</small></p>}
        </form>
        <hr />
        <Link href="/">Back</Link>
      </div>
    </div>
  );
}
