"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { apiFetch } from "@/lib/api";
import { getToken } from "@/lib/auth";

export default function DocsPage() {
  const token = useMemo(() => getToken() || "", []);
  const [me, setMe] = useState<any>(null);
  const [docs, setDocs] = useState<any[]>([]);
  const [title, setTitle] = useState("New Policy");
  const [tags, setTags] = useState("policy");
  const [content, setContent] = useState("Write your internal policy or FAQ here...");
  const [err, setErr] = useState("");

  async function load() {
    const u = await apiFetch("/users/me", {}, token);
    setMe(u);
    const d = await apiFetch("/docs", {}, token);
    setDocs(d);
  }

  useEffect(() => { load().catch((e) => setErr(e.message || String(e))); }, []);

  async function create() {
    setErr("");
    await apiFetch("/docs", { method: "POST", body: JSON.stringify({ title, tags, content }) }, token);
    await load();
    alert("Doc added");
  }

  return (
    <div className="container">
      <div className="row" style={{ alignItems: "center", justifyContent: "space-between" }}>
        <h1 style={{ margin: 0 }}>Docs</h1>
        <div className="nav">
          <Link href="/">Home</Link>
          <Link href="/tickets">Tickets</Link>
          <Link href="/dashboard">Dashboard</Link>
          <Link href="/workflows">Workflows</Link>
        </div>
      </div>

      {err ? <p><small>{err}</small></p> : null}

      <div className="row">
        <div className="col card">
          <h2>Add a doc</h2>
          <small>Admin/agent only. Used for “doc hints” during triage.</small>
          <hr />
          <label>Title</label>
          <input value={title} onChange={(e) => setTitle(e.target.value)} />
          <div style={{ height: 8 }} />
          <label>Tags</label>
          <input value={tags} onChange={(e) => setTags(e.target.value)} />
          <div style={{ height: 8 }} />
          <label>Content</label>
          <textarea value={content} onChange={(e) => setContent(e.target.value)} />
          <div style={{ height: 12 }} />
          <button onClick={create} disabled={me?.role === "requester"}>Create</button>
        </div>

        <div className="col card">
          <h2>All docs</h2>
          <hr />
          <div style={{ display: "grid", gap: 10 }}>
            {docs.map((d) => (
              <div key={d.id} className="card">
                <strong>{d.title}</strong>
                <p><small>Tags: {d.tags}</small></p>
                <p><small>{d.content.slice(0, 220)}{d.content.length > 220 ? "..." : ""}</small></p>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
