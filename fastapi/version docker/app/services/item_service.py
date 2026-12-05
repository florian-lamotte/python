from sqlalchemy.exc import SQLAlchemyError

from app.repositories.item_repository import ItemRepository
from app.schemas.item import ItemResponse, ItemCreate, ItemUpdate
from app.core.exceptions import (
    NotFoundException,
    InternalServerException,
)
from app.core.logging_config import get_logger

logger = get_logger(__name__)

class ItemService:
    def __init__(self, repository: ItemRepository):
        self.repository = repository
    
    def read_item(
        self,
        item_id: int, 
        item_name: str | None = None,
    ) -> ItemResponse:
        return ItemResponse(
            item_id=item_id, 
            item_name=item_name
        )
    
    def get_item(self, item_id: int) -> ItemResponse:
        item = self.repository.get_by_id(item_id)

        if not item:
            raise NotFoundException("Item introuvable")

        return item
    
    def get_items(
        self,
        offset: int = 0,
        limit: int = 100,
    ) -> list[ItemResponse]:
        return self.repository.get_all(offset, limit)
    
    def create_item(self, data: ItemCreate) -> ItemResponse:
        try:
            item = self.repository.create(data.name)
            self.repository.db.commit()

            return item
        except SQLAlchemyError:
            self.repository.db.rollback()
            
            logger.exception("Database error while creating item")
            
            raise InternalServerException("Erreur lors de la création de l'item")
    
    def update_item(
        self,
        item_id: int,
        data: ItemUpdate,
    ) -> ItemResponse:
        item = self.repository.get_by_id(item_id)

        if not item:
            raise NotFoundException("Item introuvable")

        try:
            update_data = data.model_dump(exclude_unset=True)

            self.repository.update(item, update_data)
            self.repository.db.commit()

            return item
        except SQLAlchemyError:
            self.repository.db.rollback()
            
            logger.exception("Database error while updating item")
            
            raise InternalServerException("Erreur lors de la modification de l'item")
    
    def delete_item(self, item_id: int) -> None:
        item = self.repository.get_by_id(item_id)

        if not item:
            raise NotFoundException("Item introuvable")

        try:
            self.repository.delete(item)
            self.repository.db.commit()
        except SQLAlchemyError:
            self.repository.db.rollback()
            
            logger.exception("Database error while deleting item")
            
            raise InternalServerException("Erreur lors de la suppression de l'item")