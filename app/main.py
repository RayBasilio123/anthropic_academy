from fastapi import FastAPI

from app.routers import items, openrouter

app = FastAPI(title="Claude Vertex API")

app.include_router(items.router)
app.include_router(openrouter.router)


@app.get("/health")
def health():
    return {"status": "ok"}
