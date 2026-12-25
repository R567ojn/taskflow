# Session 9 results (2026-12-25)

~~~
PASS  ingress-nginx controller is ready
PASS  cert-manager is running and the ClusterIssuer is Ready
PASS  certificate taskflow-tls is Ready
PASS  ingress carries explicit timeouts and bounded retries
PASS  HTTPS request through the ingress reaches the app (/healthz ok)
PASS  plain HTTP is redirected to HTTPS (308)
FAIL  unknown host (got 200)
PASS  the served certificate is valid for 89 more days (the number an expiry alert watches)
PASS  all six hops of the request path cleared, each recorded in docs/session9-bisection.md
PASS  chart lints for dev, staging and prod with the timeout and issuer annotations
~~~

## Notes
- No public DNS, so the issuer is self-signed (the manual's stated alternative). Mechanism is identical to Let's Encrypt: Ingress annotation, cert-manager creates a Certificate, stores keys in the taskflow-tls Secret, and renews before expiry.
- Timeouts: connect 2s, read 10s, retries only on error/timeout and 2 tries in total. Reasons are in the comments of deploy/base/ingress.yaml.
- Expiry alert (TC 9.1) is written in docs/alerts/cert-expiry-alert.yaml with the 21 day reasoning. It is applied in Session 11 when Prometheus exists.
- Not done: retry storm measurement (TC 9.2), header canary (TC 9.3), path-based multi-service routing (TC 9.4).
- The dev, staging and prod environments from Session 7 were scaled to zero to save memory.
