from typing import Annotated

from fastapi import Depends
from sqlalchemy.orm import Session

from app.core.database.database import get_db
from app.repositories.item_repository import ItemRepository
from app.services.item_service import ItemService

def get_item_repository(db: Session = Depends(get_db),) -> ItemRepository:
    return ItemRepository(db)

def get_item_service(
    repository: Annotated[
        ItemRepository,
        Depends(get_item_repository),
    ],
) -> ItemService:
    return ItemService(repository)