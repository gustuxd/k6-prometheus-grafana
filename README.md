# k6 + Prometheus + Grafana load testing stack

Minimal stack to see **k6**, **Prometheus**, and **Grafana** in action.

## Quick start
### 1. Start the stack (API + Prometheus + Grafana)

```bash
docker compose up -d
```

### 2. Run the load test with k6
```bash
docker compose --profile loadtest run --use-aliases k6
```

### 3. Visualize test metrics
Open the Grafana dashboard locally: `http://localhost:9090`
Import the [k6 Prometheus dashboard](https://grafana.com/grafana/dashboards/19665-k6-prometheus/)
![Dashboard visualization example](./assets/grafana_example.png)

## Resources
- API docs: [http://localhost:8000/docs](http://localhost:8000/docs)  
- Prometheus: [http://localhost:9090](http://localhost:9090)  
- Grafana: [http://localhost:3000](http://localhost:3000) (login: `admin` / `admin`)
