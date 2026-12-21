# Deployment

English · [Deutsch](de/deployment.md)

AgentWorkbench is one process and one SQLite file. Pick whichever fits your setup.

## Docker Compose

```bash
git clone https://github.com/thom7e/agentworkbench.git
cd agentworkbench
docker compose up -d
```

- The data lives in the named volume `agentworkbench-data` (`/data/dashboard.db` in the container).
- The container runs as an unprivileged user and has a health check on `/healthz`.
- Change the published port in `docker-compose.yml` if 8000 is taken.

Update:

```bash
git pull
docker compose up -d --build
```

Database changes are applied automatically at start.

## Published Docker image

The `Publish Docker image` workflow tests and publishes `ghcr.io/thom7e/agentworkbench` when a maintainer pushes a `v*` tag. The image becomes available only after the first successful publication. Each image uses the exact Git tag, such as `vX.Y.Z` below (replace it with an available version); no `latest` tag is published.

For a fresh install, without cloning the repository:

```bash
docker run -d --name agentworkbench --restart unless-stopped \
  -p 127.0.0.1:8000:8000 -v agentworkbench-data:/data \
  ghcr.io/thom7e/agentworkbench:vX.Y.Z
```

Open <http://localhost:8000> and choose the admin password. The port is published on loopback only; the non-root user, `/healthz` health check and persistent `/data` directory are the same as in the locally built image. For access from another machine, use the HTTPS reverse-proxy guidance below.

Use either Compose or `docker run`, since the examples share a container name and port. Compose normally prefixes its volume with the project name; the `docker run` example uses the literal `agentworkbench-data` volume. To reuse an existing installation, stop its container first and mount its actual data volume instead. Do not attach the same database to two running instances. Back up the data before changing image versions, and keep the data volume when replacing a container.

The maintainer must [make the GHCR package public](https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry#pushing-container-images) for an unauthenticated `docker pull` or `docker run`; workflow success alone does not establish public visibility.

## Plain Python with systemd

```bash
sudo useradd --system --home /opt/agentworkbench --shell /usr/sbin/nologin awb
sudo git clone https://github.com/thom7e/agentworkbench.git /opt/agentworkbench
cd /opt/agentworkbench
sudo python3 -m venv venv
sudo ./venv/bin/pip install -r requirements.txt
sudo mkdir -p /var/lib/agentworkbench && sudo chown awb:awb /var/lib/agentworkbench
sudo cp examples/deploy/agentworkbench.service /etc/systemd/system/
sudo systemctl daemon-reload && sudo systemctl enable --now agentworkbench
```

The unit in [`examples/deploy/agentworkbench.service`](../examples/deploy/agentworkbench.service) runs `uvicorn` on port 8000 with the database in `/var/lib/agentworkbench`. Update with `git pull && sudo systemctl restart agentworkbench`.

## HTTPS and reverse proxy

If the app is reachable from outside your home or office network, put it behind HTTPS and tell it so:

```
AGENTWORKBENCH_COOKIE_SECURE=1
```

Examples for [Caddy](../examples/deploy/Caddyfile), [nginx](../examples/deploy/nginx.conf) and [Traefik](../examples/deploy/traefik-compose.yml) are in `examples/deploy`. Two details matter:

- The proxy must pass the original **Host** header. The app rejects form posts whose `Origin` does not match the host.
- Login attempts are rate limited per client IP. Uvicorn trusts `X-Forwarded-For` only from `127.0.0.1` by default. If your proxy runs in another container or on another machine, set `FORWARDED_ALLOW_IPS` to the proxy address (or `*` if the app is only reachable through the proxy). Otherwise every login looks like it comes from the proxy.

### Caddy

```
workbench.example.com {
    reverse_proxy 127.0.0.1:8000
}
```

Caddy passes the Host header and obtains the certificate by itself. If Caddy runs in another container, point it at the container name (`reverse_proxy agentworkbench:8000`) and set `FORWARDED_ALLOW_IPS` as above.

### Traefik

[`traefik-compose.yml`](../examples/deploy/traefik-compose.yml) runs Traefik v3 and the published image in one Compose project. Traefik routes by the `Host` rule on the labels, redirects HTTP to HTTPS and gets the certificate from Let's Encrypt. Because Traefik is a separate container, the example sets `FORWARDED_ALLOW_IPS=*`; this is only safe when the app has no published port of its own, as in the example. These examples follow the standard configuration of each proxy and are not tested against every version.

Alternatives to opening a port: a VPN such as WireGuard or Tailscale, or a tunnel with an access policy in front, for example Cloudflare Tunnel with Cloudflare Access. The app has its own login, but an extra layer in front costs little.

## Morning briefing and checks

Two small scripts run on a schedule (systemd timers or cron) next to the web app, with the same `AGENTWORKBENCH_DB`:

| Script | When (example) | What it does |
|---|---|---|
| `checks.py` | daily 06:00 | Runs the [checks](briefing-and-checks.md#checks) of open tasks, ticks off the ones that pass, sends a notification. `--dry` only reports |
| `digest.py` | daily 07:00 | Builds the [briefing](briefing-and-checks.md#the-morning-briefing) and sends it as a push notification. `--print` only prints it |

A systemd unit and timer for the briefing (adapt the paths, repeat for `checks.py`):

```ini
# /etc/systemd/system/agentworkbench-digest.service
[Service]
Type=oneshot
User=awb
WorkingDirectory=/opt/agentworkbench
Environment=AGENTWORKBENCH_DB=/var/lib/agentworkbench/dashboard.db
ExecStart=/opt/agentworkbench/venv/bin/python digest.py

# /etc/systemd/system/agentworkbench-digest.timer
[Timer]
OnCalendar=*-*-* 07:00:00
Persistent=true
[Install]
WantedBy=timers.target
```

Enable with `sudo systemctl enable --now agentworkbench-digest.timer`. `Persistent=true` runs a missed run after the server was off.

Requirements:

- **HTTPS** for push notifications and passkeys, and the app installed on the phone, see [Phone and desktop](phone-and-desktop.md).
- Set **Contact for push messages** and **Your first name** in the settings.
- `pip install -r requirements.txt` after an update brings the push and passkey libraries; the push key is created on first use.

## Backups

Everything is in the database file, including settings, tokens (as hashes) and the admin password hash.

**Consistent copy while the app runs** (works for both installs):

```bash
python3 - <<'EOF'
import sqlite3
src = sqlite3.connect("/var/lib/agentworkbench/dashboard.db")
dst = sqlite3.connect("/backup/dashboard-backup.db")
src.backup(dst)
EOF
```

With Docker:

```bash
docker exec agentworkbench python -c "import sqlite3; s=sqlite3.connect('/data/dashboard.db'); d=sqlite3.connect('/data/backup.db'); s.backup(d)"
docker cp agentworkbench:/data/backup.db ./dashboard-backup.db
```

**Restore:** stop the app, put the file back as `dashboard.db`, start the app.

**Portable export:** **Admin → Data → Download everything as JSON** contains projects, tasks, activity, notes and documents, but not settings or tokens. It is handy to move content between instances.

Schedule the backup (cron, systemd timer) and test a restore once.

## Reset the admin password

There is one admin account. If you forgot the password, remove its hash and set a new one on the setup page:

```bash
python3 -c "import sqlite3; c = sqlite3.connect('dashboard.db'); c.execute(\"DELETE FROM settings WHERE key IN ('admin_hash','secret_key')\"); c.commit()"
```

Then open `/setup`. Removing `secret_key` also signs out every existing session. While no password is set, the first visitor can choose one, so do this on a network you trust. With Docker run the same command inside the container using `/data/dashboard.db`.

## Move to another server

Stop the app, copy `dashboard.db` to the new host, start the app there. Settings, tokens and the password move with it. Set `AGENTWORKBENCH_COOKIE_SECURE` according to the new setup.

## Resources

The app is light: a few dozen MB of memory and no background workers. GitHub and Proxmox data is fetched on demand and cached for one to ten minutes.
