"""FastAPI application entrypoint."""

try:
    from fastapi import FastAPI
except ModuleNotFoundError:  # pragma: no cover - fallback for environments without deps
    class FastAPI:  # type: ignore[override]
        def get(self, _path: str):
            def decorator(func):
                return func

            return decorator


app = FastAPI()


def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/health")
def read_health() -> dict[str, str]:
    return health()
