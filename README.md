# Sidecar Pattern Implementation

This project demonstrates the sidecar pattern in a multi-service architecture using Docker Compose.

It includes three simple application services (`user-service`, `product-service`, `order-service`), each with dedicated sidecars for logging and metrics collection.

## Services

*   **Application Services (Node.js)**: Expose simple endpoints (`/health`, `/`, `/metrics`). They write structured JSON logs to a shared volume at `/var/log/app/app.log`.
*   **Logging Sidecar (Python)**: Tails the application's log file, enriches the JSON payload with `service_name` and `environment`, and forwards it to the log aggregator.
*   **Metrics Sidecar (Python)**: Polls the application's `/metrics` endpoint, parses the Prometheus text format, injects labels (`service_name`, `environment`), and exposes a new `/metrics` endpoint on port `9100` (mapped to `9101`, `9102`, `9103` on the host).
*   **Mock Log Aggregator (Node.js)**: Receives log payloads via `POST /logs` and serves the last 10 logs via `GET /logs`.

## Setup and Running

1.  Copy `.env.example` to `.env` (optional, as defaults are provided in docker-compose.yml):
    ```bash
    cp .env.example .env
    ```

2.  Start the entire stack using Docker Compose:
    ```bash
    docker-compose up -d --build
    ```

## Verification

### 1. Check Service Health
Ensure all containers are running and healthy:
```bash
docker-compose ps
```

### 2. Trigger Logs
Send requests to the application endpoints to generate logs:
```bash
curl http://localhost:3001/
curl http://localhost:3001/health
curl http://localhost:3002/
curl http://localhost:3003/
```

### 3. Verify Log Aggregator
Check the mock log aggregator to see the enriched logs:
```bash
curl http://localhost:8080/logs
```
You should see JSON objects containing `service_name` and `environment` fields along with the original log data.

### 4. Verify Enriched Metrics
Fetch metrics from the sidecars to see the enriched labels:
```bash
curl http://localhost:9101/metrics  # User Service
curl http://localhost:9102/metrics  # Product Service
curl http://localhost:9103/metrics  # Order Service
```
You should see output like:
```text
# HELP http_requests_total The total number of HTTP requests.
# TYPE http_requests_total counter
http_requests_total{method="GET",path="/health",service_name="user-service",environment="development"} 2
```

## Stopping the Stack
```bash
docker-compose down -v
```
