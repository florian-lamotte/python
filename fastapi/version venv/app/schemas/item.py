from pydantic import BaseModel, ConfigDict, Field

class ItemCreate(BaseModel):
    name: str | None = Field(
        default=None,
        validation_alias="item_name",
    )

class ItemUpdate(BaseModel):
    name: str | None = Field(
        default=None,
        validation_alias="item_name",
    )

class ItemResponse(BaseModel):
    #model_config = ConfigDict(extra="forbid")
    model_config = ConfigDict(
        from_attributes=True,
        populate_by_name=True,
    )

    item_id: int = Field(gt=0, validation_alias="id")
    item_name: str | None = Field(
        default=None,
        validation_alias="name",
    )