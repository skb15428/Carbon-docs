// Purpose: a chat screen in React: messages, a reply that grows as tokens stream in, Send disabled while busy and a Stop button that aborts the stream. Rendered in a headless DOM against the real chat backend, then the number of renders measured with one state update per token against updates batched every 50 ms.
import { spawn } from "node:child_process";
import { JSDOM } from "jsdom";
import React, { Profiler, useRef, useState } from "react";
const dom = new JSDOM("<!doctype html><body></body>", { url: "http://localhost/" });
Object.assign(globalThis, { window: dom.window, document: dom.window.document, IS_REACT_ACT_ENVIRONMENT: true });
const { render, screen, fireEvent, waitFor, act } = await import("@testing-library/react");

type Ev = { type: "token"; text: string } | { type: "done" } | { type: string };
type StreamFn = (text: string, onEvent: (e: Ev) => void, signal: AbortSignal) => Promise<void>;
type Msg = { role: "user" | "assistant"; text: string; stopped?: boolean };

function Chat({ stream, batchMs = 0 }: { stream: StreamFn; batchMs?: number }) {
  const [messages, setMessages] = useState<Msg[]>([]);
  const [busy, setBusy] = useState(false);
  const [draft, setDraft] = useState("");
  const ctrl = useRef<AbortController | null>(null);
  const appendToReply = (more: string) => setMessages((m) => [...m.slice(0, -1), { ...m[m.length - 1], text: m[m.length - 1].text + more }]);
  async function send(text: string) {
    setMessages((m) => [...m, { role: "user", text }, { role: "assistant", text: "" }]); setDraft(""); setBusy(true);
    ctrl.current = new AbortController(); let pending = "";
    const timer = batchMs ? setInterval(() => { if (pending) { appendToReply(pending); pending = ""; } }, batchMs) : undefined;
    try { await stream(text, (e) => { if (e.type === "token" && "text" in e) { if (batchMs) pending += e.text; else appendToReply(e.text); } }, ctrl.current.signal); }
    catch { setMessages((m) => [...m.slice(0, -1), { ...m[m.length - 1], stopped: true }]); }
    finally { clearInterval(timer); if (pending) appendToReply(pending); setBusy(false); }
  }
  return (
    <main>
      <ul aria-label="messages">
        {messages.map((m, i) => <li key={i} aria-live={m.role === "assistant" ? "polite" : undefined}>{m.role}: {m.text.trimEnd()}{m.stopped ? " (stopped)" : ""}</li>)}
      </ul>
      <form onSubmit={(e) => { e.preventDefault(); if (draft.trim()) void send(draft); }}>
        <input aria-label="message" value={draft} onChange={(e) => setDraft(e.target.value)} disabled={busy} />
        <button type="submit" disabled={busy}>Send</button>
        {busy && <button type="button" onClick={() => ctrl.current?.abort()}>Stop</button>}
      </form>
    </main>
  );
}
const real: StreamFn = async (text, onEvent, signal) => {                       // the same reader as before, against the real backend
  const res = await fetch("http://127.0.0.1:8762/api/chat", { method: "POST", body: JSON.stringify({ message: text }), signal });
  const reader = res.body!.getReader(); const dec = new TextDecoder(); let buf = "";
  for (;;) { const { done, value } = await reader.read(); if (done) return; buf += dec.decode(value, { stream: true });
    let c: number; while ((c = buf.indexOf("\n\n")) >= 0) { onEvent(JSON.parse(buf.slice(6, c))); buf = buf.slice(c + 2); } }
};
const server = spawn("python3", [`${process.env.PYTHONPATH}/chatserver.py`, "8762"], { stdio: "ignore" });
for (;;) { try { await fetch("http://127.0.0.1:8762/api/chat", { method: "POST", body: "{}" }); break; } catch { await new Promise((r) => setTimeout(r, 100)); } }
const items = () => screen.getAllByRole("listitem").map((li) => li.textContent);
const idle = (timeout = 5000) => waitFor(() => { if (screen.queryByText("Stop")) throw new Error("still streaming"); }, { timeout });

const view = render(<Chat stream={real} />);
fireEvent.change(screen.getByLabelText("message"), { target: { value: "Where is KH-2026-88892?" } });
await act(async () => { fireEvent.click(screen.getByText("Send")); });
console.log(`while streaming: Send disabled ${(screen.getByText("Send") as HTMLButtonElement).disabled}, Stop shown ${!!screen.queryByText("Stop")}`);
await idle();
console.log("after the reply:\n  " + items().join("\n  "));
fireEvent.change(screen.getByLabelText("message"), { target: { value: "And KH-2026-10417?" } });
await act(async () => { fireEvent.click(screen.getByText("Send")); });
await waitFor(() => { if ((items().at(-1) ?? "").split(" ").length < 6) throw new Error("a few words first"); }, { timeout: 5000 });
await act(async () => { fireEvent.click(screen.getByText("Stop")); });
await idle();
console.log(`stopped mid-reply: “${items().at(-1)}”`);
view.unmount();

const fast: StreamFn = async (_t, onEvent) => { for (let i = 0; i < 200; i++) { onEvent({ type: "token", text: "w " }); await new Promise((r) => setTimeout(r, 1)); } };
for (const batchMs of [0, 50]) {
  let renders = 0;
  const v = render(<Profiler id="chat" onRender={() => { renders++; }}><Chat stream={fast} batchMs={batchMs} /></Profiler>);
  fireEvent.change(screen.getByLabelText("message"), { target: { value: "hi" } });
  renders = 0; const t0 = performance.now();
  await act(async () => { fireEvent.click(screen.getByText("Send")); });
  await idle(10000);
  console.log(`200 tokens, ${batchMs ? "batched every 50 ms" : "one update per token"}: ${renders} renders in ${(performance.now() - t0).toFixed(0)} ms, reply ${(items().at(-1) ?? "").length} characters`);
  v.unmount();
}
server.kill();
