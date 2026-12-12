from typing import Annotated

from fastapi import APIRouter, status, Query, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.schemas.item import ItemCreate, ItemUpdate, ItemResponse
from app.types.item import ItemId, ItemServiceDep

from app.core.database.database import get_db
from app.core.logging_config import get_logger

logger = get_logger(__name__)

router = APIRouter(
    prefix="/items", 
    tags=["Items"]
)

@router.get(
    "/read-item/{item_id}", 
    response_model=ItemResponse,
    summary="Retourne un item",
    description="Retourne un item à partir de son identifiant.",
)
def read_item(
    item_id: ItemId,
    item_service: ItemServiceDep,
    item_name: Annotated[
        str | None,
        Query(
            max_length=100, 
            description="Paramètre optionnel",
        ),
    ] = None,
) -> ItemResponse:
    return item_service.read_item(item_id, item_name)

@router.get(
    "/test-db",
    summary="Test de connexion",
    description="Vérifie la connexion à la base de données.",
)
def test_db(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    
    return {"message": "Connexion à PostgreSQL configurée"}

@router.get(
    "/get_item/{item_id}", 
    response_model=ItemResponse,
    summary="Retourne un item",
    description="Retourne un item de la base de données.",
)
def get_item(
    item_id: ItemId, 
    item_service: ItemServiceDep,
) -> ItemResponse:
    return item_service.get_item(item_id)

@router.get(
    "/get_items", 
    response_model=list[ItemResponse],
    summary="Retourne des items",
    description="Retourne tous les items de la base de données.",
)
def get_items(
    item_service: ItemServiceDep,
    offset: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 100,
) -> list[ItemResponse]:
    return item_service.get_items(offset, limit)

@router.post(
    "/create_item", 
    response_model=ItemResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Créé un item",
    description="Insère un item dans la base de données.",
)
def create_item(
    item: ItemCreate, 
    item_service: ItemServiceDep,
) -> ItemCreate:
    return item_service.create_item(item)

@router.patch(
    "/update_item/{item_id}", 
    response_model=ItemResponse,
    summary="Modifie un item",
    description="Modifie un item de la base de données.",
)
def update_item(
    item_id: ItemId,
    item: ItemUpdate,
    item_service: ItemServiceDep,
) -> ItemUpdate:
    return item_service.update_item(item_id, item)

@router.delete(
    "/delete_item/{item_id}",
    summary="Supprime un item",
    description="Supprime un item de la base de données.",
)
def delete_item(
    item_id: ItemId,
    item_service: ItemServiceDep,
):
    item_service.delete_item(item_id)

    return {
        "message": "Item supprimé avec succès",
        "item_id": item_id,
    }