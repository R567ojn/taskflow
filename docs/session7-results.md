# Session 7 results (2026-12-25)

~~~
PASS  helm lint passes for dev, staging and prod
PASS  all three environments render to valid Kubernetes YAML
PASS  values change the output: dev has 1 replica and no HPA, prod has an HPA
PASS  image.digest takes precedence over the tag
PASS  prod Deployment omits replicas (the HPA owns the count)
PASS  release taskflow-dev is deployed in namespace dev
PASS  release taskflow-staging is deployed in namespace staging
PASS  release taskflow-prod is deployed in namespace prod
PASS  all three environments answer /healthz with version 1.0.0
PASS  dev, staging and prod run the identical image (one artefact, not rebuilt)
PASS  prod runs at least 4 API pods (HPA minimum)
PASS  helm test: /healthz check passed in dev
PASS  NOTES.txt prints the right verification command
PASS  reviewed the 1.0.0 to 1.1.0 change before applying (helm diff plugin)
PASS  prod upgraded to 1.1.0 and rolled back to 1.0.0 (revision 3 Rollback to 1)
~~~

## Notes
- The chart is deployed to three namespaces (dev, staging, prod) from one artefact. Differences live only in values-dev.yaml, values-staging.yaml and values-prod.yaml.
- Images are loaded into kind from the local Docker daemon, so promotion by registry digest was demonstrated with the identical image ID in all three environments; image.digest takes precedence over the tag when set.
- Why build once and promote by digest (TC 7.3 explanation): if staging rebuilt the image, an unpinned dependency could resolve to a different version than in dev, so staging would run code nobody tested. Promoting the digest guarantees the exact bytes that passed the tests are what runs in every environment.
- Not done in this run: the Kustomize reimplementation (TC 7.1), a deliberately broken staging build (TC 7.3 practical part), kube-score or polaris (TC 7.4).
