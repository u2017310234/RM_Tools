from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from ontology.connector import get_neo4j_connector

from .routes import review, analytics, actions

app = FastAPI(title="Dynamic Risk Ontology API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注：路由文件由 packages 下的子模組提供
app.include_router(review.router, prefix="/review", tags=["review"])
app.include_router(analytics.router, prefix="/analytics", tags=["analytics"])
app.include_router(actions.router, prefix="/actions", tags=["actions"])


@app.on_event("startup")
def startup_event():
    # 初始化 Neo4j 连接
    get_neo4j_connector()


@app.get("/healthz")
def healthz():
    return {"status": "ok"}
