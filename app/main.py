import sqlite3

from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
from fastapi import FastAPI, HTTPException
from fastapi.responses import Response

from app.database import init_db, get_connection
from app.models import UserCreate, UserResponse

app = FastAPI(title="Users API", version="1.0.0")

# Prometheus metrics
REQUEST_COUNT = Counter(
    "api_requests_total",
    "Total API requests",
    ["method", "endpoint", "status"],
)
REQUEST_LATENCY = Histogram(
    "api_request_duration_seconds",
    "Request latency in seconds",
    ["method", "endpoint"],
    buckets=(0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0),
)


@app.on_event("startup")
def startup() -> None:
    init_db()


@app.post("/users", response_model=UserResponse)
def create_user(user: UserCreate) -> UserResponse:
    with REQUEST_LATENCY.labels(method="POST", endpoint="/users").time():
        with get_connection() as conn:
            try:
                cur = conn.execute(
                    "INSERT INTO users (name, email) VALUES (?, ?)",
                    (user.name, user.email),
                )
                conn.commit()
                user_id = cur.lastrowid
                cur = conn.execute(
                    "SELECT id, name, email, created_at FROM users WHERE id = ?",
                    (user_id,),
                )
                row = cur.fetchone()
            except sqlite3.IntegrityError:
                REQUEST_COUNT.labels(method="POST", endpoint="/users", status="409").inc()
                raise HTTPException(status_code=409, detail="Email already registered")
        if not row:
            REQUEST_COUNT.labels(method="POST", endpoint="/users", status="500").inc()
            raise HTTPException(status_code=500, detail="Insert failed")
        REQUEST_COUNT.labels(method="POST", endpoint="/users", status="201").inc()
        return UserResponse(
            id=row["id"],
            name=row["name"],
            email=row["email"],
            created_at=row["created_at"],
        )


@app.get("/users/{user_id}", response_model=UserResponse)
def get_user(user_id: int) -> UserResponse:
    with REQUEST_LATENCY.labels(method="GET", endpoint="/users/{id}").time():
        with get_connection() as conn:
            cur = conn.execute(
                "SELECT id, name, email, created_at FROM users WHERE id = ?",
                (user_id,),
            )
            row = cur.fetchone()
        if not row:
            REQUEST_COUNT.labels(method="GET", endpoint="/users/{id}", status="404").inc()
            raise HTTPException(status_code=404, detail="User not found")
        REQUEST_COUNT.labels(method="GET", endpoint="/users/{id}", status="200").inc()
        return UserResponse(
            id=row["id"],
            name=row["name"],
            email=row["email"],
            created_at=row["created_at"],
        )


@app.get("/metrics")
def metrics() -> Response:
    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST,
    )


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}
