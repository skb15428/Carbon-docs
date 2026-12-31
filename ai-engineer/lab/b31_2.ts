// Purpose: calling a streaming chat API from TypeScript: fetch, a reader and a TextDecoder, with a parser that keeps the unfinished end of each network chunk. Measured against a parser that splits each chunk on its own, on events deliberately cut across 7-byte chunks, plus the first-piece time and stopping a stream with AbortController.
import { spawn } from "node:child_process";
type StreamEvent = { type: "token"; text: string } | { type: "tool_start"; id: string; name: string; args: Record<string, string> }
  | { type: "tool_end"; id: string; ok: boolean; result: string } | { type: "done"; usage: { input: number; output: number } } | { type: "error"; message: string };
const URL = "http://127.0.0.1:8761/api/chat";
const server = spawn("python3", [`${process.env.PYTHONPATH}/chatserver.py`, "8761"], { stdio: "ignore" });
async function ready() { for (;;) { try { await fetch(URL, { method: "POST", body: "{}" }); return; } catch { await new Promise((r) => setTimeout(r, 100)); } } }

async function streamChat(body: object, onEvent: (e: StreamEvent) => void, signal?: AbortSignal, naive = false): Promise<void> {
  const res = await fetch(URL, { method: "POST", headers: { "content-type": "application/json" }, body: JSON.stringify(body), signal });
  if (!res.ok || !res.body) throw new Error(`HTTP ${res.status}`);
  const reader = res.body.getReader(); const decoder = new TextDecoder();
  let buffer = "";
  for (;;) {
    const { done, value } = await reader.read();
    if (done) break;
    if (naive) {                                                     // wrong: treats every chunk as whole events
      for (const part of new TextDecoder().decode(value).split("\n\n")) { try { onEvent(JSON.parse(part.replace(/^data: /, ""))); } catch { /* broken piece */ } }
      continue;
    }
    buffer += decoder.decode(value, { stream: true });                // stream: true keeps half of a ₹ for the next chunk
    let cut: number;
    while ((cut = buffer.indexOf("\n\n")) >= 0) {                    // only complete events leave the buffer
      const event = buffer.slice(0, cut); buffer = buffer.slice(cut + 2);
      for (const line of event.split("\n")) if (line.startsWith("data: ")) onEvent(JSON.parse(line.slice(6)) as StreamEvent);
    }
  }
}
await ready();
const msg = { message: "Where is my order KH-2026-88892?" };
let t0 = performance.now(), first = 0; const kinds: Record<string, number> = {}; let text = "";
await streamChat(msg, (e) => { kinds[e.type] = (kinds[e.type] ?? 0) + 1; if (e.type === "token") { first ||= performance.now() - t0; text += e.text; } });
console.log(`whole chunks: first token after ${first.toFixed(0)} ms (after the tool step), all in ${(performance.now() - t0).toFixed(0)} ms; events ${JSON.stringify(kinds)}`);
console.log(`  reply: ${text}`);
for (const naive of [true, false]) {
  let n = 0, t = "";
  await streamChat({ ...msg, chunk: 7 }, (e) => { n++; if (e.type === "token") t += e.text; }, undefined, naive);
  const expected = Object.values(kinds).reduce((a, b) => a + b, 0);
  console.log(`7-byte chunks, ${naive ? "splitting each chunk" : "keeping a buffer  "}: ${n} of ${expected} events, reply ${t === text ? "intact" : `broken (${t.length} of ${text.length} characters)`}`);
}
const ctrl = new AbortController(); let got = 0; t0 = performance.now();
try { await streamChat(msg, (e) => { if (e.type === "token" && ++got === 5) ctrl.abort(); }, ctrl.signal); }
catch (e) { console.log(`\nstopped after ${got} tokens and ${(performance.now() - t0).toFixed(0)} ms: ${(e as Error).name}`); }
server.kill();
