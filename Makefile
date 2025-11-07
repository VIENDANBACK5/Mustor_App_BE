.PHONY: help build up down restart logs shell test clean prod

help: ## Show this help message
	@echo 'Usage: make [target]'
	@echo ''
	@echo 'Available targets:'
	@awk 'BEGIN {FS = ":.*?## "} /^[a-zA-Z_-]+:.*?## / {printf "  %-15s %s\n", $$1, $$2}' $(MAKEFILE_LIST)

build: ## Build Docker image
	docker-compose build

up: ## Start services in development mode
	docker-compose up -d
	@echo "✅ Chatbot API is running at http://localhost:8000"
	@echo "📚 API Docs: http://localhost:8000/docs"

down: ## Stop services
	docker-compose down

restart: ## Restart services
	docker-compose restart

logs: ## View logs
	docker-compose logs -f chatbot

shell: ## Open shell in container
	docker exec -it chatbot_api bash

test: ## Run API tests
	@echo "Testing health endpoint..."
	@curl -s http://localhost:8000/api/health | python -m json.tool

clean: ## Remove containers, images, and volumes
	docker-compose down -v
	docker rmi chatbot_app_chatbot 2>/dev/null || true

rebuild: ## Rebuild image without cache
	docker-compose build --no-cache
	docker-compose up -d

prod-build: ## Build for production
	docker-compose -f docker-compose.prod.yml build

prod-up: ## Start in production mode
	docker-compose -f docker-compose.prod.yml up -d
	@echo "✅ Chatbot API (Production) is running at http://localhost:8000"

prod-down: ## Stop production services
	docker-compose -f docker-compose.prod.yml down

prod-logs: ## View production logs
	docker-compose -f docker-compose.prod.yml logs -f

status: ## Show container status
	docker-compose ps

stats: ## Show container resource usage
	docker stats chatbot_api

health: ## Check API health
	@curl -s http://localhost:8000/api/health | python -m json.tool

chat-test: ## Quick chat test
	@curl -X POST "http://localhost:8000/api/chatbot/chat" \
		-H "Content-Type: application/json" \
		-d '{"message": "Hello!"}' | python -m json.tool

spotify-test: ## Quick Spotify test
	@curl -X POST "http://localhost:8000/api/spotify/tracks/search" \
		-H "Content-Type: application/json" \
		-d '{"query": "The Beatles", "limit": 3}' | python -m json.tool
