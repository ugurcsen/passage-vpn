const API_BASE = "/api";

const TOKEN_KEY = "passage.access";
const REFRESH_KEY = "passage.refresh";

export const tokenStore = {
  get access() {
    return localStorage.getItem(TOKEN_KEY);
  },
  get refresh() {
    return localStorage.getItem(REFRESH_KEY);
  },
  set: (access: string | null, refresh: string | null) => {
    if (access) {
      localStorage.setItem(TOKEN_KEY, access);
      scheduleProactiveRefresh();
    } else {
      localStorage.removeItem(TOKEN_KEY);
      cancelProactiveRefresh();
    }
    if (refresh) localStorage.setItem(REFRESH_KEY, refresh);
    else localStorage.removeItem(REFRESH_KEY);
  },
  clear: () => {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(REFRESH_KEY);
    cancelProactiveRefresh();
  },
};

export class ApiError extends Error {
  status: number;
  code?: string;
  constructor(status: number, message: string, code?: string) {
    super(message);
    this.status = status;
    this.code = code;
  }
}

let refreshing: Promise<string | null> | null = null;
let proactiveTimer: number | null = null;

/** Fraction of the access-token TTL at which a silent refresh is scheduled. */
const PROACTIVE_REFRESH_FRACTION = 0.8;

/** Decodes the JWT `exp` claim (seconds since epoch) to schedule proactive refreshes.
 *  The signature is not verified here; malformed/non-JWT tokens simply disable the schedule. */
function accessTokenExpiry(token: string | null): number | null {
  if (!token) return null;
  const parts = token.split(".");
  if (parts.length !== 3) return null;
  try {
    const base64 = parts[1].replace(/-/g, "+").replace(/_/g, "/");
    const padded = base64.padEnd(Math.ceil(base64.length / 4) * 4, "=");
    const payload = JSON.parse(atob(padded)) as { exp?: unknown };
    return typeof payload.exp === "number" ? payload.exp : null;
  } catch {
    return null;
  }
}

/** Refreshes the access token shortly before it expires so background polls never fire with a
 *  known-expired token (avoids the 401 burst around the expiry boundary). */
function scheduleProactiveRefresh(): void {
  if (proactiveTimer !== null) {
    window.clearTimeout(proactiveTimer);
    proactiveTimer = null;
  }
  const exp = accessTokenExpiry(tokenStore.access);
  if (exp === null) return;
  const ttlMs = exp * 1000 - Date.now();
  const delayMs = ttlMs * PROACTIVE_REFRESH_FRACTION;
  if (delayMs <= 0) return;
  proactiveTimer = window.setTimeout(() => {
    proactiveTimer = null;
    void refreshNow();
  }, delayMs);
}

function cancelProactiveRefresh(): void {
  if (proactiveTimer !== null) {
    window.clearTimeout(proactiveTimer);
    proactiveTimer = null;
  }
}

async function refreshAccessToken(): Promise<string | null> {
  const refresh = tokenStore.refresh;
  if (!refresh) return null;
  const res = await fetch(`${API_BASE}/auth/refresh`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ refreshToken: refresh }),
  });
  if (!res.ok) {
    tokenStore.clear();
    return null;
  }
  const data = await res.json();
  tokenStore.set(data.accessToken, data.refreshToken ?? refresh);
  return data.accessToken;
}

/** Refreshes the token exactly once across concurrent callers (401 retries + proactive timer). */
function refreshNow(): Promise<string | null> {
  refreshing ??= refreshAccessToken().finally(() => {
    refreshing = null;
  });
  return refreshing;
}

/** Authenticated fetch wrapper: bearer token, automatic refresh on 401. */
export async function api<T = unknown>(
  path: string,
  options: RequestInit = {},
): Promise<T> {
  const doFetch = (token: string | null): Promise<Response> => {
    const headers: Record<string, string> = {
      ...((options.headers as Record<string, string>) ?? {}),
    };
    if (token) headers.Authorization = `Bearer ${token}`;
    if (options.body && !(options.body instanceof FormData)) {
      headers["Content-Type"] = "application/json";
    }
    return fetch(`${API_BASE}${path}`, { ...options, headers });
  };

  let res = await doFetch(tokenStore.access);
  if (res.status === 401 && !path.startsWith("/auth/")) {
    const fresh = await refreshNow();
    if (fresh) res = await doFetch(fresh);
  }
  if (!res.ok) {
    let message = `${res.status} ${res.statusText}`;
    let code: string | undefined;
    try {
      const body = await res.json();
      message = body.message ?? message;
      code = body.code;
    } catch {
      /* non-JSON error body */
    }
    throw new ApiError(res.status, message, code);
  }
  if (res.status === 204) return undefined as T;
  return (await parseJson(res)) as T;
}

/** Parses a JSON body, returning undefined for empty (200 without content) responses. */
async function parseJson<T>(res: Response): Promise<T> {
  const text = await res.text();
  if (!text.trim()) return undefined as T;
  return JSON.parse(text) as T;
}

/** Unauthenticated call (login, mfa, refresh, setup state). */
export function apiPublic<T = unknown>(path: string, options: RequestInit = {}): Promise<T> {
  return fetch(`${API_BASE}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...((options.headers as Record<string, string>) ?? {}),
    },
  }).then(async (res) => {
    if (!res.ok) {
      let message = `${res.status} ${res.statusText}`;
      try {
        const body = await res.json();
        message = body.message ?? message;
      } catch {
        /* ignore */
      }
      throw new ApiError(res.status, message);
    }
    return res.status === 204 ? (undefined as T) : parseJson(res);
  });
}

/** Copies text to the clipboard, falling back to a hidden-textarea execCommand for non-secure
 *  (HTTP) contexts where the async Clipboard API is unavailable. Returns whether it succeeded. */
export async function copyToClipboard(text: string): Promise<boolean> {
  if (navigator.clipboard?.writeText) {
    try {
      await navigator.clipboard.writeText(text);
      return true;
    } catch {
      /* fall through to legacy path */
    }
  }
  const textarea = document.createElement("textarea");
  textarea.value = text;
  textarea.style.position = "fixed";
  textarea.style.opacity = "0";
  document.body.appendChild(textarea);
  textarea.focus();
  textarea.select();
  let ok = false;
  try {
    ok = document.execCommand("copy");
  } catch {
    ok = false;
  }
  textarea.remove();
  return ok;
}

export const endpoints = {
  me: "/auth/me",
  login: "/auth/login",
  mfa: "/auth/mfa",
  mfaEnroll: "/auth/mfa/enroll",
  mfaEnrollConfirm: "/auth/mfa/enroll/confirm",
  refresh: "/auth/refresh",
  logout: "/auth/logout",
  setupState: "/setup/state",
  setupWizard: "/setup/wizard",
  users: "/admin/users",
  groups: "/admin/groups",
  certs: "/admin/certs",
  rules: "/admin/rules",
  dnsOverrides: "/admin/dns-overrides",
  nodes: "/admin/nodes",
  daemons: "/admin/daemons",
  profileTokens: "/admin/profile-tokens",
  portalProfiles: "/portal/profiles",
  portalAccountMfaSetup: "/portal/account/mfa/setup",
  portalAccountMfaEnable: "/portal/account/mfa/enable",
  portalAccountMfaDisable: "/portal/account/mfa/disable",
  portalAccountPassword: "/portal/account/password",
  portalCert: "/portal/cert",
  portalCertRotate: "/portal/cert/rotate",
  connections: "/admin/connections",
  status: "/admin/status",
  settings: "/admin/settings",
  dashboard: "/admin/dashboard",
  connectionLogs: "/admin/connection-logs",
  system: "/admin/system",
  monitor: "/admin/monitor",
  auditLogs: "/admin/audit-logs",
  apiTokens: "/admin/api-tokens",
  publicBrand: "/public/brand",
  configReport: "/admin/config-report",
  backups: "/admin/backups",
  demoSeed: "/admin/demo/seed",
};

export type ProfileType = "USER_LOCKED" | "AUTO_LOGIN" | "SERVER_LOCKED" | "GENERIC";

export interface OvpnFile {
  filename: string;
  content: string;
}

/** A single daemon the portal user can choose for a profile download. */
export interface ProfileDaemon {
  daemonIndex: number;
  name: string | null;
  port: number;
  proto: string;
  fullTunnel: boolean;
  extraRoutes: string[];
  host: string | null;
}

/** Availability + serving daemons of one profile type in the client portal. */
export interface PortalProfileType {
  type: ProfileType;
  label: string;
  locked: boolean;
  allowed: boolean;
  available: boolean;
  daemons: ProfileDaemon[];
}

/** Appends the daemon pin to a profile URL when one is selected. */
export function withDaemon(path: string, daemonIndex: number | null | undefined): string {
  return daemonIndex == null ? path : `${path}?daemonIndex=${daemonIndex}`;
}

export interface Daemon {
  id: string;
  daemonIndex: number;
  name: string | null;
  port: number;
  proto: "udp" | "tcp" | "udp6" | "tcp6";
  subnet: string;
  subnetMask: string;
  dnsServers: string[];
  domain: string | null;
  extraRoutes: string[];
  fullTunnel: boolean;
  clientCertNotRequired: boolean;
  authUserPass: boolean;
  adminHost: string | null;
  /** id of the VPN node owning this daemon; null = local deployment. */
  nodeId: string | null;
  ipv6Enabled: boolean;
  ipv6Subnet: string | null;
  enabled: boolean;
  primary: boolean;
  createdAt: string;
  /** True when the daemon reports a DCO-capable data channel; null until polled. */
  dco?: boolean | null;
}

/** Health view of a single OpenVPN daemon (live status). */
export interface DaemonHealth {
  index: number;
  name: string | null;
  port: number;
  proto: "udp" | "tcp";
  enabled: boolean;
  configPresent: boolean;
  mgmtReachable: boolean;
  /** True when the daemon reports a DCO-capable data channel in its management TITLE. */
  dco?: boolean | null;
  /** id of the VPN node owning this daemon; null = local deployment. */
  nodeId?: string | null;
}

/** Snapshot returned by the live status endpoint. */
export interface ServerStatus {
  brand: string;
  version: string;
  uptimeSeconds: number;
  activeConnections: number;
  daemons: DaemonHealth[];
}

/** Active VPN session as tracked from connect/disconnect events. */
export interface VpnConnection {
  username: string | null;
  commonName: string;
  virtualIp: string | null;
  remoteIp: string | null;
  daemonName: string | null;
  /** id of the VPN node the session runs on; null = local deployment. */
  nodeId?: string | null;
  connectedAt: string;
  /** Cumulative byte counters from the management interface (present when live). */
  bytesIn?: number | null;
  bytesOut?: number | null;
  bytesInPerSec?: number | null;
  bytesOutPerSec?: number | null;
}

/** Aggregate counts and recent activity for the dashboard. */
export interface DashboardStats {
  users: number;
  groups: number;
  activeCertificates: number;
  activeConnections: number;
  runningDaemons: number;
  totalDaemons: number;
  recentConnections: VpnConnection[];
}

/** One sample of the rolling traffic history ring. */
export interface TrafficPoint {
  at: string;
  bytesInPerSec: number;
  bytesOutPerSec: number;
  activeConnections: number;
}

/** Host resource usage reported by the backend system endpoint. */
export interface SystemInfo {
  cpuLoadPercent: number;
  totalMemory: number;
  freeMemory: number;
  diskTotal: number;
  diskFree: number;
  availableProcessors: number;
}

/** Full monitor payload pushed over /ws/status and served by /admin/monitor. */
export interface MonitorSnapshot {
  at: string;
  connections: VpnConnection[];
  daemons: DaemonHealth[];
  bytesInPerSec: number;
  bytesOutPerSec: number;
  activeConnections: number;
  history: TrafficPoint[];
  system: SystemInfo;
}

/** A finished (or still active) VPN session from the connection log. */
export interface ConnectionLog {
  username: string;
  commonName: string;
  virtualIp: string | null;
  remoteIp: string | null;
  daemonName: string | null;
  /** id of the VPN node the session ran on; null = local deployment. */
  nodeId?: string | null;
  connectedAt: string;
  disconnectedAt: string | null;
  bytesIn: number;
  bytesOut: number;
  durationSeconds: number;
}

/** Server-level settings store: arbitrary JSON values keyed by string. */
export interface ServerSettings {
  [key: string]: unknown;
}

/** Generic paginated response wrapper used by the audit log API. */
export interface PageDto<T> {
  content: T[];
  page: number;
  size: number;
  totalElements: number;
  totalPages: number;
}

/** A single admin/auth audit trail entry. */
export interface AuditLogEntry {
  id: string;
  actorId: string | null;
  actorName: string | null;
  action: string;
  category: string;
  targetId: string | null;
  targetType: string | null;
  detail: string | null;
  ip: string | null;
  createdAt: string;
}

/** TOTP provisioning payload: fresh secret plus QR/otpauth for the authenticator app. */
export interface MfaSetup {
  secret: string;
  otpAuthUrl: string;
  qrDataUrl: string;
}

/** Snapshot of the current user's VPN certificate; status is NONE when none exists. */
export interface CertificateInfo {
  status: "VALID" | "REVOKED" | "EXPIRED" | "NONE";
  commonName: string | null;
  serial: string | null;
  issuedAt: string | null;
  expiresAt: string | null;
}

/** Management view of an API token; the raw value is shown only at creation. */
export interface ApiToken {
  id: string;
  label: string;
  prefix: string;
  role: "ADMIN";
  expiresAt: string | null;
  createdAt: string;
  lastUsedAt: string | null;
  createdBy: string | null;
}

/** Creation response carrying the one-time plaintext token. */
export interface ApiTokenCreated {
  token: ApiToken;
  rawToken: string;
}

/** Effective brand configuration resolved from settings (served anonymously). */
export interface Brand {
  name: string;
  primaryColor: string;
  footer: string;
  logoUrl: string | null;
}

/** DNS override: an internal hostname answered authoritatively by the VPN resolver. */
export interface DnsRecordDto {
  id: string;
  hostname: string;
  ipv4: string;
  ipv6: string | null;
  scope: "GLOBAL" | "GROUP" | "USER";
  scopeId: string | null;
  scopeName: string | null;
  enabled: boolean;
  createdAt: string;
  /** ALLOW rules that let out-of-scope users reach this address despite its scope. */
  warnings: string[];
}

/** A registered VPN gateway node managed by the central backend. */
export interface OpenVpnNode {
  id: string;
  name: string;
  mgmtHost: string;
  mgmtPortBase: number;
  adminIp: string | null;
  /** Public host advertised as the remote endpoint for this node's daemons (fallback). */
  adminHost: string | null;
  enabled: boolean;
  createdAt: string;
  lastSeenAt: string | null;
  /** True when the node's agent heartbeat is fresh (within the online window). */
  online: boolean;
}

/** Snapshot of the running configuration for support/auditing. */
export interface ConfigReport {
  brand: string;
  version: string;
  generatedAt: string;
  dbType: string;
  dataDirs: { pki: string; ccd: string; config: string; logs: string };
  serverSettings: Record<string, unknown>;
  daemons: { index: number; name: string; port: number; proto: string; enabled: boolean }[];
  pki: { total: number; valid: number; revoked: number; expired: number; expiringSoon: number };
  users: number;
  groups: number;
}

/** Metadata about a stored backup archive. */
export interface BackupInfo {
  name: string;
  sizeBytes: number;
  createdAt: string;
}

/** Result of a restore; the backend must be restarted when the database was replaced. */
export interface RestoreResult {
  restartRequired: boolean;
  message: string;
}

/** One result line of a preflight run. */
export interface PreflightCheck {
  name: string;
  status: "PASS" | "WARN" | "FAIL";
  detail: string;
}

/** Result of a preflight run: passed only when every check is green (FAIL blocks actions). */
export interface PreflightResult {
  passed: boolean;
  checks: PreflightCheck[];
}

/** Result of a backend restart request; the response returns before the shutdown happens. */
export interface RestartResult {
  message: string;
}

/** Result of a daemon reload: how many acknowledged the signal and which could not be verified. */
export interface ReloadResult {
  signaled: number;
  total: number;
  failed: number[];
}

/** Comparison of the running panel version against the latest published GitHub release.
 *  Informational only; the panel never applies updates itself. */
export interface UpdateStatus {
  currentVersion: string | null;
  latestVersion: string | null;
  status: "UPDATE_AVAILABLE" | "UP_TO_DATE" | "UNKNOWN";
  releaseUrl: string | null;
  publishedAt: string | null;
  checkedAt: string;
}

/** Uploads a backup archive; the server validates and stores it under the backups directory. */
export function importBackup(file: File): Promise<BackupInfo> {
  const form = new FormData();
  form.append("file", file);
  return api<BackupInfo>(`${endpoints.backups}/import`, { method: "POST", body: form });
}

/** Seeds sample demo data (users, groups, rules, DNS overrides, certs, connection history).
 *  Throws ApiError with code "demo_seeded" when demo data is already loaded. */
export function demoSeed(force = false): Promise<{ users: number }> {
  return api<{ users: number }>(endpoints.demoSeed, {
    method: "POST",
    body: JSON.stringify({ force }),
  });
}

/** Runs the preflight safety checks before a restart or daemon reload. */
export function runPreflight(): Promise<PreflightResult> {
  return api<PreflightResult>(`${endpoints.system}/preflight`, { method: "POST" });
}

/** Compares the running version against the latest GitHub release (cached server-side for 6h). */
export function fetchUpdateStatus(force = false): Promise<UpdateStatus> {
  return api<UpdateStatus>(`${endpoints.system}/update${force ? "?force=true" : ""}`);
}

/** Gracefully restarts the backend (container restart policy brings it back up). */
export function restartBackend(): Promise<RestartResult> {
  return api<RestartResult>(`${endpoints.system}/restart-backend`, { method: "POST" });
}

/** Reloads every enabled OpenVPN daemon config via SIGHUP. */
export function reloadDaemons(): Promise<ReloadResult> {
  return api<ReloadResult>(`${endpoints.system}/reload-daemons`, { method: "POST" });
}

/** Triggers a browser download for a backend-generated profile file. */
export function downloadOvpn(file: OvpnFile) {
  const blob = new Blob([file.content], { type: "application/x-openvpn-profile" });
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = file.filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}

/** Downloads a backup archive to disk, honoring the backend's attachment filename. */export async function downloadBackup(name: string): Promise<void> {
  const res = await fetch(`${API_BASE}${endpoints.backups}/${encodeURIComponent(name)}/download`, {
    headers: { Authorization: `Bearer ${tokenStore.access}` },
  });
  if (!res.ok) {
    throw new ApiError(res.status, `${res.status} ${res.statusText}`);
  }
  const blob = await res.blob();
  const disposition = res.headers.get("Content-Disposition") ?? "";
  const match = /filename="?([^";]+)"?/.exec(disposition);
  const filename = match?.[1] ?? name;
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url;
  a.download = filename;
  document.body.appendChild(a);
  a.click();
  a.remove();
  URL.revokeObjectURL(url);
}
