# Request path bisection (2026-12-25)
Each hop is checked from a known position; a hop is only cleared when its check passes.

## 1. Is a rule defined?
~~~
NAME       CLASS   HOSTS                   ADDRESS   PORTS     AGE
taskflow   nginx   taskflow.localtest.me             80, 443   4s
~~~
Result: cleared.

## 2. Host, path, TLS secret, backend
~~~
Rules:
  Host                   Path  Backends
  ----                   ----  --------
  taskflow.localtest.me  
                         /   taskflow:http (10.244.2.3:8000,10.244.2.4:8000,10.244.2.6:8000)
Annotations:             cert-manager.io/cluster-issuer: selfsigned
~~~
Result: cleared.

## 3. Does the Service select pods?
~~~
NAME             ADDRESSTYPE   PORTS   ENDPOINTS                          AGE
taskflow-q4qwh   IPv4          8000    10.244.2.3,10.244.2.4,10.244.2.6   10d
~~~
Result: cleared.

## 4. Does the app answer inside the cluster?
~~~
{"status":"ok","version":"1.0.0"}All commands and output from this session will be recorded in container logs, including credentials and sensitive information passed through the command prompt.
If you don't see a command prompt, try pressing enter.
warning: couldn't attach to pod/tmp, falling back to streaming logs: Internal error occurred: Internal error occurred: error attaching to container: container is in CONTAINER_EXITED state
{"status":"ok","version":"1.0.0"}pod "tmp" deleted from default namespace
~~~
Result: cleared.

## 5. What does the controller say?
~~~
127.0.0.1 - - [25/Dec/2026:02:48:07 +0000] "GET /healthz HTTP/2.0" 200 33 "-" "curl/8.18.0" 46 0.004 [default-taskflow-http] [] 10.244.2.3:8000 33 0.003 200 0503f574002ed6944da95d9fe3536105
127.0.0.1 - - [25/Dec/2026:02:48:07 +0000] "GET /healthz HTTP/2.0" 200 33 "-" "curl/8.18.0" 46 0.003 [default-taskflow-http] [] 10.244.2.3:8000 33 0.003 200 cc774b6ff6ece50c83ffeb8fafb9a1e0
127.0.0.1 - - [25/Dec/2026:02:48:07 +0000] "GET /healthz HTTP/1.1" 308 164 "-" "curl/8.18.0" 92 0.000 [default-taskflow-http] [] - - - - 71dc69688d3700ed7d465b6f5260150d
~~~
Result: cleared.

## 6. Is the certificate valid?
~~~
notBefore=Dec 25 02:48:04 2026 GMT
notAfter=Mar 25 02:48:04 2027 GMT
~~~
Result: cleared.
