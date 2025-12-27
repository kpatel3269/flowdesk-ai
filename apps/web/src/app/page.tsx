"use client";

import { useEffect, useState } from "react";
import { apiFetch } from "@/lib/api";
import { getToken, clearToken } from "@/lib/auth";
import Link from "next/link";

export default function Home() {
  const [me, setMe] = useState<any>(null);
  const [err, setErr] = useState<string>("");

  useEffect(() => {
    const token = getToken();
    if (!token) return;
    apiFetch("/users/me", {}, token)
      .then(setMe)
      .catch((e) => setErr(String(e.message || e)));
  }, []);

  return (
    <div className="container">
      <div className="row" style={{ alignItems: "center", justifyContent: "space-between" }}>
        <h1 style={{ margin: 0 }}>FlowDesk AI</h1>
        <div className="nav">
          <Link href="/">Home</Link>
          <Link href="/dashboard">Dashboard</Link>
          <Link href="/tickets">Tickets</Link>
          <Link href="/workflows">Workflows</Link>
          <Link href="/docs">Docs</Link>
        </div>
      </div>

      <p className="badge">AI triage + multi-step workflows + audit trail</p>

      {!me ? (
        <div className="card">
          <h2>Login</h2>
          <p><Link href="/login">Go to login →</Link></p>
          {err ? <small>{err}</small> : <small>Tip: default admin is in README.</small>}
        </div>
      ) : (
        <div className="card">
          <h2>Welcome, {me.name}</h2>
          <p><small>Role: {me.role}</small></p>
          <div className="row">
            <Link className="col card" href="/tickets">
              <h3>Tickets</h3>
              <small>Create + triage + route requests</small>
            </Link>
            <Link className="col card" href="/dashboard">
              <h3>Dashboard</h3>
              <small>Counts + priority distribution</small>
            </Link>
            <Link className="col card" href="/workflows">
              <h3>Workflows</h3>
              <small>Build approval + fulfillment steps</small>
            </Link>
          </div>
          <hr />
          <button className="secondary" onClick={() => { clearToken(); location.href = "/login"; }}>
            Logout
          </button>
        </div>
      )}
    </div>
  );
}
