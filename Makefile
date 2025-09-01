build:
	docker build -t fastapi-app .

run:
	docker run -p 8000:8000 fastapi-app

all: build run
	
dev:
	docker run -it -p 8000:8000 -v $(PWD):/app --workdir /app fastapi-app /bin/bash -c "service postgresql start && uvicorn main:app --host 0.0.0.0 --port 8000 --reload"
