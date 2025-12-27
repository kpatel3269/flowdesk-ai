"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { apiFetch } from "@/lib/api";
import { getToken } from "@/lib/auth";

export default function TicketDetail({ params }: { params: { id: string } }) {
  const token = useMemo(() => getToken() || "", []);
  const [me, setMe] = useState<any>(null);
  const [t, setT] = useState<any>(null);
  const [workflows, setWorkflows] = useState<any[]>([]);
  const [decision, setDecision] = useState("approved");
  const [comment, setComment] = useState("");
  const [err, setErr] = useState("");

  async function load() {
    const u = await apiFetch("/users/me", {}, token);
    setMe(u);
    const ticket = await apiFetch(`/tickets/${params.id}`, {}, token);
    setT(ticket);
    const wfs = await apiFetch("/workflows", {}, token);
    setWorkflows(wfs);
  }

  useEffect(() => {
    load().catch((e) => setErr(e.message || String(e)));
  }, []);

  async function attachWorkflow(workflow_id: number) {
    await apiFetch(`/tickets/${params.id}`, { method: "PATCH", body: JSON.stringify({ workflow_id }) }, token);
    await load();
  }

  async function approve() {
    await apiFetch(`/tickets/${params.id}/approve`, { method: "POST", body: JSON.stringify({ decision, comment }) }, token);
    await load();
  }

  async function advance() {
    await apiFetch(`/tickets/${params.id}/advance`, { method: "POST" }, token);
    await load();
  }

  if (!t) return (
    <div className="container">
      <p><small>{err || "Loading..."}</small></p>
      <Link href="/tickets">Back</Link>
    </div>
  );

  return (
    <div className="container">
      <div className="nav">
        <Link href="/">Home</Link>
        <Link href="/tickets">Tickets</Link>
        <Link href="/workflows">Workflows</Link>
      </div>

      <h1 style={{ marginBottom: 6 }}>#{t.id} — {t.title}</h1>
      <p className="badge">{t.status}</p>{" "}
      <p className="badge">{t.category}</p>{" "}
      <p className="badge">{t.priority}</p>

      <div className="row">
        <div className="col card">
          <h2>Description</h2>
          <p><small>{t.description}</small></p>
        </div>

        <div className="col card">
          <h2>Workflow</h2>
          <small>Agents/admin can attach a workflow, approve steps, and advance.</small>
          <hr />
          <p><small>workflow_id: {t.workflow_id ?? "none"} · current_step_id: {t.current_step_id ?? "none"}</small></p>

          {me?.role !== "requester" ? (
            <>
              <label>Attach workflow</label>
              <select onChange={(e) => attachWorkflow(Number(e.target.value))} value={t.workflow_id ?? ""}>
                <option value="" disabled>Select a workflow</option>
                {workflows.map((wf) => <option key={wf.id} value={wf.id}>{wf.name}</option>)}
              </select>

              <hr />

              <label>Approval decision</label>
              <select value={decision} onChange={(e) => setDecision(e.target.value)}>
                <option value="approved">approved</option>
                <option value="rejected">rejected</option>
              </select>
              <div style={{ height: 8 }} />
              <label>Comment</label>
              <input value={comment} onChange={(e) => setComment(e.target.value)} placeholder="optional" />
              <div style={{ height: 12 }} />
              <div className="row">
                <button className="col" onClick={approve}>Submit approval</button>
                <button className="col secondary" onClick={advance}>Advance step</button>
              </div>
            </>
          ) : (
            <p><small>Requesters can view progress here.</small></p>
          )}
        </div>
      </div>

      {err ? <p><small>{err}</small></p> : null}
    </div>
  );
}
