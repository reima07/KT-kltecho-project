# SPEC (Current Target) — v0.1.x

## Scope
- GET /me/subscriptions, /me/resource-groups, /me/scopes, /healthz
- Auth: DefaultAzureCredential (local az login)

## Acceptance Criteria
- 각 엔드포인트 200 응답, 오류 시 4xx/메시지 명확
- P50 < 1s (best-effort)

## Out of Scope
- RBAC/Policy/Apply — v0.2+에서

