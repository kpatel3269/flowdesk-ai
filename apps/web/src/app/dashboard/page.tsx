"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { apiFetch } from "@/lib/api";
import { getToken } from "@/lib/auth";
import { BarChart, Bar, XAxis, YAxis, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from "recharts";

export default function DashboardPage() {
  const token = useMemo(() => getToken() || "", []);
  const [summary, setSummary] = useState<any>(null);
  const [err, setErr] = useState("");

  useEffect(() => {
    apiFetch("/dashboard/summary", {}, token)
      .then(setSummary)
      .catch((e) => setErr(e.message || String(e)));
  }, []);

  const statusData = useMemo(() => {
    if (!summary) return [];
    return Object.entries(summary.by_status || {}).map(([name, value]) => ({ name, value }));
  }, [summary]);

  const priorityData = useMemo(() => {
    if (!summary) return [];
    return Object.entries(summary.by_priority || {}).map(([name, value]) => ({ name, value }));
  }, [summary]);

  return (
    <div className="container">
      <div className="row" style={{ alignItems: "center", justifyContent: "space-between" }}>
        <h1 style={{ margin: 0 }}>Dashboard</h1>
        <div className="nav">
          <Link href="/">Home</Link>
          <Link href="/tickets">Tickets</Link>
          <Link href="/workflows">Workflows</Link>
          <Link href="/docs">Docs</Link>
        </div>
      </div>

      {err ? <p><small>{err}</small></p> : null}

      {!summary ? (
        <p><small>Loading...</small></p>
      ) : (
        <>
          <div className="row">
            <div className="col card">
              <h2>Total tickets</h2>
              <p style={{ fontSize: 44, margin: 0, fontWeight: 800 }}>{summary.total}</p>
              <small>Created last 7 days: {summary.created_last_7d}</small>
            </div>
            <div className="col card">
              <h2>Status distribution</h2>
              <div style={{ width: "100%", height: 260 }}>
                <ResponsiveContainer>
                  <BarChart data={statusData}>
                    <XAxis dataKey="name" />
                    <YAxis allowDecimals={false} />
                    <Tooltip />
                    <Bar dataKey="value" />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>

          <div className="row">
            <div className="col card">
              <h2>Priority breakdown</h2>
              <div style={{ width: "100%", height: 280 }}>
                <ResponsiveContainer>
                  <PieChart>
                    <Pie data={priorityData} dataKey="value" nameKey="name" outerRadius={110} />
                    <Tooltip />
                  </PieChart>
                </ResponsiveContainer>
              </div>
              <small>Tip: create more tickets and re-check to see charts change.</small>
            </div>
            <div className="col card">
              <h2>What this proves</h2>
              <ul>
                <li><small>Dashboards + charts (real product analytics feel)</small></li>
                <li><small>RBAC-protected API endpoints</small></li>
                <li><small>Dockerized environment: Postgres + Redis + services</small></li>
              </ul>
              <p><small>If you’re a requester, this page is blocked (403) — login as admin/agent.</small></p>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
