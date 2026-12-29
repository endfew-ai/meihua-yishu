# Self-Hosted Reverse Proxy & External Access Guide

Never expose an unauthenticated development server (`DJANGO_DEBUG=true`) directly to the internet.

## Recommended Production Checklist

1. **Generate a strong `DJANGO_SECRET_KEY`** and set `DJANGO_DEBUG=false`.
2. **Restrict `DJANGO_ALLOWED_HOSTS` and `DJANGO_CSRF_TRUSTED_ORIGINS`** to your actual domain(s).
3. **Terminate TLS** using either:
   - **Caddy** (`docker compose --profile public up -d`) with `deploy/Caddyfile` and `PUBLIC_DOMAIN=your-domain.example.com`, or
   - **Cloudflare Tunnel** (`docker compose --profile tunnel up -d`) with `CLOUDFLARED_TOKEN` stored only in `.env`.
4. **Enable HTTPS cookie security flags** in `.env`:
   - `DJANGO_SESSION_COOKIE_SECURE=true`
   - `DJANGO_CSRF_COOKIE_SECURE=true`
   - `DJANGO_USE_X_FORWARDED_HOST=true`
5. **Local Ollama AI (Optional)**:
   - Run `docker compose --profile ai up -d` and set `AI_ENABLED=true` in `.env`.
   - Or configure `AI_PROVIDER=openai_compatible`, `AI_ENDPOINT` / `AI_OPENAI_ENDPOINT`, and `AI_API_KEY` via environment variables.
