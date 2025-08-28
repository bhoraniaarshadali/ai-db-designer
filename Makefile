
.PHONY: build run stop logs test lint sbom

build:
	docker build -t ai-db-designer:latest .

run:
	docker compose up -d --build

stop:
	docker compose down

logs:
	docker compose logs -f

test:
	# Placeholder: run unit tests when added
	@echo "No tests yet. Add tests under tests/ and wire here."

lint:
	@echo "Lint placeholder. Add ruff/flake8 later."

sbom:
	@echo "SBOM placeholder. Use syft/grype in CI to generate and scan."
