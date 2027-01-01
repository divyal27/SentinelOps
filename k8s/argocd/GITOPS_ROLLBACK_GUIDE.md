# Phase 6: Argo CD GitOps Deployment & Rollback via `git revert`

## 1. Apply the Argo CD Application
Make sure `repoURL` in `k8s/argocd/application.yaml` and `image.repository` in `helm/sentinelops/values.yaml` point to your GitHub repo, then run:
```powershell
kubectl apply -f k8s/argocd/application.yaml
kubectl get applications -n argocd
```

## 2. Simulate a Bad Release (Broken Image Tag)
1. Edit `helm/sentinelops/values.yaml` and change `image.tag` to `"does-not-exist-v999"`.
2. Commit and push to `main`:
   ```powershell
   git add helm/sentinelops/values.yaml
   git commit -m "chore: simulate bad release with invalid image tag"
   git push origin main
   ```
3. Watch Argo CD sync the bad commit and Kubernetes enter `ImagePullBackOff` while keeping the old healthy pod alive (because of RollingUpdate + readinessProbe!):
   ```powershell
   kubectl get pods -n sentinelops -w
   ```

## 3. Recover via GitOps (`git revert`)
Never run `kubectl edit` manually—fix the source of truth in Git:
```powershell
git revert HEAD --no-edit
git push origin main
```
Argo CD detects the revert commit within ~3 minutes (or immediately via `argocd app sync sentinelops`), reconciles the Deployment back to the last known good SHA, and pods return to `Running` / `Healthy`.
