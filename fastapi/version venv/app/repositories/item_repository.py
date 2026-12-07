from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.item import Item

class ItemRepository:
    def __init__(self, db: Session):
        self.db = db
    
    def get_by_id(self, item_id: int) -> Item | None:
        statement = select(Item).where(Item.id == item_id)

        return self.db.scalars(statement).one_or_none()

    def get_all(
        self,
        offset: int = 0,
        limit: int = 100,
    ) -> list[Item]:
        statement = (
            select(Item)
            .offset(offset)
            .limit(limit)
        )

        return list(self.db.scalars(statement).all())

    def create(self, name: str) -> Item:
        item = Item(name=name)

        self.db.add(item)
        self.db.flush()

        return item

    def update(self, item: Item, data: dict) -> Item:
        for key, value in data.items():
            setattr(item, key, value)

        self.db.flush()

        return item

    def delete(self, item: Item) -> None:
        self.db.delete(item)
        self.db.flush()