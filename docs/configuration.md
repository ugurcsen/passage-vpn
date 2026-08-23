# Configuration

All runtime configuration is passed to the services via environment variables
prefixed with `PASSAGE_`. The backend binds them through Spring relaxed binding into
the `passage.*` property tree (`config/OpnlProperties`, `config/AgentProperties`),
so each variable maps to a `application*.yml` entry like
`PASSAGE_DATA_DIR` → `passage.data-dir`.

The canonical template is [`.env.example`](../.env.example): copy it to `.env`
and adjust. `docker-compose.yml` reads `.env` via `env_file` for the backend and
through `${VAR:-default}` substitutions for the rest.

> **Never commit `.env`.** Secrets such as `PASSAGE_JWT_SECRET`,
> `PASSAGE_ADMIN_PASSWORD`, `PASSAGE_INTERNAL_TOKEN` and the OpenVPN management
> passwords must be generated per install (see `install.sh`, which randomizes
> the first two).

## Profile

| Variable | Default | Values | Description |
|---|---|---|---|
| `PASSAGE_PROFILE` | `sqlite` | `sqlite` \| `postgres` \| `agent` | Active Spring profile. `sqlite` is the default portable backend (DB file in the shared volume); `postgres` runs against PostgreSQL — either the compose-managed `db` service (`docker-compose.postgres.yml`) or **any remote PostgreSQL server** via `PASSAGE_DB_URL` (see [PostgreSQL below](#postgresql-local-or-remote)); `agent` turns the instance into a lightweight node agent that registers/heartbeats to a central backend. |

## Branding

| Variable | Default | Description |
|---|---|---|
| `PASSAGE_BRAND_NAME` | `PassageVPN` | Product name shown in the UI. |

## Update indicator

The panel shows a "new version available" hint on the live status page by comparing its own version against the latest GitHub release. It is informational only — the panel never applies updates itself.

| Variable | Default | Description |
|---|---|---|
| `PASSAGE_UPDATE_CURRENT_VERSION` | `dev` (local builds) | Version of the running deployment. Injected automatically into release images at build time (`APP_VERSION` build-arg from the git tag). Local/dev builds fall back to the jar manifest and report status `UNKNOWN`. |
| `PASSAGE_UPDATE_REPOSITORY` | `ugurcsen/passage-vpn` | GitHub `owner/repo` slug queried for the latest release (`releases/latest`). |

## Data & storage

| Variable | Default | Description |
|---|---|---|
| `PASSAGE_DATA_DIR` | `./data` (dev) / `/var/lib/passage` (container) | Top-level runtime data directory. |
| `PASSAGE_DB_URL` | *(unset in `.env`)* — compose: `jdbc:sqlite:/var/lib/passage/passage.db?…` (container volume); local run: `jdbc:sqlite:./data/passage.db?…`; `postgres` profile: `jdbc:postgresql://localhost:5432/passage` | JDBC connection URL. Left unset by default so docker-compose and local runs each pick their own SQLite path; set it explicitly to override — the common case is a remote PostgreSQL server (below). |
| `PASSAGE_DB_USER` | *(empty)* / `passage` (postgres) | Database user (PostgreSQL profile). |
| `PASSAGE_DB_PASSWORD` | *(empty)* / `passage` (postgres) | Database password (PostgreSQL profile). |
| `PASSAGE_PKI_DIR` | `./data/pki` / `/etc/passage/pki/run` | Easy-RSA PKI directory (CA, certs, keys). Set per-environment in `docker-compose.yml`. |
| `PASSAGE_CCD_DIR` | `./data/ccd` / `/etc/passage/ccd` | Per-client config directory (CCD files). |
| `PASSAGE_CONFIG_DIR` | `./data/config` / `/etc/passage/config` | Generated OpenVPN daemon configs, management password files, dnsmasq pinning config. |
| `PASSAGE_SCRIPTS_DIR` | `./data/config/scripts` / `/etc/passage/config/scripts` | Destination of the synchronized OpenVPN scripts (written by the backend). |
| `PASSAGE_SCRIPTS_SRC_DIR` | `./openvpn/scripts` (dev) / `/app/openvpn-scripts` (image) | Source tree the backend syncs scripts from (keeps secrets out of the repo). |
| `PASSAGE_LOG_DIR` | `./data/config/logs` / `/var/log/passage` | OpenVPN daemon logs, status files, PIDs. |
| `PASSAGE_EASY_RSA_BIN` | `easyrsa` | Path to the Easy-RSA binary used by the PKI service. |
| `PASSAGE_PKI_CERT_EXPIRE` | `730` | Validity of newly issued client/server certificates in days. Shorter lifetimes mean a revocation window limited to the CRL is kept short; the CRL is always generated for at least this long. |
| `PASSAGE_INTERNAL_TLS_DIR` | `./data/internal-tls` / `/var/lib/passage/internal-tls` | Internal control-plane CA + keystores (agents' mTLS), bootstrapped on first start. Keep inside the data volume. |

## PostgreSQL (local or remote)

The `postgres` Spring profile makes the backend use PostgreSQL. The database itself can be:

- **Compose-managed** (default): `install.sh --profile=postgres` / `make up` starts a `postgres:16` `db` container and the backend connects to `jdbc:postgresql://db:5432/passage` (uses `docker-compose.postgres.yml`, which also wires up `depends_on`).
- **Remote / existing server**: the override file is not used at all. The backend connects straight to any reachable PostgreSQL. Nothing forces PostgreSQL into compose.

Remote setup — set these in `.env`:

```dotenv
PASSAGE_PROFILE=postgres
PASSAGE_DB_URL=jdbc:postgresql://db.example.com:5432/passage
PASSAGE_DB_USER=passage
PASSAGE_DB_PASSWORD=<secret>
```

then start with a plain `docker compose up -d` (or `make up`). Requirements:

- The database must be **reachable from the host/container** and the credentials must allow schema creation — Flyway applies the `db/migration-postgresql` migration set on first boot (`application-postgres.yml`). Use an empty database.
- Migrations are SQLite-portable but written for the PostgreSQL set (Boolean `TRUE`/`FALSE`); see the comments in `application-postgres.yml`.
- The backend fails fast with an actionable message if `PASSAGE_PROFILE=postgres` is set while `PASSAGE_DB_URL` still resolves to SQLite (`config/DatabaseProfileCheck`).

## Security & auth

| Variable | Default | Description |
|---|---|---|
| `PASSAGE_JWT_SECRET` | *(required)* | JWT signing secret, **minimum 32 bytes (256 bits)**. The backend refuses to start with a shorter value (`security/JwtService`). Generate with `openssl rand -base64 48`. |
| `PASSAGE_ADMIN_PASSWORD` | `change-me` | Bootstrap admin password used by the setup wizard and `make seed-admin`. |
| `PASSAGE_INTERNAL_TOKEN` | *(required)* | Shared secret guarding the `/internal/**` script-facing endpoints (openvpn scripts, seed endpoints). The backend **refuses to start** when unset or still equal to the placeholder `change-me-internal-token` (`security/SecurityBootstrapCheck`). Generate with `openssl rand -hex 32`; the openvpn container must use the same value. |
| `PASSAGE_BOOTSTRAP_TOKEN` | *(optional)* | Extra secret guarding the bootstrap-only seed endpoints (`/internal/seed-admin`, `/internal/seed-demo`). When set, requests must present `X-Bootstrap-Token`. Unlike `PASSAGE_INTERNAL_TOKEN` this value is never exposed to the OpenVPN container, so a compromised gateway cannot re-create an admin account. Generate with `openssl rand -hex 32`. |
| `PASSAGE_AUTH_PROVIDER` | `local` | Authentication provider. |
| `PASSAGE_AUTH_RATE_LIMIT_MAX` | `20` | Login attempts allowed per rate-limit window. |
| `PASSAGE_AUTH_RATE_LIMIT_WINDOW` | `60` | Rate-limit window in seconds. |
| `PASSAGE_DEMO_MODE` | `false` | Auto-seed the demo dataset (sample users/groups/rules) on first boot after setup. Manual seeding any time: `make seed-demo`. |

## OpenVPN integration

| Variable | Default | Description |
|---|---|---|
| `PASSAGE_OPENVPN_MGMT_HOST` | `openvpn` | Hostname/IP of the OpenVPN management interface. |
| `PASSAGE_OPENVPN_MGMT_PORT` | `7505` | Management interface TCP port (per-daemon; daemon 0 = 7505). |
| `PASSAGE_OPENVPN_MGMT_PASSWORD` | *(required)* | Password of the local OpenVPN management interface. The backend **refuses to start** when unset, and writes the value into every daemon's management password file — it must match what the gateway's management socket enforces. Generate with `openssl rand -base64 24`. |
| `PASSAGE_OPENVPN_ADMIN_HOST` | `localhost` | VPN server admin hostname/IP pushed to clients as the endpoint to connect to. |
| `PASSAGE_INTERNAL_BASE_URL` | `http://backend:8080` | Base URL the OpenVPN scripts use to call back into the backend (`/internal/**`). |
| `PASSAGE_INTERNAL_MTLS_PORT` | `9443` | Port of the internal control-plane mTLS listener (agents talk to this endpoint). |

## Server & networking

| Variable | Default | Description |
|---|---|---|
| `PASSAGE_SERVER_PORT` | `8080` | Backend HTTP port. In docker-compose the listener is **not published to the host** (all traffic enters via the frontend nginx on port 80); it is only used for local development (`make backend-dev`). |
| `PASSAGE_LOG_LEVEL` | `INFO` | Root log level. |
| `PASSAGE_TOMCAT_THREADS` | `50` | Max Tomcat request threads (bounded: the panel is a fleet admin tool, not a public API). |
| `PASSAGE_TRUSTED_PROXIES` | `172.16.0.0/12` | CIDR ranges allowed to set `X-Forwarded-For` (reverse-proxy IPs). Default covers Docker's default bridge subnets. |
| `PASSAGE_API_DOCS_ENABLED` | `true` | Swagger UI + OpenAPI docs (`/swagger-ui.html`, `/v3/api-docs`). Off by default in shipped `.env.example` so the API surface stays hidden in production; enable for development. |

## Frontend & compose ports

Compose publishes a **range** of host ports for each protocol, and the backend
auto-assigns new OpenVPN daemons from that range. A daemon's configured port is
the container listen port *and* the port advertised in `.ovpn`, so the container
port always equals the host-published port (identity mapping). Leave a daemon's
**Port** empty in the UI to auto-assign the next free port of its protocol
range; an explicit port must lie inside the published range
(`daemon_port_not_published`). To run more than one daemon, widen the `*_END`
variable of the protocol(s) you need and recreate the stack. Remote-node
gateways publish their own independent ranges (`PASSAGE_NODE_OPENVPN_*`); their
daemons must specify an explicit port. Full flow and error codes:
`docs/architecture.md` §5.1.

| Variable | Default | Description |
|---|---|---|
| `PASSAGE_FRONTEND_PORT` | `80` | Host port mapped to the frontend (nginx) container. |
| `PASSAGE_VITE_PROXY_TARGET` | `http://localhost:8080` | Dev-only: backend target of the Vite dev-server proxy (`/api`, `/share`, `/ws`) in `frontend/vite.config.ts`. Not used by the production nginx image. |
| `PASSAGE_OPENVPN_PORT` | `1194` | Start (base) of the host port range mapped to the OpenVPN UDP listeners. A daemon's configured port is both the container listen port and the externally advertised port, so daemons must use ports inside the published range. |
| `PASSAGE_OPENVPN_PORT_END` | `1194` | End of the host UDP range. Defaults to the base (single port); widen it (e.g. `1199`) to publish more UDP daemon ports. The backend auto-assigns a new daemon the next free port of its protocol range and rejects explicit ports outside it (`daemon_port_not_published`). |
| `PASSAGE_OPENVPN_TCP_PORT` | `1195` | Start (base) of the host port range mapped to the OpenVPN TCP listeners. |
| `PASSAGE_OPENVPN_TCP_PORT_END` | `1195` | End of the host TCP range (see `PASSAGE_OPENVPN_PORT_END`). |

## Deployment images (release mode)

When deploying from a release tarball (`install.sh --mode=release`), the images
are pulled from a container registry instead of being built from source, so the
server never needs the source tree or a build toolchain.

| Variable | Default | Description |
|---|---|---|
| `PASSAGE_IMAGE_REGISTRY` | `ghcr.io` | Container registry hosting the prebuilt images. |
| `PASSAGE_IMAGE_NAMESPACE` | `ugurcsen/passage-vpn` | Registry path (GitHub owner/repo). Images live at `<registry>/<namespace>/{backend,frontend,openvpn}:<tag>`. |
| `PASSAGE_IMAGE_TAG` | `latest` | Image tag; `install.sh --tag=vX.Y.Z` sets this automatically. |

The CI `release.yml` workflow builds and pushes these images on version tags and
attaches the deploy tarball to the GitHub Release.

## Remote node gateway (`PASSAGE_PROFILE=agent`, compose profile `node`)

A gateway node runs two containers: `passage-node-openvpn` (the local OpenVPN
daemons) and `passage-agent` (the backend in `agent` profile, which registers the
node, heartbeats, and pulls its config bundle from the central backend). Start
both on the gateway host with

```bash
docker compose --profile node up -d passage-node-openvpn passage-agent
```

The gateway containers share the `passage-node-pki`/`passage-node-ccd`/
`passage-node-config`/`passage-node-logs` volumes. The agent provisions those volumes
from the central bundle; the openvpn container consumes them read-only, exactly
like the central stack, so the pulled daemon configs are valid verbatim. The
pulled bundle is applied atomically and only when its content hash changes; the
agent also reconciles stale managed files (previous daemon configs, revoked
client CCD entries, etc.).

| Variable | Default | Description |
|---|---|---|
| `PASSAGE_AGENT_CENTRAL_BASE_URL` | `https://backend:9443` | Central backend base URL (internal mTLS endpoint). |
| `PASSAGE_AGENT_NODE_NAME` | *(required)* | Unique node name the agent registers under. |
| `PASSAGE_AGENT_MGMT_HOST` | `openvpn` | Management interface host of the local OpenVPN gateway. |
| `PASSAGE_AGENT_MGMT_PORT_BASE` | `7505` | Management interface port base of the local gateway. |
| `PASSAGE_AGENT_MGMT_PASSWORD` | *(required)* | Password of the remote gateway's own management interface. |
| `PASSAGE_AGENT_ADMIN_IP` | *(empty)* | Admin IP reported for the node. |
| `PASSAGE_AGENT_HEARTBEAT_SECONDS` | `30` | Heartbeat interval to the central backend. |
| `PASSAGE_AGENT_SYNC_SECONDS` | `60` | Config-bundle pull interval. The agent downloads the node's bundle (daemon configs, PKI incl. the CRL, CCD, scripts, dnsmasq) from `POST /internal/node/config` and applies it atomically only when its content hash changed. |
| `PASSAGE_AGENT_TLS_CA` | `/etc/passage/agent/tls/ca.crt` | mTLS client CA file (issued by the central backend via `POST /api/admin/nodes/{id}/agent-cert`). |
| `PASSAGE_AGENT_TLS_CERT` | `/etc/passage/agent/tls/client.crt` | mTLS client certificate. |
| `PASSAGE_AGENT_TLS_KEY` | `/etc/passage/agent/tls/client.key` | mTLS client private key. |
| `PASSAGE_AGENT_TLS_DIR` | `./data/agent-tls` | **Host** directory holding the agent TLS files; mounted read-only into the agent container at `/etc/passage/agent/tls`. |
| `PASSAGE_NODE_INTERNAL_BASE_URL` | `http://backend:8080` | Base URL the remote gateway's OpenVPN scripts (`verify-user-pass`, `client-connect`, ...) use to call back into the **central** backend. The default only works when the gateway shares the central Docker network; a real remote gateway must point this at a reachable central address (e.g. `https://vpn.example.com:9443`). |
| `PASSAGE_NODE_OPENVPN_PORT` | `1196` | Start (base) of the host port range mapped to the remote gateway's UDP listeners. |
| `PASSAGE_NODE_OPENVPN_PORT_END` | `1196` | End of the remote gateway's UDP range (see `PASSAGE_OPENVPN_PORT_END`). |
| `PASSAGE_NODE_OPENVPN_TCP_PORT` | `1197` | Start (base) of the host port range mapped to the remote gateway's TCP listeners. |
| `PASSAGE_NODE_OPENVPN_TCP_PORT_END` | `1197` | End of the remote gateway's TCP range. |

## OpenVPN container firewall (runtime-injected)

These variables are **not read from `.env`**. The openvpn container entrypoint
extracts the values from the backend-generated daemon configs and injects them
into `apply-rules.sh`. They are listed for completeness.

| Variable | Default | Description |
|---|---|---|
| `PASSAGE_VPN_POOL` | *(derived)* | VPN client IPv4 subnet in CIDR form (required by `apply-rules.sh`). |
| `PASSAGE_VPN_POOL6` | *(derived)* | VPN client IPv6 subnet in CIDR form (optional; enables the dual-stack ip6tables rules). |
| `PASSAGE_FIREWALL_IFACE` | `eth0` | Uplink interface the VPN pool is routed out of. |
| `PASSAGE_NETWORK_MODE` | `nat` | `nat` (masquerade) or `routed` (no NAT; replies must be routed back). |

`PASSAGE_DOMAINS` / `PASSAGE_DOMAINS6` are iptables chain names, **not** environment
variables.
