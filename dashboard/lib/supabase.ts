import { createClient } from "@supabase/supabase-js";
import { existsSync, readFileSync } from "node:fs";
import path from "node:path";

let fallbackLoaded = false;

function loadRootEnvFallback() {
  if (fallbackLoaded) return;
  fallbackLoaded = true;

  const rootEnvPath = path.resolve(process.cwd(), "..", ".env");
  if (!existsSync(rootEnvPath)) return;

  const content = readFileSync(rootEnvPath, "utf-8");
  for (const rawLine of content.split(/\r?\n/)) {
    const line = rawLine.trim();
    if (!line || line.startsWith("#")) continue;
    const eqIndex = line.indexOf("=");
    if (eqIndex <= 0) continue;

    const key = line.slice(0, eqIndex).trim();
    const value = line.slice(eqIndex + 1).trim();
    if (!process.env[key]) {
      process.env[key] = value;
    }
  }
}

export function getServerSupabaseClient() {
  loadRootEnvFallback();

  const url = process.env.SUPABASE_URL;
  const serviceRoleKey = process.env.SUPABASE_SERVICE_ROLE_KEY;

  if (!url || !serviceRoleKey) {
    throw new Error("Missing SUPABASE_URL or SUPABASE_SERVICE_ROLE_KEY for dashboard.");
  }

  return createClient(url, serviceRoleKey, {
    auth: { persistSession: false }
  });
}
