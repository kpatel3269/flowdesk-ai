"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { apiFetch } from "@/lib/api";
import { getToken } from "@/lib/auth";

type Step = { order: number; title: string; step_type: string; required_role: string; config: any };

export default function WorkflowsPage() {
  const token = useMemo(() => getToken() || "", []);
  const [me, setMe] = useState<any>(null);
  const [workflows, setWorkflows] = useState<any[]>([]);
  const [name, setName] = useState("New Workflow");
  const [desc, setDesc] = useState("Approval then fulfillment.");
  const [steps, setSteps] = useState<Step[]>([
    { order: 1, title: "Approval", step_type: "approval", required_role: "agent", config: { note: "Validate request" } },
    { order: 2, title: "Fulfillment", step_type: "fulfillment", required_role: "agent", config: { checklist: ["Do work", "Confirm"] } },
  ]);
  const [err, setErr] = useState("");

  async function load() {
    const u = await apiFetch("/users/me", {}, token);
    setMe(u);
    const w = await apiFetch("/workflows", {}, token);
    setWorkflows(w);
  }

  useEffect(() => { load().catch((e) => setErr(e.message || String(e))); }, []);

  function addStep() {
    const next = steps.length + 1;
    setSteps([...steps, { order: next, title: `Step ${next}`, step_type: "approval", required_role: "agent", config: {} }]);
  }

  async function create() {
    setErr("");
    try {
      await apiFetch("/workflows", { method: "POST", body: JSON.stringify({ name, description: desc, steps }) }, token);
      await load();
      alert("Workflow created");
    } catch (e: any) {
      setErr(e.message || String(e));
    }
  }

  return (
    <div className="container">
      <div className="row" style={{ alignItems: "center", justifyContent: "space-between" }}>
        <h1 style={{ margin: 0 }}>Workflows</h1>
        <div className="nav">
          <Link href="/">Home</Link>
          <Link href="/tickets">Tickets</Link>
          <Link href="/dashboard">Dashboard</Link>
          <Link href="/docs">Docs</Link>
        </div>
      </div>

      {err ? <p><small>{err}</small></p> : null}

      <div className="row">
        <div className="col card">
          <h2>Create workflow</h2>
          <small>Admin/agent only.</small>
          <hr />
          <label>Name</label>
          <input value={name} onChange={(e) => setName(e.target.value)} />
          <div style={{ height: 8 }} />
          <label>Description</label>
          <input value={desc} onChange={(e) => setDesc(e.target.value)} />
          <hr />
          <h3>Steps</h3>
          <div style={{ display: "grid", gap: 10 }}>
            {steps.map((s, idx) => (
              <div key={idx} className="card">
                <div className="row">
                  <div className="col">
                    <label>Order</label>
                    <input value={s.order} onChange={(e) => {
                      const v = Number(e.target.value);
                      const copy = [...steps]; copy[idx].order = v; setSteps(copy);
                    }} />
                  </div>
                  <div className="col">
                    <label>Title</label>
                    <input value={s.title} onChange={(e) => {
                      const copy = [...steps]; copy[idx].title = e.target.value; setSteps(copy);
                    }} />
                  </div>
                </div>
                <div className="row">
                  <div className="col">
                    <label>Type</label>
                    <select value={s.step_type} onChange={(e) => {
                      const copy = [...steps]; copy[idx].step_type = e.target.value; setSteps(copy);
                    }}>
                      <option value="approval">approval</option>
                      <option value="fulfillment">fulfillment</option>
                      <option value="info">info</option>
                    </select>
                  </div>
                  <div className="col">
                    <label>Required role</label>
                    <select value={s.required_role} onChange={(e) => {
                      const copy = [...steps]; copy[idx].required_role = e.target.value; setSteps(copy);
                    }}>
                      <option value="agent">agent</option>
                      <option value="admin">admin</option>
                    </select>
                  </div>
                </div>
                <label>Config (JSON)</label>
                <textarea value={JSON.stringify(s.config, null, 2)} onChange={(e) => {
                  const copy = [...steps];
                  try { copy[idx].config = JSON.parse(e.target.value || "{}"); }
                  catch { /* ignore invalid json while typing */ }
                  setSteps(copy);
                }} />
              </div>
            ))}
          </div>
          <div style={{ height: 12 }} />
          <div className="row">
            <button className="col secondary" onClick={addStep}>Add step</button>
            <button className="col" onClick={create} disabled={me?.role === "requester"}>Create workflow</button>
          </div>
        </div>

        <div className="col card">
          <h2>Existing workflows</h2>
          <small>Used when routing tickets.</small>
          <hr />
          <div style={{ display: "grid", gap: 10 }}>
            {workflows.map((wf) => (
              <div key={wf.id} className="card">
                <strong>{wf.name}</strong>
                <p style={{ marginTop: 6 }}><small>{wf.description}</small></p>
                <small>Steps: {wf.steps?.map((s: any) => `${s.order}:${s.title}(${s.step_type})`).join(" → ")}</small>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
