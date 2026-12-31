// Purpose: schemas shared with the backend: the Pydantic event models are the one source of truth; their JSON Schema generates the TypeScript types and checks every event at run time with ajv. Shows a trap in generated types (an optional "type" breaks narrowing), a backend rename caught at run time and at compile time, and a CI check that fails when the committed schema drifts.
import { execFileSync, spawn } from "node:child_process";
import { mkdtempSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { Ajv2020 } from "ajv/dist/2020.js";
import { compile } from "json-schema-to-typescript";
type Schema = Record<string, unknown>;
const schemaFrom = (mode: string): Schema => JSON.parse(execFileSync("python3", ["-c", `import json; from chatserver import schema; print(json.dumps(schema("${mode}")))`], { encoding: "utf8" }));
const typesFor = (s: Schema) => compile({ title: "StreamEvent", ...s } as never, "StreamEvent", { bannerComment: "", additionalProperties: false });
const CLIENT = `
export function describe(e: StreamEvent): string {
  switch (e.type) {
    case "token": return e.text;
    case "tool_start": return e.name;
    case "tool_end": return e.result;
    case "done": return String(e.usage.output);
    case "error": return e.message;
    default: { const unhandled: never = e; return unhandled; }
  }
}`;
const dir = mkdtempSync(join(tmpdir(), "schema-"));
function tsc(types: string): string[] {
  writeFileSync(join(dir, "client.ts"), types + CLIENT);
  try { execFileSync("npx", ["tsc", "--strict", "--noEmit", join(dir, "client.ts")], { encoding: "utf8" }); return []; }
  catch (e) { return (e as { stdout: string }).stdout.split("\n").filter((l) => l.includes("error TS")).map((l) => l.replace(/^.*error (TS\d+): /, "$1 ")); }
}
const v1 = schemaFrom("validation"), ser = schemaFrom("serialization");
console.log(`types from the validation-mode schema: ${tsc(await typesFor(v1)).length} error: ${tsc(await typesFor(v1))[0]}`);
const types = await typesFor(ser);
console.log(`types from the serialization-mode schema: ${tsc(types).length} errors; Token is now { ${types.match(/interface Token \{([\s\S]*?)\}/)![1].replace(/\/\*\*[\s\S]*?\*\//g, "").replace(/\s+/g, " ").trim()} }`);

const ajv = new Ajv2020({ strict: false }); const valid = ajv.compile(ser);
const server = spawn("python3", [`${process.env.PYTHONPATH}/chatserver.py`, "8765"], { stdio: "ignore" });
for (;;) { try { await fetch("http://127.0.0.1:8765/api/chat", { method: "POST", body: "{}" }); break; } catch { await new Promise((r) => setTimeout(r, 100)); } }
async function events(version: number): Promise<unknown[]> {
  const res = await fetch("http://127.0.0.1:8765/api/chat", { method: "POST", body: JSON.stringify({ message: "Where is KH-2026-88892?", version, token_ms: 1 }) });
  return (await res.text()).split("\n\n").filter(Boolean).map((e) => JSON.parse(e.slice(6)));
}
for (const version of [1, 2]) {
  const evs = await events(version); const bad = evs.filter((e) => !valid(e));
  const unchecked = evs.filter((e) => (e as { type: string }).type === "token").reduce((t: string, e) => t + (e as { text: string }).text, "");   // what the UI code does
  valid(bad[0] ?? {}); const why = bad.length ? valid.errors?.find((x: { keyword: string }) => x.keyword === "required")?.message ?? "" : "";
  console.log(`\nbackend v${version}${version === 2 ? " (renamed text → delta)" : ""}: ${evs.length} events, ${bad.length} refused by the schema${why ? `: ${why}` : ""}`);
  console.log(`  a client without the check would show: “${unchecked.slice(0, 64)}${unchecked.length > 64 ? "…" : ""}”`);
}
server.kill();
const renamed = JSON.parse(JSON.stringify(ser).replace(/"text"/g, '"delta"'));       // the backend’s model changes the same way
console.log(`\ntypes regenerated from the renamed schema: tsc says ${tsc(await typesFor(renamed)).join("; ")}`);
const committed = JSON.stringify(ser), fresh = JSON.stringify(renamed);
console.log(`CI check, committed schema against freshly generated: ${committed === fresh ? "same: pass" : "different: fail, run the generator and commit the new types"}`);
