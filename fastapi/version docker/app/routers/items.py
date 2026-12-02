from typing import Annotated

from fastapi import APIRouter, Query, Depends
from sqlalchemy import text
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.schemas.item import ItemCreate, ItemUpdate, ItemResponse
from app.types.item import ItemId, ItemServiceDep
from app.models.item import Item

from app.core.database.database import get_db
from app.core.logging_config import get_logger
from app.core.exceptions import (
    NotFoundException,
    InternalServerException,
)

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
    return item_service.get_item(item_id, item_name)

@router.get(
    "/test-db",
    summary="Test de connexion",
    description="Vérifie la connexion à la base de données.",
)
def test_db(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    
    return {"message": "Connexion à PostgreSQL configurée"}

@router.post(
    "/create_item", 
    response_model=ItemResponse,
    summary="Créé un item",
    description="Insère un item dans la base de données.",
)
def create_item(item: ItemCreate, db: Session = Depends(get_db)) -> ItemResponse:
    try:
        new_item = Item(name=item.name)

        db.add(new_item)
        db.commit()
        db.refresh(new_item)

        return new_item
    except SQLAlchemyError:
        db.rollback()
        
        logger.exception("Database error while creating item")

        raise InternalServerException("Erreur lors de la création de l'item")

@router.get(
    "/get_item/{item_id}", 
    response_model=ItemResponse,
    summary="Retourne un item",
    description="Retourne un item de la base de données.",
)
def get_item(item_id: ItemId, db: Session = Depends(get_db)) -> ItemResponse:
    item = db.query(Item).filter(Item.id == item_id).first()

    if not item:
        raise NotFoundException("Item introuvable")

    return item

@router.get(
    "/get_items", 
    response_model=list[ItemResponse],
    summary="Retourne des items",
    description="Retourne tous les items de la base de données.",
)
def get_items(db: Session = Depends(get_db)) -> list[ItemResponse]:
    items = db.query(Item).all()

    return items

@router.patch(
    "/update_item/{item_id}", 
    response_model=ItemResponse,
    summary="Modifie un item",
    description="Modifie un item de la base de données.",
)
def update_item(
    item_id: ItemId,
    item: ItemUpdate,
    db: Session = Depends(get_db),
) -> ItemResponse:
    try:
        existing_item = db.query(Item).filter(Item.id == item_id).first()

        if not existing_item:
            raise NotFoundException("Item introuvable")

        update_data = item.model_dump(exclude_unset=True)
        
        for key, value in update_data.items():
            setattr(existing_item, key, value)

        db.commit()
        db.refresh(existing_item)

        return existing_item
    except SQLAlchemyError:
        db.rollback()

        logger.exception("Database error while updating item")

        raise InternalServerException("Erreur lors de la modification de l'item")

@router.delete(
    "/delete_item/{item_id}",
    summary="Supprime un item",
    description="Supprime un item de la base de données.",
)
def delete_item(
    item_id: ItemId,
    db: Session = Depends(get_db),
):
    try:
        existing_item = db.query(Item).filter(Item.id == item_id).first()

        if not existing_item:
            raise NotFoundException("Item introuvable")

        db.delete(existing_item)
        db.commit()

        return {
            "message": "Item supprimé avec succès",
            "item_id": item_id,
        }
    except SQLAlchemyError:
        db.rollback()

        logger.exception("Database error while deleting item")

        raise InternalServerException("Erreur lors de la suppression de l'item")