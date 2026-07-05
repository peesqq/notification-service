COMPOSE=docker compose

up:
	$(COMPOSE) up --build

up-d:
	$(COMPOSE) up --build -d

down:
	$(COMPOSE) down

stop:
	$(COMPOSE) stop

restart:
	$(COMPOSE) down
	$(COMPOSE) up --build

logs:
	$(COMPOSE) logs -f

web-logs:
	$(COMPOSE) logs -f web

worker-logs:
	$(COMPOSE) logs -f worker

migrate:
	$(COMPOSE) exec web python manage.py migrate

makemigrations:
	$(COMPOSE) exec web python manage.py makemigrations

createsuperuser:
	$(COMPOSE) exec web python manage.py createsuperuser

test:
	$(COMPOSE) exec web python manage.py test

shell:
	$(COMPOSE) exec web python manage.py shell

bash:
	$(COMPOSE) exec web bash

build:
	$(COMPOSE) build --no-cache

lint-check:
	$(COMPOSE) exec web python manage.py check

ps:
	$(COMPOSE) ps

clean:
	$(COMPOSE) down -v