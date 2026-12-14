# Kubernetes failure catalogue (2026-12-15)

## ImagePullBackOff

~~~
Events:
  Type     Reason     Age                From               Message
  ----     ------     ----               ----               -------
  Normal   Scheduled  28s                default-scheduler  Successfully assigned default/fc-imgpull to taskflow-worker2
  Normal   BackOff    28s                kubelet            spec.containers{fc-imgpull}: Back-off pulling image "localhost:5999/nothing:1"
  Warning  Failed     28s                kubelet            spec.containers{fc-imgpull}: Error: ImagePullBackOff
  Normal   Pulling    17s (x2 over 28s)  kubelet            spec.containers{fc-imgpull}: Pulling image "localhost:5999/nothing:1"
  Warning  Failed     10s (x2 over 28s)  kubelet            spec.containers{fc-imgpull}: Failed to pull image "localhost:5999/nothing:1": failed to pull and unpack image "localhost:5999/nothing:1": failed to resolve reference "localhost:5999/nothing:1": failed to do request: Head "https://localhost:5999/v2/nothing/manifests/1": dial tcp [::1]:5999: connect: connection refused
  Warning  Failed     10s (x2 over 28s)  kubelet            spec.containers{fc-imgpull}: Error: ErrImagePull
~~~

Root cause: the image does not exist at that registry path, so the kubelet cannot pull it and backs off between retries.

## CrashLoopBackOff

~~~
NAME       READY   STATUS             RESTARTS     AGE
fc-crash   0/1     CrashLoopBackOff   1 (9s ago)   28s
boom
~~~

Root cause: the container starts and exits with a non-zero status immediately; Kubernetes keeps restarting it with growing delays. logs --previous shows why.

## OOMKilled

~~~
{"containerID":"containerd://cdd0a027ba900028b42023de3ae43c6edbdde9e85900c5b4e1a44fa91449c568","exitCode":137,"finishedAt":"2026-12-14T23:39:31Z","reason":"OOMKilled","startedAt":"2026-12-14T23:39:30Z"}~~~

Root cause: the process exceeded its 16Mi memory limit, so the kernel killed it (exit code 137).

## Pending (unschedulable)

~~~
Events:
  Type     Reason            Age               From               Message
  ----     ------            ----              ----               -------
  Warning  FailedScheduling  0s (x2 over 29s)  default-scheduler  0/3 nodes are available: 1 node(s) had untolerated taint(s), 2 Insufficient cpu. preemption: 0/3 nodes are available: 3 Preemption is not helpful for scheduling.
~~~

Root cause: the pod requests 64 CPUs and no node has that much allocatable CPU, so the scheduler cannot place it.

## Service with no endpoints

~~~
Warning: v1 Endpoints is deprecated in v1.33+; use discovery.k8s.io/v1 EndpointSlice
NAME             ENDPOINTS   AGE
fc-noendpoints   <none>      29s
{"app":"does-not-exist"}~~~

Root cause: the Service selector (app=does-not-exist) matches no pod labels, so there is nothing to route to.
