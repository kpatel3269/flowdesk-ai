"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { apiFetch } from "@/lib/api";
import { getToken } from "@/lib/auth";

type Ticket = any;

export default function TicketsPage() {
  const token = useMemo(() => getToken() || "", []);
  const [me, setMe] = useState<any>(null);
  const [tickets, setTickets] = useState<Ticket[]>([]);
  const [title, setTitle] = useState("");
  const [desc, setDesc] = useState("");
  const [triage, setTriage] = useState<any>(null);
  const [err, setErr] = useState("");

  async function load() {
    const u = await apiFetch("/users/me", {}, token);
    setMe(u);
    const t = await apiFetch("/tickets", {}, token);
    setTickets(t);
  }

  useEffect(() => {
    if (!token) return;
    load().catch((e) => setErr(e.message || String(e)));
  }, [token]);

  async function createTicket() {
    setErr("");
    const t = await apiFetch("/tickets", { method: "POST", body: JSON.stringify({ title, description: desc }) }, token);
    setTitle("");
    setDesc("");
    setTriage(null);
    await load();
    alert(`Created ticket #${t.id}`);
  }

  async function runTriage() {
    setErr("");
    const r = await apiFetch("/ai/triage", { method: "POST", body: JSON.stringify({ text: desc || title }) }, token);
    setTriage(r);
  }

  async function applyTriageTo(ticketId: number) {
    setErr("");
    if (!triage) return;
    await apiFetch(`/tickets/${ticketId}`, {
      method: "PATCH",
      body: JSON.stringify({
        category: triage.category,
        priority: triage.priority,
        title: triage.suggested_title,
        workflow_id: triage.suggested_workflow_id,
      }),
    }, token);
    await load();
    alert("Applied triage + attached workflow (agent/admin only).");
  }

  return (
    <div className="container">
      <div className="row" style={{ alignItems: "center", justifyContent: "space-between" }}>
        <h1 style={{ margin: 0 }}>Tickets</h1>
        <div className="nav">
          <Link href="/">Home</Link>
          <Link href="/dashboard">Dashboard</Link>
          <Link href="/workflows">Workflows</Link>
          <Link href="/docs">Docs</Link>
        </div>
      </div>

      {err ? <p><small>{err}</small></p> : null}

      <div className="row">
        <div className="col card">
          <h2>Create a ticket</h2>
          <label>Title</label>
          <input value={title} onChange={(e) => setTitle(e.target.value)} placeholder="e.g., Need access to Tableau" />
          <div style={{ height: 10 }} />
          <label>Description (messy input is fine)</label>
          <textarea value={desc} onChange={(e) => setDesc(e.target.value)} placeholder="Explain the request..." />
          <div style={{ height: 12 }} />
          <div className="row">
            <button className="col" onClick={createTicket}>Create</button>
            <button className="col secondary" onClick={runTriage}>AI Triage</button>
          </div>

          {triage ? (
            <>
              <hr />
              <h3>AI suggestion</h3>
              <p className="badge">Category: {triage.category}</p>{" "}
              <p className="badge">Priority: {triage.priority}</p>
              <p><small>Suggested title:</small><br />{triage.suggested_title}</p>
              <p><small>Suggested response:</small><br />{triage.suggested_response}</p>
              {triage.citations?.length ? (
                <p><small>Doc hints:</small><br />{triage.citations.map((c: any) => c.title).join(", ")}</p>
              ) : <p><small>No doc hints found.</small></p>}
              <small>Tip: agents/admin can apply triage to an existing ticket to attach a workflow.</small>
            </>
          ) : null}
        </div>

        <div className="col card">
          <h2>My tickets</h2>
          <small>Requesters see only their tickets. Agents/admin see all.</small>
          <hr />
          <div style={{ display: "grid", gap: 10 }}>
            {tickets.map((t) => (
              <div key={t.id} className="card">
                <div style={{ display: "flex", justifyContent: "space-between", gap: 10 }}>
                  <strong>#{t.id} — {t.title}</strong>
                  <span className="badge">{t.status}</span>
                </div>
                <small>{t.category} · {t.priority}</small>
                <p style={{ marginBottom: 6 }}><small>{t.description}</small></p>
                <div className="row">
                  <Link className="col" href={`/tickets/${t.id}`}>Open</Link>
                  {triage && me?.role !== "requester" ? (
                    <button className="col" onClick={() => applyTriageTo(t.id)}>Apply triage</button>
                  ) : null}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
