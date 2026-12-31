// Purpose: just enough TypeScript for AI features: types for chat messages, a union of stream events the compiler narrows by its "type" field, a check that every kind of event is handled, unknown instead of any for JSON from the network, and the compiler catching four real mistakes before anything runs.
import { execFileSync } from "node:child_process";
import { mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";

type Role = "user" | "assistant";
interface Message { role: Role; text: string; at: Date }
type StreamEvent =
  | { type: "token"; text: string }
  | { type: "tool_start"; id: string; name: string; args: Record<string, string> }
  | { type: "tool_end"; id: string; ok: boolean; result: string }
  | { type: "done"; usage: { input: number; output: number } }
  | { type: "error"; message: string };

function describe(e: StreamEvent): string {
  switch (e.type) {                                   // in each case TypeScript knows exactly which fields exist
    case "token": return `text “${e.text}”`;
    case "tool_start": return `running ${e.name}(${Object.values(e.args).join(", ")})`;
    case "tool_end": return e.ok ? `tool done: ${e.result}` : `tool failed: ${e.result}`;
    case "done": return `finished: ${e.usage.input} pieces in, ${e.usage.output} out`;
    case "error": return `error: ${e.message}`;
    default: { const unhandled: never = e; return unhandled; }   // a new kind of event nobody handles: compile error
  }
}
type Result<T> = { ok: true; value: T } | { ok: false; error: string };   // a generic: one shape for any value
function parseEvent(raw: string): Result<StreamEvent> {
  let data: unknown;                                  // unknown must be checked before use; any would let anything through
  try { data = JSON.parse(raw); } catch { return { ok: false, error: "not JSON" }; }
  if (typeof data === "object" && data !== null && "type" in data) return { ok: true, value: data as StreamEvent };   // a cast is a promise, not a check
  return { ok: false, error: "no type field" };
}
const history: Message[] = [{ role: "user", text: "Where is KH-2026-88892?", at: new Date() }];
for (const raw of ['{"type":"tool_start","id":"t1","name":"track_order","args":{"order_id":"KH-2026-88892"}}', '{"type":"token","text":"Out "}',
                   '{"type":"done","usage":{"input":46,"output":24}}', "oops", '{"text":"no type"}']) {
  const r = parseEvent(raw);
  console.log(r.ok ? describe(r.value) : `refused: ${r.error}`);
}
history.push({ role: "assistant", text: "Out for delivery", at: new Date() });
console.log(`history: ${history.map((m) => m.role).join(" → ")}; last reply ${history.at(-1)?.text.length ?? 0} characters`);

const bad = `type StreamEvent = { type: "token"; text: string } | { type: "done"; usage: { output: number } } | { type: "ping" };
function describe(e: StreamEvent): string {
  switch (e.type) { case "token": return e.text; case "done": return String(e.usage.output); default: { const n: never = e; return n; } }
}
function show(e: StreamEvent) { if (e.type === "token") console.log(e.usage); }
const role: "user" | "assistant" = "system";
function last(replies: string[]): string { return replies.at(-1); }
`;
const dir = mkdtempSync(join(tmpdir(), "ts-")); writeFileSync(join(dir, "bad.ts"), bad);
let out = "";
try { execFileSync("npx", ["tsc", "--strict", "--noEmit", "--target", "es2022", join(dir, "bad.ts")], { encoding: "utf8" }); }
catch (e: unknown) { out = (e as { stdout: string }).stdout; }
const errors = out.trim().split("\n").filter((l) => l.includes("error TS"));
console.log(`\ntsc --strict, before anything runs: ${errors.length} errors`);
for (const l of errors) console.log("  line " + l.replace(/^.*bad\.ts\((\d+),\d+\): error (TS\d+): /, "$1 $2 ").slice(0, 110));
