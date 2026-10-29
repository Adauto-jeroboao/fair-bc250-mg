# Local FAIR Data Point

Requires Docker Desktop running.

```
cd fdp
docker compose up -d
```

Open http://localhost:8080 (first start takes a minute or two).

Default accounts from the FDP docs (local use only, change before any public deployment):

| User | Role | Password |
|---|---|---|
| albert.einstein@example.com | admin | password |
| nikola.tesla@example.com | user | password |

Stop: `docker compose down` (data stays in `fdp-store/` and `mongo/`).
Reset everything: `docker compose down` then delete `fdp-store/` and `mongo/`.

Docs: https://docs.fairdatapoint.org/en/latest/ · Spec: https://specs.fairdatapoint.org/
