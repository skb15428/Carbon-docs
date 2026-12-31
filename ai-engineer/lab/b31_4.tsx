// Purpose: showing tool steps in the chat: tool_start and tool_end events become a line the user can read (“Checking order KH-2026-88892…”, then “Order found” or “Couldn’t reach the courier”), shown before any words of the answer. Measured: how soon the user sees something, with and without the steps, and what a failed tool looks like.
import { spawn } from "node:child_process";
import { JSDOM } from "jsdom";
import React, { useEffect, useState } from "react";
const dom = new JSDOM("<!doctype html><body></body>", { url: "http://localhost/" });
Object.assign(globalThis, { window: dom.window, document: dom.window.document, IS_REACT_ACT_ENVIRONMENT: true });
const { render, screen, waitFor } = await import("@testing-library/react");

type Ev = { type: "token"; text: string } | { type: "tool_start"; id: string; name: string; args: Record<string, string> }
  | { type: "tool_end"; id: string; ok: boolean; result: string } | { type: "done" };
type Step = { id: string; label: string; state: "running" | "done" | "failed"; detail?: string; ms?: number; t0: number };
const LABELS: Record<string, (a: Record<string, string>) => string> = {           // people read words, not function names and JSON
  track_order: (a) => `Checking order ${a.order_id}`,
};
function Reply({ message, failTool, showSteps }: { message: string; failTool: boolean; showSteps: boolean }) {
  const [steps, setSteps] = useState<Step[]>([]); const [text, setText] = useState("");
  useEffect(() => {                                                              // start the stream once; stop it if the view goes away
    const ctrl = new AbortController();
    void (async () => {
      const res = await fetch("http://127.0.0.1:8763/api/chat", { method: "POST", body: JSON.stringify({ message, fail_tool: failTool }), signal: ctrl.signal });
      const reader = res.body!.getReader(); const dec = new TextDecoder(); let buf = "";
      for (;;) { const { done, value } = await reader.read(); if (done) break; buf += dec.decode(value, { stream: true });
        let c: number; while ((c = buf.indexOf("\n\n")) >= 0) { const e = JSON.parse(buf.slice(6, c)) as Ev; buf = buf.slice(c + 2);
          if (e.type === "tool_start") setSteps((s) => [...s, { id: e.id, label: (LABELS[e.name] ?? (() => `Using ${e.name}`))(e.args), state: "running", t0: performance.now() }]);
          if (e.type === "tool_end") setSteps((s) => s.map((x) => x.id === e.id ? { ...x, state: e.ok ? "done" : "failed", detail: e.result, ms: performance.now() - x.t0 } : x));
          if (e.type === "token") setText((t) => t + e.text); } }
    })().catch(() => {});
    return () => ctrl.abort();
  }, [message, failTool]);
  const icon = { running: "⏳", done: "✓", failed: "✗" };
  return (
    <section>
      {showSteps && <ol aria-label="steps">{steps.map((s) => <li key={s.id} data-state={s.state}>{icon[s.state]} {s.label}{s.state === "running" ? "…" : `: ${s.detail} (${s.ms!.toFixed(0)} ms)`}</li>)}</ol>}
      <p aria-live="polite">{text.trimEnd()}</p>
    </section>
  );
}
const server = spawn("python3", [`${process.env.PYTHONPATH}/chatserver.py`, "8763"], { stdio: "ignore" });
for (;;) { try { await fetch("http://127.0.0.1:8763/api/chat", { method: "POST", body: "{}" }); break; } catch { await new Promise((r) => setTimeout(r, 100)); } }
const visible = () => (screen.queryAllByRole("listitem").map((l) => l.textContent).join(" | ") + " " + (document.querySelector("p")?.textContent ?? "")).trim();
for (const showSteps of [true, false]) {
  const t0 = performance.now(); const v = render(<Reply message="Where is KH-2026-88892?" failTool={false} showSteps={showSteps} />);
  await waitFor(() => { if (!visible()) throw new Error("nothing yet"); }, { timeout: 5000, interval: 2 });
  console.log(`${showSteps ? "with tool steps   " : "without tool steps"}: first thing on screen after ${(performance.now() - t0).toFixed(0)} ms: “${visible().slice(0, 50)}”`);
  await waitFor(() => { if (!visible().includes("close.")) throw new Error("not done"); }, { timeout: 5000 });
  if (showSteps) console.log(`  when done: ${screen.getAllByRole("listitem").map((l) => l.textContent).join("")}`);
  v.unmount();
}
const v = render(<Reply message="Where is KH-2026-30981?" failTool={true} showSteps={true} />);
await waitFor(() => { if (!visible().includes("hour.")) throw new Error("not done"); }, { timeout: 5000 });
console.log(`\na failing tool: ${screen.getAllByRole("listitem").map((l) => `${l.textContent} [${l.getAttribute("data-state")}]`).join("")}`);
console.log(`  the answer says so: “${document.querySelector("p")!.textContent}”`);
v.unmount(); server.kill();
