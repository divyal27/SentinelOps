# Runbook: Bad Deployment / High 5xx Error Rate (`SentinelOpsHighErrorRate`)

## Trigger
- Alert: `SentinelOpsHighErrorRate` (5xx rate > 5% over 2 minutes)
- Or Argo CD shows `Degraded` / `ImagePullBackOff` after a new commit.

## 1. Triage
1. Inspect recent commits:
   ```powershell
   git log -n 5 --oneline
   ```
2. Check pod events and Argo CD sync status:
   ```powershell
   kubectl get pods -n sentinelops
   kubectl get application sentinelops -n argocd
   ```

## 2. Immediate Rollback (GitOps)
Restore the last known good state in Git so Argo CD automatically reconciles:
```powershell
git revert <bad-commit-sha> --no-edit
git push origin main
```

## 3. Verification
- Confirm Argo CD status returns to **Synced / Healthy**.
- Confirm `/ready` returns `200 OK` and 5xx rate drops to `0%`.
- Write a blameless postmortem from the actual timestamps and logs.
