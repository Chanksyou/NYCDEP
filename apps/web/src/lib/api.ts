import type {
  AddressDossier,
  AsbestosInput,
  AskDEPRequest,
  CitedAnswer,
  ComplianceDecision,
  EligibilityResult,
  HWAPInput,
  LL35ModelCard,
  LeakForgivenessInput,
  Triage311Input,
  Triage311Result,
  USWRInput,
} from "@contracts/schema";
import { FALLBACK_LL35_MODEL_CARD, findFixtureForQuery } from "./fixtures";
import {
  askDepOffline,
  evaluateAsbestosOffline,
  evaluateHWAPOffline,
  evaluateLeakForgivenessOffline,
  evaluateTriage311Offline,
  evaluateUSWROffline,
} from "./offlineRules";

const API_BASE = process.env.NEXT_PUBLIC_API_BASE_URL?.replace(/\/$/, "") || "";

const USE_FIXTURES_ONLY = process.env.NEXT_PUBLIC_USE_FIXTURES === "true";

async function fetchJsonWithTimeout<T>(
  url: string,
  init?: RequestInit,
  timeoutMs = 12000,
): Promise<T> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), timeoutMs);
  try {
    const baseHeaders: Record<string, string> = init?.body
      ? { "Content-Type": "application/json" }
      : {};
    const res = await fetch(url, {
      ...init,
      signal: controller.signal,
      headers: {
        ...baseHeaders,
        ...(init?.headers ?? {}),
      },
    });
    if (!res.ok) {
      throw new Error(`HTTP ${res.status}`);
    }
    return (await res.json()) as T;
  } finally {
    clearTimeout(timer);
  }
}

export interface ApiResult<T> {
  data: T;
  mode: "live" | "fixture";
}

export async function fetchAddressDossier(
  query: string,
): Promise<ApiResult<AddressDossier>> {
  if (!USE_FIXTURES_ONLY) {
    try {
      const data = await fetchJsonWithTimeout<AddressDossier>(
        `${API_BASE}/api/v1/dossier?query=${encodeURIComponent(query)}`,
      );
      return { data, mode: "live" };
    } catch {
      // Seamless fallback to verified golden fixtures
    }
  }
  return { data: findFixtureForQuery(query), mode: "fixture" };
}

export async function fetchLL35Card(): Promise<ApiResult<LL35ModelCard>> {
  if (!USE_FIXTURES_ONLY) {
    try {
      const data = await fetchJsonWithTimeout<LL35ModelCard>(
        `${API_BASE}/api/v1/trust/ll35`,
      );
      return { data, mode: "live" };
    } catch {
      // Fallback to verified local model card
    }
  }
  return { data: FALLBACK_LL35_MODEL_CARD, mode: "fixture" };
}

export async function checkHWAP(input: HWAPInput): Promise<EligibilityResult> {
  if (!USE_FIXTURES_ONLY) {
    try {
      return await fetchJsonWithTimeout<EligibilityResult>(
        `${API_BASE}/api/v1/rules/hwap`,
        { method: "POST", body: JSON.stringify(input) },
      );
    } catch {
      // Deterministic offline fallback
    }
  }
  return evaluateHWAPOffline(input);
}

export async function checkLeakForgiveness(
  input: LeakForgivenessInput,
): Promise<EligibilityResult> {
  if (!USE_FIXTURES_ONLY) {
    try {
      return await fetchJsonWithTimeout<EligibilityResult>(
        `${API_BASE}/api/v1/rules/leak-forgiveness`,
        { method: "POST", body: JSON.stringify(input) },
      );
    } catch {
      // Deterministic offline fallback
    }
  }
  return evaluateLeakForgivenessOffline(input);
}

export async function checkAsbestos(
  input: AsbestosInput,
): Promise<ComplianceDecision> {
  if (!USE_FIXTURES_ONLY) {
    try {
      return await fetchJsonWithTimeout<ComplianceDecision>(
        `${API_BASE}/api/v1/rules/asbestos`,
        { method: "POST", body: JSON.stringify(input) },
      );
    } catch {
      // Deterministic offline fallback
    }
  }
  return evaluateAsbestosOffline(input);
}

export async function checkUSWR(input: USWRInput): Promise<ComplianceDecision> {
  if (!USE_FIXTURES_ONLY) {
    try {
      return await fetchJsonWithTimeout<ComplianceDecision>(
        `${API_BASE}/api/v1/rules/uswr`,
        { method: "POST", body: JSON.stringify(input) },
      );
    } catch {
      // Deterministic offline fallback
    }
  }
  return evaluateUSWROffline(input);
}

export async function checkTriage311(
  input: Triage311Input,
): Promise<Triage311Result> {
  if (!USE_FIXTURES_ONLY) {
    try {
      return await fetchJsonWithTimeout<Triage311Result>(
        `${API_BASE}/api/v1/rules/triage-311`,
        { method: "POST", body: JSON.stringify(input) },
      );
    } catch {
      // Deterministic offline fallback
    }
  }
  return evaluateTriage311Offline(input);
}

export async function askDEP(
  request: AskDEPRequest,
  dossier: AddressDossier,
): Promise<CitedAnswer> {
  if (!USE_FIXTURES_ONLY) {
    try {
      return await fetchJsonWithTimeout<CitedAnswer>(`${API_BASE}/api/v1/ask`, {
        method: "POST",
        body: JSON.stringify(request),
      });
    } catch {
      // Citation-locked offline fallback
    }
  }
  return askDepOffline(request, dossier);
}
