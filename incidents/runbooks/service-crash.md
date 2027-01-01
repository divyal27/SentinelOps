# Runbook: Service Crash (`SentinelOpsDown` / CrashLoopBackOff)

## Trigger
- Alert: `SentinelOpsDown` (`up{job="sentinelops-api"} == 0` for 30s)
- Symptom: `GET /health` fails or Kubernetes pod shows `CrashLoopBackOff` / `Error`.

## 1. Triage (First 2 Minutes)
### Docker Compose
```powershell
docker ps -a --filter "name=sentinelops"
docker logs --tail 50 sentinelops-api
```
### Kubernetes (`kind`)
```powershell
kubectl get pods -n sentinelops
kubectl describe pod -n sentinelops -l app.kubernetes.io/component=api
kubectl logs -n sentinelops -l app.kubernetes.io/component=api --previous --tail=50
```

## 2. Common Root Causes
- Unhandled exception / OOMKill (`Exit Code 137`)
- Broken environment variable or missing secret (`DATABASE_URL`)
- Database unreachable (`sentinelops-db` down)

## 3. Mitigation & Recovery
- If caused by a recent release, **roll back via GitOps**:
  ```powershell
  git revert HEAD --no-edit
  git push origin main
  ```
- If caused by OOMKill, inspect memory usage (`docker stats` / `kubectl top pods`) and adjust limits or fix the leak.
- Verify recovery:
  ```powershell
  Invoke-RestMethod http://localhost:8000/health
  Invoke-RestMethod http://localhost:8000/ready
  ```

## 4. Follow-Up
- Open a blameless postmortem using `incidents/postmortems/POSTMORTEM_TEMPLATE.md`.
