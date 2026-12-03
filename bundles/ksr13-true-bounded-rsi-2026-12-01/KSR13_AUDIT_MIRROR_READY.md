# Audit Mirror Activation Guide (`audit.cainstudio.online`)

Current state: External DNS `NXDOMAIN` (cannot be modified from inside the server without domain registrar API credentials).

## 2-Step Activation (Owner Action)
1. At your DNS registrar for `cainstudio.online`, add an `A` record for `audit` pointing to this server's public IPv4 address (same IP as `cainstudio.online`).
2. Add the Traefik router for `Host('audit.cainstudio.online')` in `/etc/traefik/dynamic/routes.yaml` routing to the read-only evidence surface (port `8480`) with Let's Encrypt TLS, then verify `curl -I https://audit.cainstudio.online/` returns `HTTP/2 200`.
