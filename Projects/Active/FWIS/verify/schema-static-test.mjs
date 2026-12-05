/* ============================================================================
   FWIS — static checks on the deployable database schema (no browser, no network)
   ----------------------------------------------------------------------------
   Guards FBPOIS-GAP-0001 P2 (2026-12-05): the deployable schema must not let a
   signed-in user grant themselves property membership.

     node verify/schema-static-test.mjs        exit 0 = pass

   It reads supabase/schema.sql and supabase/dev-seed.sql as text. It proves
   what the files say, not what a hosted project currently has applied: a
   project that ran an older schema.sql keeps the old helper until schema.sql
   is re-applied (its first statement for this helper is a DROP).
   ========================================================================== */
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const here = path.dirname(fileURLToPath(import.meta.url));
const read = f => fs.readFileSync(path.join(here, "..", "supabase", f), "utf8");
// drop SQL comments so a comment that names a function does not count as a definition
const code = sql => sql.replace(/--[^\n]*/g, "");

let pass = 0, fail = 0;
const ok = (name, cond, detail = "") => {
  if (cond) { pass++; console.log(`  ok   ${name}`); }
  else { fail++; console.log(`  FAIL ${name}${detail ? "  — " + detail : ""}`); }
};

/** Every CREATE FUNCTION in the text with whether its definition says SECURITY DEFINER. */
function functions(sql) {
  const out = [];
  const re = /create\s+(?:or\s+replace\s+)?function\s+([\w."]+)\s*\(/gi;
  let m;
  while ((m = re.exec(sql))) {
    const start = m.index;
    const bodyEnd = sql.indexOf("$$;", sql.indexOf("$$", start) + 2);
    const header = sql.slice(start, sql.indexOf("$$", start));
    out.push({ name: m[1].replace(/"/g, "").toLowerCase(), definer: /security\s+definer/i.test(header), end: bodyEnd });
  }
  return out;
}

const schema = code(read("schema.sql"));
const fns = functions(schema);

// SECURITY DEFINER runs with the owner's rights and bypasses RLS. Each one is a deliberate, reviewed exception.
// public.is_member: read-only membership test used by the RLS policies (it only reads the caller's own rows).
const DEFINER_ALLOWLIST = ["public.is_member"];
const definers = fns.filter(f => f.definer).map(f => f.name).sort();
ok("only reviewed SECURITY DEFINER functions in schema.sql", JSON.stringify(definers) === JSON.stringify(DEFINER_ALLOWLIST),
   `found ${JSON.stringify(definers)}, allowed ${JSON.stringify(DEFINER_ALLOWLIST)}`);

ok("schema.sql defines no dev_join helper", !fns.some(f => /dev_join/.test(f.name)),
   fns.filter(f => /dev_join/.test(f.name)).map(f => f.name).join(", "));
ok("schema.sql drops the demo self-enrolment helper on re-apply",
   /drop\s+function\s+if\s+exists\s+public\.dev_join_demo_properties\s*\(\s*\)\s*;/i.test(schema));

// No function in the deployable schema may write to property_members (membership is an administrator action).
const writesMembership = fns.filter(f => {
  const body = schema.slice(schema.indexOf("$$", schema.indexOf(f.name.split(".").pop())), f.end);
  return /insert\s+into\s+public\.property_members|update\s+public\.property_members/i.test(body);
}).map(f => f.name);
ok("no schema.sql function inserts or updates property_members", writesMembership.length === 0, writesMembership.join(", "));

// The development seed keeps the helper, clearly fenced off.
const seedRaw = read("dev-seed.sql");
const seed = code(seedRaw);
ok("dev-seed.sql warns it is never for production", /NEVER apply this file to a production project/.test(seedRaw));
ok("dev-seed.sql defines dev_join_demo_properties", functions(seed).some(f => f.name === "public.dev_join_demo_properties"));
ok("dev-seed.sql revokes execute from PUBLIC and anon",
   /revoke\s+all\s+on\s+function\s+public\.dev_join_demo_properties\(\)\s+from\s+public/i.test(seed) &&
   /revoke\s+all\s+on\s+function\s+public\.dev_join_demo_properties\(\)\s+from\s+anon/i.test(seed));
ok("dev-seed.sql grants execute to authenticated only",
   /grant\s+execute\s+on\s+function\s+public\.dev_join_demo_properties\(\)\s+to\s+authenticated\s*;/i.test(seed) &&
   !/grant\s+execute\s+on\s+function\s+public\.dev_join_demo_properties\(\)\s+to\s+(public|anon)/i.test(seed));
ok("dev-seed.sql helper refuses a caller with no user id", /where\s+auth\.uid\(\)\s+is\s+not\s+null/i.test(seed));

console.log(`\nschema static checks: ${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
