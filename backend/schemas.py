from pydantic import BaseModel, ConfigDict


class PlaceItem(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    contentid: str
    contenttypeid: str
    title: str
    addr1: str
    firstimage: str
    cpyrhtDivCd: str


class PlaceListOut(BaseModel):
    items: list[PlaceItem]
    total: int
    page: int
    size: int
