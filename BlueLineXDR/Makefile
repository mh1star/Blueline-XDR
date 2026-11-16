.PHONY: test up down logs

test:            ## run unit tests (no Docker needed)
	PYTHONPATH=platform-core:platform-core/auth:forensics-module/evidence-collector:platform-core/api-gateway:automation-module/routing-engine:automation-module/approval-system:automation-module/incident-workflow:forensics-module/forensics-hub:endpoint-module/wazuh-connector:network-module/suricata-connector \
	python3 -m unittest discover -s platform-core/tests -t . -v

up:              ## start the services that exist in compose (needs .env)
	docker compose up -d --build

down:
	docker compose down

logs:
	docker compose logs -f --tail=100
