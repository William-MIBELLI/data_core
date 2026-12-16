from datetime import date, time
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from src.api.database import get_session
from src.api.main import app
from src.api.schemas.client import Client
from src.api.schemas.commande import Commande
from src.api.schemas.commande_client import CommandeClient
from src.api.schemas.entrepot import Entrepot
from src.api.schemas.expedition import Expedition
from src.api.schemas.historique_expedition import HistoriqueExpedition
from src.api.schemas.ligne_commande import LigneCommande
from src.api.schemas.livraison import Livraison
from src.api.schemas.produit import Produit
from src.api.schemas.statut import StatutEnum
from src.api.schemas.stock import Stock
from src.api.schemas.tournee import Tournee
from src.api.schemas.transporteur import Transporteur
from src.config import (
    API_PASSWORD_ADMIN,
    API_PASSWORD_ANALYSTE,
    API_PASSWORD_BI,
)


@pytest.fixture(name="session")
def session_fixture():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)
    with Session(engine) as session:
        entrepot = Entrepot(
            id=1, code="LYO", nom="Entrepot Lyon", ville="Lyon", capacite_palettes=500
        )
        client = Client(id=1, code="NORD", nom="NordDrive", secteur="Automobile")
        produit = Produit(
            id=1,
            sku="SKU-001",
            libelle="Filtre a huile",
            client_id=1,
            categorie="Auto",
            poids_kg=Decimal("1.50"),
            temperature_dirigee=False,
        )
        commande = Commande(
            id=1,
            client_id=1,
            entrepot_id=1,
            date_commande=date(2026, 1, 10),
            statut="Livree",
        )
        ligne = LigneCommande(id=1, commande_id=1, produit_id=1, quantite=5)
        transporteur = Transporteur(
            id=1, nom="FastTrans", contact_hash="a" * 64
        )
        tournee = Tournee(
            id=1,
            chauffeur_hash="b" * 64,
            date_tournee=date(2026, 1, 11),
            transporteur_id=1,
            vehicule_id="VEH-01",
        )
        livraison = Livraison(
            id=10,
            tracking_number="TRK-001",
            ville_livraison="Lyon",
            heure_estimee=time(10, 0),
            heure_reelle=time(10, 5),
            statut=StatutEnum.LIVREE,
            tournee_id=1,
            source="api",
        )
        expedition = Expedition(
            id=1,
            commande_id=1,
            tracking_number="TRK-001",
            transporteur="FastTrans",
            date_expedition=date(2026, 1, 11),
            statut="Livree",
        )
        stock = Stock(
            id=1,
            entrepot_id=1,
            produit_id=1,
            quantite=100,
            date_maj=date(2026, 1, 12),
        )
        historique = HistoriqueExpedition(
            id=1,
            categorie_produit="Auto",
            date_expedition=date(2025, 6, 15),
            poids_kg=12.5,
            delai_livraison_jour=2,
            cout_transport_eur=45.0,
            statut=StatutEnum.LIVREE,
            annee=2025,
            client_id=1,
            entrepot_id=1,
        )
        commande_client = CommandeClient(
            id=1,
            ref_commande="ND-001",
            date_commande=date(2026, 1, 12),
            produit_id=1,
            libelle="Filtre a huile",
            quantite=10,
            entrepot_id=1,
            client_id=1,
            poids_kg=15.0,
            chaine_froid_requise=False,
        )
        session.add_all(
            [
                entrepot,
                client,
                produit,
                commande,
                ligne,
                transporteur,
                tournee,
                livraison,
                expedition,
                stock,
                historique,
                commande_client,
            ]
        )
        session.commit()
        yield session


@pytest.fixture(name="client")
def client_fixture(session: Session):
    def get_session_override():
        yield session

    app.dependency_overrides[get_session] = get_session_override
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()


def _get_auth_headers(client: TestClient, username: str, password: str) -> dict[str, str]:
    resp = client.post(
        "/auth/token", data={"username": username, "password": password}
    )
    assert resp.status_code == 200
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def admin_headers(client: TestClient) -> dict[str, str]:
    return _get_auth_headers(client, "admin@omega.com", API_PASSWORD_ADMIN)


@pytest.fixture
def bi_headers(client: TestClient) -> dict[str, str]:
    return _get_auth_headers(client, "bi@omega.com", API_PASSWORD_BI)


@pytest.fixture
def analyste_headers(client: TestClient) -> dict[str, str]:
    return _get_auth_headers(client, "analyste@omega.com", API_PASSWORD_ANALYSTE)


# --- Health & Auth ---


def test_health_public(client: TestClient):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "OK"


def test_login_success_and_me(client: TestClient):
    resp = client.post(
        "/auth/token",
        data={"username": "admin@omega.com", "password": API_PASSWORD_ADMIN},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["token_type"] == "bearer"
    assert "access_token" in body

    me = client.get(
        "/auth/me", headers={"Authorization": f"Bearer {body['access_token']}"}
    )
    assert me.status_code == 200
    assert me.json() == {"username": "admin@omega.com", "role": "ADMIN"}


def test_login_invalid_credentials(client: TestClient):
    resp = client.post(
        "/auth/token",
        data={"username": "admin@omega.com", "password": "wrong_password"},
    )
    assert resp.status_code == 401


def test_invalid_token_returns_401(client: TestClient):
    resp = client.get(
        "/auth/me", headers={"Authorization": "Bearer not-a-valid-jwt"}
    )
    assert resp.status_code == 401


def test_protected_endpoint_without_token_returns_401(client: TestClient):
    resp = client.get("/clients/")
    assert resp.status_code == 401


# --- RBAC (Autorisations par rôle) ---


@pytest.mark.parametrize(
    "path",
    ["/livraisons/", "/tournees/", "/transporteurs/"],
)
def test_bi_forbidden_on_transport_routes(
    client: TestClient, bi_headers: dict[str, str], path: str
):
    resp = client.get(path, headers=bi_headers)
    assert resp.status_code == 403


@pytest.mark.parametrize(
    "path",
    ["/historique_expedition/", "/commandes_clients/"],
)
def test_analyste_forbidden_on_bi_routes(
    client: TestClient, analyste_headers: dict[str, str], path: str
):
    resp = client.get(path, headers=analyste_headers)
    assert resp.status_code == 403


@pytest.mark.parametrize(
    "path",
    [
        "/clients/",
        "/entrepots/",
        "/produits/",
        "/commandes/",
        "/ligne_commandes/",
        "/expeditions/",
        "/stocks/",
        "/historique_expedition/",
        "/commandes_clients/",
        "/livraisons/",
        "/tournees/",
        "/transporteurs/",
    ],
)
def test_admin_can_access_all_routes(
    client: TestClient, admin_headers: dict[str, str], path: str
):
    resp = client.get(path, headers=admin_headers)
    assert resp.status_code == 200
    assert len(resp.json()) == 1


# --- Endpoints métier, relations, filtres et erreurs ---


def test_client_with_relations(client: TestClient, bi_headers: dict[str, str]):
    resp = client.get(
        "/clients/1?with_produits=true&with_commandes_client=true",
        headers=bi_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["code"] == "NORD"
    assert len(data["produits"]) == 1
    assert data["produits"][0]["sku"] == "SKU-001"
    assert len(data["commandes_client"]) == 1
    assert data["commandes_client"][0]["ref_commande"] == "ND-001"


def test_commandes_clients_with_relations(
    client: TestClient, bi_headers: dict[str, str]
):
    resp = client.get(
        "/commandes_clients/1?with_client=true&with_produit=true&with_entrepot=true",
        headers=bi_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["ref_commande"] == "ND-001"
    assert data["client"]["nom"] == "NordDrive"
    assert data["produit"]["sku"] == "SKU-001"
    assert data["entrepot"]["code"] == "LYO"


def test_livraison_one_to_one_expedition_and_filters(
    client: TestClient, analyste_headers: dict[str, str]
):
    resp = client.get(
        "/livraisons/TRK-001?with_tournee=true&with_expedition=true",
        headers=analyste_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["tracking_number"] == "TRK-001"
    assert data["tournee"]["vehicule_id"] == "VEH-01"
    assert data["expedition"]["transporteur"] == "FastTrans"

    filtered = client.get(
        "/livraisons/?source=api&statut=livree", headers=analyste_headers
    )
    assert filtered.status_code == 200
    assert len(filtered.json()) == 1


def test_historique_with_relations(client: TestClient, bi_headers: dict[str, str]):
    resp = client.get(
        "/historique_expedition/1?with_client=true&with_entrepot=true",
        headers=bi_headers,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["annee"] == 2025
    assert data["client"]["code"] == "NORD"
    assert data["entrepot"]["code"] == "LYO"


@pytest.mark.parametrize(
    "path",
    ["/clients/999", "/produits/999", "/historique_expedition/999", "/commandes_clients/999"],
)
def test_not_found_returns_404(
    client: TestClient, admin_headers: dict[str, str], path: str
):
    resp = client.get(path, headers=admin_headers)
    assert resp.status_code == 404


def test_unknown_query_param_rejected(
    client: TestClient, admin_headers: dict[str, str]
):
    resp = client.get("/clients/?param_inexistant=1", headers=admin_headers)
    assert resp.status_code == 422
