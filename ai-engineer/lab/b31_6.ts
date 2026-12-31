// Purpose: exercise solution: the chat screen’s state as a pure, typed reducer, (state, event) → new state, usable with React’s useReducer. Tested on a recorded stream and on the awkward cases: events after "done", a tool_end with no tool_start, an unknown event kind, an error mid-reply, and that the old state is never changed.
import assert from "node:assert/strict";
type StreamEvent = { type: "token"; text: string } | { type: "tool_start"; id: string; name: string; args: Record<string, string> }
  | { type: "tool_end"; id: string; ok: boolean; result: string } | { type: "done"; usage: { input: number; output: number } } | { type: "error"; message: string };
type Step = { id: string; name: string; state: "running" | "done" | "failed"; result?: string };
type State = Readonly<{ reply: string; steps: readonly Step[]; status: "streaming" | "done" | "failed"; usage?: { input: number; output: number }; error?: string }>;
const initial: State = { reply: "", steps: [], status: "streaming" };
function reducer(s: State, e: StreamEvent): State {
  if (s.status !== "streaming") return s;                                  // nothing changes after done or an error
  switch (e.type) {
    case "token": return { ...s, reply: s.reply + e.text };
    case "tool_start": return { ...s, steps: [...s.steps, { id: e.id, name: e.name, state: "running" }] };
    case "tool_end": return s.steps.some((x) => x.id === e.id)
      ? { ...s, steps: s.steps.map((x) => (x.id === e.id ? { ...x, state: e.ok ? "done" : "failed", result: e.result } : x)) } : s;   // an end with no start: ignore
    case "done": return { ...s, status: "done", usage: e.usage };
    case "error": return { ...s, status: "failed", error: e.message };
    default: { const unhandled: never = e; void unhandled; return s; }   // compile time: every kind handled; run time: ignore strangers
  }
}
const recorded: StreamEvent[] = [
  { type: "tool_start", id: "t1", name: "track_order", args: { order_id: "KH-2026-88892" } },
  { type: "tool_end", id: "t1", ok: true, result: "Out for delivery" },
  ...["Your ", "sofa ", "arrives ", "today."].map((text): StreamEvent => ({ type: "token", text })),
  { type: "done", usage: { input: 46, output: 4 } },
];
const end = recorded.reduce(reducer, initial);
console.log(`recorded stream → status ${end.status}, reply “${end.reply}”, steps ${end.steps.map((s) => `${s.name}:${s.state}`).join(", ")}, ${end.usage?.output} pieces out`);
assert.equal(end.reply, "Your sofa arrives today."); assert.equal(end.steps[0].state, "done");
assert.equal(reducer(end, { type: "token", text: " Extra" }), end, "events after done change nothing");
const orphan = reducer(initial, { type: "tool_end", id: "t9", ok: false, result: "?" }); assert.equal(orphan, initial, "a tool_end with no start is ignored");
const failed = [{ type: "token", text: "Your " }, { type: "error", message: "model overloaded" }, { type: "token", text: "sofa" }].reduce((s, e) => reducer(s, e as StreamEvent), initial);
assert.deepEqual([failed.status, failed.reply, failed.error], ["failed", "Your ", "model overloaded"]);
const before = JSON.stringify(initial); recorded.reduce(reducer, initial); assert.equal(JSON.stringify(initial), before, "the old state is never changed");
const unknown = { type: "ping" } as unknown as StreamEvent;                // the types say this can’t happen; the network disagrees
assert.equal(reducer(initial, unknown), initial, "an unknown kind leaves the state alone");
console.log("events after done, an orphan tool_end, an error mid-reply, an unknown kind: all handled; the old state never changed");
console.log("everything right");
