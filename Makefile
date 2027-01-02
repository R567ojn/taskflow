# Usage: make verify | make bootstrap | make destroy
CLUSTER ?= taskflow-demo
NS ?= demo
.PHONY: verify bootstrap destroy
verify: ## lint, format, tests, chart lint and render for every environment
	ruff check . && ruff format --check .
	python -m pytest -q
	for e in dev staging prod; do helm lint charts/taskflow -f charts/taskflow/values-$$e.yaml >/dev/null || exit 1; helm template t charts/taskflow -f charts/taskflow/values-$$e.yaml >/dev/null || exit 1; done; echo "charts OK"
bootstrap: ## create a kind cluster, build the image, deploy datastores and the chart (needs docker, kind, kubectl, helm)
	kind create cluster --name $(CLUSTER)
	docker build -t taskflow:local .
	kind load docker-image taskflow:local --name $(CLUSTER)
	kubectl create namespace $(NS) --dry-run=client -o yaml | kubectl apply -f -
	kubectl -n $(NS) create secret generic db-credentials --from-literal=POSTGRES_USER=taskflow --from-literal=POSTGRES_PASSWORD=$$(openssl rand -hex 12) --from-literal=POSTGRES_DB=taskflow
	kubectl -n $(NS) apply -f deploy/base/datastores.yaml
	kubectl -n $(NS) rollout status statefulset/postgres --timeout=300s
	helm upgrade --install taskflow charts/taskflow -n $(NS) --set image.tag=local --set ingress.enabled=false --set autoscaling.enabled=false --set replicaCount=1 --set worker.replicaCount=1 --wait --timeout 5m
	echo "up: kubectl -n $(NS) port-forward svc/taskflow 8080:80"
destroy: ## delete the demo cluster
	kind delete cluster --name $(CLUSTER)
