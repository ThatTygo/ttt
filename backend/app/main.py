from fastapi import FastAPI
from .routers import auth, columns, counter, honorary, members, pimpy, profiles, reactions, roster, tickets, users

app = FastAPI(title="Trauma Tram Tellers", docs_url=None, redoc_url=None, openapi_url=None)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(profiles.router)
app.include_router(honorary.router)
app.include_router(members.router)
app.include_router(roster.router)
app.include_router(columns.router)
app.include_router(reactions.router)
app.include_router(counter.router)
app.include_router(pimpy.router)
app.include_router(tickets.router)


@app.get("/api/health")
def health():
    return {"ok": True}
