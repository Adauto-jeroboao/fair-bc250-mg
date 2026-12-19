# Local FAIR Data Point

Requires Docker Desktop running.

```
cd fdp
docker compose up -d
```

Open http://localhost:8080 (first start takes a minute or two). Images: FAIR Data Point 1.18 with MongoDB 7.0
(FDP 1.18 does not work with MongoDB older than 4.2).

Load our metadata schemas and the catalogue records, replace the default root record ("My FAIR Data Point",
lorem ipsum, "Default Publisher") with this FAIR Data Point's title, description, publisher and license, and
save the records in `metadata/fdp-records/` (the root record as `fdp.ttl`):

```
python scripts/06_publish_fdp.py
```

Default accounts from the FDP docs (local use only, change before any public deployment):

| User | Role | Password |
|---|---|---|
| albert.einstein@example.com | admin | password |
| nikola.tesla@example.com | user | password |

Stop: `docker compose down` (data stays in `fdp-store/` and `mongo/`).
Reset everything: `docker compose down` then delete `fdp-store/` and `mongo/`.

Docs: https://docs.fairdatapoint.org/en/latest/ · Spec: https://specs.fairdatapoint.org/
