from fastapi import FastAPI

from src.api.routers import (
    auth,
    clients,
    commande_client,
    commandes,
    entrepots,
    expeditions,
    historique_expeditions,
    ligne_commandes,
    livraisons,
    produits,
    stocks,
    tournees,
    transporteurs,
)

app = FastAPI(
    title="Omega Data API", description="API GET sur la db staging", version="1.0"
)
app.include_router(auth.router)
app.include_router(livraisons.router)
app.include_router(produits.router)
app.include_router(clients.router)
app.include_router(commandes.router)
app.include_router(commande_client.router)
app.include_router(entrepots.router)
app.include_router(expeditions.router)
app.include_router(historique_expeditions.router)
app.include_router(ligne_commandes.router)
app.include_router(stocks.router)
app.include_router(tournees.router)
app.include_router(transporteurs.router)


@app.get("/health")
async def index():
    return {"status": "OK", "service": "Omega Data API"}
