# Rollout boundary and review checklist

The review branches are source preparation. They do not update the already hosted services. No new server access, credentials, proxy, domain, service configuration or deployment pipeline was changed in this task.

## Existing portfolio service

Use the **existing server checkout/deployment procedure**, fetch the reviewed `review4-ready` branch in `dan38-cmyk/my-app-studio`, and update only this application's code. Keep its runtime database, environment and signing key. The article additions do not need a database migration. Use the existing app restart/build command; the service/Compose project name is not guessed here.

## Existing SQL service

Fetch the reviewed `review4-ready` branch in `dan38-cmyk/RAG-Research` in the existing app checkout and update its code. Preserve its model environment and SQLite runtime. Use the existing `is373-rag.service` restart procedure, without printing keys or overwriting its environment. New `RAG_RUNTIME` is optional; the existing `runtime/` default is retained. Do not reimport merely to update the interface or replace historical evidence with a new run.

## Verify after rollout

```sh
python scripts/check_review_deployment.py
```

This checks the four new portfolio routes and the new RAG interface/health. Only when the new interface is detected does it send an explicit **evidence-only** question; it does not call a model or mutate a server. A failed check means the new version is not verified live. Independently try an actual model answer from the configured service for the class demonstration and inspect its citation; keep that distinct from evidence-only mode and saved historical runs.

## Group component

Keep Daniel’s component separate until Megan reviews it. Use its local adapter to test the existing shared backend. If the group adopts the component, create a new shared release with the new assets and explicit routes, rerun release checks, then deploy only that app through the team’s existing procedure. The old checked-release tag remains intact. Daniel’s component preparation does not authorize changes to Megan’s server.

## Before sharing for Improve

- Open the actual new deployed portfolio articles and verify working demo/code links.
- Confirm the new RAG interface is deployed and a model answer or honest unavailable state appears correctly.
- Share a task, not an explanation of how to pass it; record what Megan actually encounters.
- Preserve an issue, fix and same-task retry for each required project. Do not retrospectively label today’s preparation as a peer-requested fix.
