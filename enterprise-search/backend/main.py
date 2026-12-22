from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.upload import router as upload_router
from api.users import router as users_router
from api.search import router as search_router
from api.summarize import router as summarize_router

app = FastAPI(
    title="Enterprise Search API",
    servers=[{"url": "http://localhost:8000"}]
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
    expose_headers=["*"],
)

app.include_router(users_router, prefix="/auth", tags=["Auth"])
app.include_router(upload_router, prefix="/admin", tags=["Admin"])
app.include_router(search_router, prefix="/api", tags=["Search"])
app.include_router(summarize_router, prefix="/api", tags=["Summarize"])

@app.get("/health")
def health():
    return {"status": "ok"}
