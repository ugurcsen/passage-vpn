# Installation & Deployment

Three deployment paths are supported:

- **Coolify (recommended for a hosted panel)** — one Docker Compose resource
  using the published GHCR images. See [Deploy with Coolify](#deploy-with-coolify).
- **Release tarball** — `install.sh` pulls the same images and publishes the
  panel on a host port. The server does not need the source tree.
- **Development / self-build** — clone the repo and build the images on the host.

## Requirements

- Docker Engine with the Compose plugin (v2.24 or newer; `required` on
  `depends_on` and the `!override` merge key are used)
- `curl` (installer health check) and `openssl` (generates secrets on first run)
- Linux host; the OpenVPN container needs `/dev/net/tun`, `NET_ADMIN`, and
  `SYS_MODULE` (iptables-based access control and the TUN device)

### Host Kernel Requirements

The OpenVPN container uses a TUN device and iptables-based NAT for VPN
client traffic routing. The host kernel **must** have IP forwarding enabled,
otherwise VPN clients can connect but cannot route traffic through the
server (the most common "connected but no internet" symptom).

Verify current state:

```bash
sysctl net.ipv4.ip_forward net.ipv6.conf.all.forwarding
```

Enable permanently:

```bash
sudo tee -a /etc/sysctl.conf <<'EOF'
net.ipv4.ip_forward=1
net.ipv6.conf.all.forwarding=1
EOF
sudo sysctl -p
```

## Production: install from the release tarball

1. **A release already exists for every merge to `main`.** The
   [release workflow](#releases) builds
   `ghcr.io/ugurcsen/passage-vpn/{backend,frontend,openvpn}:<tag>` (and
   `:latest`) and attaches `passage-vpn-<tag>.tar.gz` to the GitHub Release.
   You can also build the same tarball locally from a tagged commit:

   ```bash
   make release     # requires a git tag on HEAD → release/passage-vpn-<tag>.tar.gz
   ```

2. **On the server**, download the tarball and unpack it:

   ```bash
   curl -fsSL -o passage-vpn.tar.gz https://github.com/ugurcsen/passage-vpn/releases/download/<tag>/passage-vpn-<tag>.tar.gz
   tar -xzf passage-vpn.tar.gz
   cd passage-vpn-<tag>
   ```

   The tarball contains `install.sh`, `docker-compose.yml`,
   `docker-compose.publish.yml` (panel host port), `docker-compose.local-db.yml`,
   `docker-compose.external.yml` (migration), `.env.example`, `VERSION`, and
   this README. It does not contain Dockerfiles.

3. **Install** (pull prebuilt images, no build, no source):

   ```bash
   ./install.sh --mode=release --tag=<tag>
   ```

   Because the tarball contains no source directories, plain `./install.sh`
   detects the deploy-only tarball and uses release mode. `--tag` defaults to
   the `VERSION` file in the tarball (the release that was packed), not
   `latest`. `-y` skips prompts and keeps that default.

   The installer creates `.env` from `.env.example` on first run and generates
   the JWT signing secret, the admin password, the internal token, and the
   OpenVPN management-interface password. The admin password is printed at the
   end (also `PASSAGE_ADMIN_PASSWORD` in `.env`).

4. Complete the setup wizard at `http://<server>:<PASSAGE_FRONTEND_PORT>`
   (8080 unless you changed it) and log in as `admin`.

### Upgrades (tarball)

Repeat step 3 with the new tag. `docker compose pull` fetches the new images
and `up -d` recreates the containers. Named volumes (database, PKI, configs,
logs) are kept.

Recreating the stack **restarts OpenVPN and drops every live tunnel**. Do it
in a maintenance window. Clients reconnect on their own; nothing in the panel
can avoid the drop, because the OpenVPN process is replaced.

PostgreSQL is the only supported database. `install.sh` starts the bundled
`db` service (profile `local-db`) when `PASSAGE_DB_URL` is unset or points at
the hostname `db`. A remote server is just the URL:

```dotenv
PASSAGE_DB_URL=jdbc:postgresql://db.example.com:5432/passage
PASSAGE_DB_USER=passage
PASSAGE_DB_PASSWORD=<secret>
```

Leave `COMPOSE_PROFILES` unset in that case; the installer will not start a
local database. Do not point `PASSAGE_DB_URL` at a hostname that merely begins
with `db.` if you still want the bundled database — any URL other than the
service name `db` is treated as remote.

Migrating from an older SQLite release: follow `docs/operations.md`. SQLite
data must be converted into an empty PostgreSQL schema before starting a
PostgreSQL-only build; a SQLite `.dump` cannot be loaded into PostgreSQL.

## Development: build from source

```bash
git clone <repo> && cd passage-vpn
cp .env.example .env        # then adjust (see docs/configuration.md)
./install.sh                # interactive; ./install.sh -y for defaults
```

`make up` is the same stack: base compose, published panel port, local build,
and the bundled database. `make up COMPOSE_PROFILES=` with `PASSAGE_DB_URL`
set uses a remote database instead. `make test` runs the backend and frontend
suites.

## Deploy with Coolify

Coolify v4 → **New Resource → Docker Compose**. Paste `docker-compose.yml`
only. Do not add `docker-compose.build.yml` (that file builds from source)
and do not add `docker-compose.publish.yml` (Coolify's proxy reaches the
frontend on the Docker network).

The file is written for that resource:

- Images are `ghcr.io/ugurcsen/passage-vpn/{openvpn,backend,frontend}` pinned
  by `PASSAGE_IMAGE_TAG`. The default is the concrete tag in `VERSION`, not
  `latest`.
- There is no `container_name`. Coolify names containers itself. Aliases on
  `passage-net` keep `openvpn` and `backend` resolvable, which is what the
  management client and the OpenVPN scripts use.
- Every setting the process needs is a `${PASSAGE_*}` reference, so Coolify
  lists it. Secrets have an empty default and must be filled in. Non-secrets
  have the same defaults as `.env.example`.
- The frontend does not publish a host port. Set the resource domain to the
  panel URL and the frontend's internal port to **80**. Leave "Connect To
  Predefined Network" off unless you have a reason to put OpenVPN on the
  shared proxy network; Coolify already attaches its proxy to the resource
  network.
- Healthchecks cover OpenVPN (idle with no daemon config is healthy), the
  backend (`/actuator/health`), and the frontend. Coolify uses those for
  deploy health.
- `cap_add` (`NET_ADMIN`, `SYS_MODULE`), `devices: /dev/net/tun`, and the IPv6
  forwarding sysctls are in the OpenVPN service. After you save, open
  **Configuration → Deployable Compose** and confirm those keys, the UDP/TCP
  port range, the `openvpn` and `backend` aliases, and the image tag are
  still there **before** the first deploy. If a key was dropped, OpenVPN will
  not pass traffic.
- Bundled Postgres is off unless you set `COMPOSE_PROFILES=local-db`. For a
  database you already run, leave the profile empty and set `PASSAGE_DB_URL`,
  `PASSAGE_DB_USER`, and `PASSAGE_DB_PASSWORD`. The Deployable Compose view
  should then have no `db` service.
- OpenVPN ports default to a single UDP `1194` and TCP `1195`. Widen them
  with `PASSAGE_OPENVPN_PORT`, `PASSAGE_OPENVPN_PORT_END`,
  `PASSAGE_OPENVPN_TCP_PORT`, and `PASSAGE_OPENVPN_TCP_PORT_END` (the host
  range and the container range are the same numbers). Set
  `PASSAGE_OPENVPN_ADMIN_HOST` to the name clients use to connect.
- Set `PASSAGE_CORS_ORIGINS` to the panel origin (`https://vpn.example.com`)
  when the browser is not on the same host as the API.
- Generate `PASSAGE_JWT_SECRET` (≥ 32 bytes), `PASSAGE_INTERNAL_TOKEN`, and
  `PASSAGE_OPENVPN_MGMT_PASSWORD` before the first start. The backend refuses
  the placeholder internal token. Mark those values, plus
  `PASSAGE_DB_PASSWORD` and `PASSAGE_ADMIN_PASSWORD`, as secrets in Coolify.
- `PASSAGE_TRUSTED_PROXIES` defaults to `172.16.0.0/12`, which covers typical
  Docker and Coolify proxy networks.

Do not enable a Coolify deploy webhook on the GitHub Release. Publishing an
image must not restart production by itself. See [upgrading](#upgrading-a-coolify-deployment).

## Migrating an existing Docker Compose install to Coolify

Use this when the stack is already running from this repository (or an older
tarball) and the volumes must be kept. The steps are generic; substitute your
project name, domain, and port ranges.

1. **Back up first.** Copy `.env` and the compose file somewhere outside the
   stack directory. Dump the database (`pg_dump -Fc` against the remote server,
   or `docker compose --profile local-db exec` for the bundled one — see
   `docs/operations.md`). Snapshot the named volumes (`passage-data`,
   `passage-pki`, `passage-ccd`, `passage-config`, `passage-logs`). Do not
   paste `.env` into a ticket or a chat log.

2. **Create the Coolify resource but do not deploy it.** Paste
   `docker-compose.yml`. In Coolify's env UI, set `PASSAGE_IMAGE_TAG` to the
   tag that is **already running**, not to a newer tag and not to `latest`.
   Copy the rest of the variables from the old `.env`. Set the frontend domain
   and internal port 80. Check Deployable Compose as in the section above.

3. **Point the new stack at the old volumes and network** with
   `docker-compose.external.yml` (paste it as an extra Compose file if Coolify
   lets you add one, or merge its `volumes` and `networks` blocks into the
   resource before the first deploy). Defaults match project name `passage`:

   | Compose key | Docker name |
   |---|---|
   | `passage-data` | `passage_passage-data` |
   | `passage-pki` | `passage_passage-pki` |
   | `passage-ccd` | `passage_passage-ccd` |
   | `passage-config` | `passage_passage-config` |
   | `passage-logs` | `passage_passage-logs` |
   | network `passage-net` | `passage_passage-net` |

   If the old project directory name was different, set `PASSAGE_VOLUME_*` and
   `PASSAGE_NETWORK_NAME` to the names from `docker volume ls` and
   `docker network ls`. The network and volumes must already exist. External
   volumes are not given Coolify's resource prefix.

   The network entry uses Compose's `!override` tag so `driver` and
   `enable_ipv6` from the base file are not copied onto an external network.
   Deployable Compose should show `external: true` and the name, and should
   not list a driver. If the editor rejects the tag, delete `driver` and
   `enable_ipv6` under `passage-net` in the saved file and leave `external`
   and `name`.

4. **Stop the old stack without deleting anything:**

   ```bash
   cd /path/to/old/stack
   docker compose stop
   ```

   Do **not** run `docker compose down`. The old file does not mark the
   network external, so `down` deletes `passage_passage-net` and the new stack
   cannot attach. Never run `down -v`.

5. **Remove the old reverse-proxy route** for the panel host, if one exists
   outside this compose file (a Traefik file-provider route, a host nginx
   `proxy_pass`, or a Coolify dynamic config that still targets the old
   published frontend port). Two routes for the same `Host()` will fight, and
   the panel will keep hitting the stopped container. Coolify creates the new
   route from the domain you set on the frontend service.

6. **Deploy** from Coolify. Tunnels drop while OpenVPN restarts. Then check:

   - `cap_add`, `/dev/net/tun`, and the IPv6 sysctls are on the OpenVPN container
   - volume names are the original `passage_passage-*` volumes, not new empty ones
   - `openvpn` and `backend` resolve on the network
   - the VPN ports you set are listening, and the old panel host port is not
   - `https://<panel>` returns the UI with a certificate, and a client can connect
   - the backend log does not show a management-connection error to `openvpn:7505`

Rollback: stop the Coolify resource (so the VPN ports are free), put the old
proxy route back, and `docker compose start` in the old directory. If those
containers were removed, `docker compose up -d` there recreates them on the
same volume names as long as nobody ran `down -v`.

## Upgrading a Coolify deployment

1. Read the GitHub Release for the new tag. Watch for Flyway notes and new
   `PASSAGE_*` variables. Do not deploy an untagged `main` commit, and do not
   follow `:latest`.
2. Announce a maintenance window. SSH to the host must not depend on this VPN.
3. Take a database dump and a volume snapshot.
4. Change **only** `PASSAGE_IMAGE_TAG` (and pull the three images if you want
   them warm). Leave every other variable alone in the same deploy.
5. Deploy. **Every Coolify redeploy, restart, or "pull and restart" recreates
   all three services.** OpenVPN exits, live tunnels drop, and new sessions
   wait until OpenVPN and the backend are healthy again. A frontend-only fix
   has the same effect while these services share one Compose resource. Plan
   the window; do not automate it with a webhook.
6. Repeat the checks from the migration section.

The panel's update banner (`PASSAGE_UPDATE_REPOSITORY`) only reports that a
release exists. It does not pull images or restart anything.

## Releases

Pushing to `main` (a merged pull request, or a direct push) runs
[`.github/workflows/release-on-merge.yml`](../.github/workflows/release-on-merge.yml):

1. It reads git tags, takes the highest `v0.1.0-beta.N`, and chooses `N+1`.
   The next tag after `v0.1.0-beta.30` is `v0.1.0-beta.31`. Commit messages
   are not parsed. `RELEASE_NOTES.md` may describe a future line (it currently
   has notes aimed at v0.2.0); that file does not choose the tag. To leave the
   beta line, change `.github/scripts/next-version.sh` in a pull request first.
2. It commits an update of `VERSION`, the default tag in `docker-compose.yml`,
   and `PASSAGE_IMAGE_TAG` in `.env.example`, with `[skip release]` and
   `[skip ci]` in the message, and pushes that commit to `main`. The published
   compose file therefore defaults to the tag being built, not to the previous
   one and not to `latest`.
3. It calls [`.github/workflows/release.yml`](../.github/workflows/release.yml)
   via `workflow_call`. A tag push made with the default `GITHUB_TOKEN` does
   **not** start other workflows, so the image build has to be invoked in this
   same run. No personal access token is required. Do not replace that push
   with a PAT: `release.yml` would then run twice.
4. Tests run, the three images are pushed to GHCR (`:<tag>` and `:latest`),
   and only then is the annotated git tag created and the GitHub Release
   published (marked latest, not as a GitHub prerelease, consistent with the
   existing beta tags). A failed test or image build leaves no tag. The
   following run sees the untagged pin commit and retries the **same** number
   instead of skipping ahead.

Guards against a second tag for the same commit:

- The pin commit contains `[skip release]`, and a tip that already carries a
  `v*` tag is ignored.
- The workflow has a concurrency group, so two merges serialize. If `main`
  moved, the pin commit is rebased once and a single tag is cut for the new tip.
- An existing tag is never moved.

What you need to allow, once, in the GitHub repository settings (this repo
cannot set them):

- **Actions → General → Workflow permissions → Read and write.** The workflow
  file asks for `contents: write`, and a read-only token cannot push the pin
  commit or the tag.
- **Branch protection on `main` must let `github-actions[bot]` push** that pin
  commit. If every change must go through a pull request, the pin push fails
  and no release is cut. No other secret is used.

`workflow_dispatch` on `release.yml` republishes an **existing** `v*` tag. A
branch name is rejected so a manual run cannot publish images tagged `main`
and overwrite `:latest`.

A commit message that contains `[skip release]` (the pin commit, or one you
write yourself) does not allocate a new number.

## Notes

- **Swagger/OpenAPI is off in the compose default and in `.env.example`**
  (`PASSAGE_API_DOCS_ENABLED=false`). `make backend-dev` still follows
  `application.yml`, which defaults to on. Enable the variable only when you
  want the API surface exposed.
- The backend refuses to start without `PASSAGE_INTERNAL_TOKEN` and
  `PASSAGE_OPENVPN_MGMT_PASSWORD`, and it refuses the placeholder
  `change-me-internal-token`.
- Backups: in a full checkout `make backup` archives the `data/` directory.
  Release-tarball and Coolify deployments should snapshot the named volumes
  and dump PostgreSQL separately. See `docs/operations.md`.
- Image coordinates can be overridden with `PASSAGE_IMAGE_REGISTRY`,
  `PASSAGE_IMAGE_NAMESPACE`, and `PASSAGE_IMAGE_TAG`.
