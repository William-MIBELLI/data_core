from .client import ClientDetails, ClientParams, ClientPublic
from .commande import CommandeDetails, CommandeParams, CommandePublic
from .commande_client import (
    CommandeClientDetails,
    CommandeClientParams,
    CommandeClientPublic,
)
from .entrepot import EntrepotDetails, EntrepotParams, EntrepotPublic
from .expedition import ExpeditionDetails, ExpeditionParams, ExpeditionPublic
from .historique_expedition import (
    HistoriqueExpeditionDetails,
    HistoriqueExpeditionParams,
    HistoriqueExpeditionPublic,
)
from .ligne_commande import (
    LigneCommandeDetails,
    LigneCommandeParams,
    LigneCommandePublic,
)
from .livraison import LivraisonDetails, LivraisonParams, LivraisonPublic
from .produit import ProduitDetails, ProduitParams, ProduitPublic
from .stock import StockDetails, StockParams, StockPublic
from .tournee import TourneeDetails, TourneeParams, TourneePublic
from .transporteur import TransporteurDetails, TransporteurParams, TransporteurPublic

_ns = {
    "ClientPublic": ClientPublic,
    "CommandePublic": CommandePublic,
    "CommandeClientPublic": CommandeClientPublic,
    "EntrepotPublic": EntrepotPublic,
    "ExpeditionPublic": ExpeditionPublic,
    "HistoriqueExpeditionPublic": HistoriqueExpeditionPublic,
    "LigneCommandePublic": LigneCommandePublic,
    "LivraisonPublic": LivraisonPublic,
    "ProduitPublic": ProduitPublic,
    "StockPublic": StockPublic,
    "TourneePublic": TourneePublic,
    "TransporteurPublic": TransporteurPublic,
}

for _model in (
    ProduitDetails,
    ClientDetails,
    CommandeDetails,
    CommandeClientDetails,
    EntrepotDetails,
    ExpeditionDetails,
    HistoriqueExpeditionDetails,
    LigneCommandeDetails,
    LivraisonDetails,
    StockDetails,
    TourneeDetails,
    TransporteurDetails,
):
    _model.model_rebuild(_types_namespace=_ns)

__all__ = [
    "ClientDetails",
    "ClientParams",
    "ClientPublic",
    "CommandeClientDetails",
    "CommandeClientParams",
    "CommandeClientPublic",
    "CommandeDetails",
    "CommandeParams",
    "CommandePublic",
    "EntrepotDetails",
    "EntrepotParams",
    "EntrepotPublic",
    "ExpeditionDetails",
    "ExpeditionParams",
    "ExpeditionPublic",
    "HistoriqueExpeditionDetails",
    "HistoriqueExpeditionParams",
    "HistoriqueExpeditionPublic",
    "LigneCommandeDetails",
    "LigneCommandeParams",
    "LigneCommandePublic",
    "LivraisonDetails",
    "LivraisonParams",
    "LivraisonPublic",
    "ProduitDetails",
    "ProduitParams",
    "ProduitPublic",
    "StockDetails",
    "StockParams",
    "StockPublic",
    "TourneeDetails",
    "TourneeParams",
    "TourneePublic",
    "TransporteurDetails",
    "TransporteurParams",
    "TransporteurPublic"
]