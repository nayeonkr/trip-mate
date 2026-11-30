from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from deps import get_db
from models import Place
from schemas import PlaceListOut

router = APIRouter(prefix="/api/places")

CONTENT_TYPE_IDS = {"12", "14", "15", "25", "28", "32", "38", "39"}


# 정수가 아니거나 범위 밖이면 FastAPI 기본(422) 대신 스펙대로 400 + 한국어 detail을 준다
def parse_int(value: str, low: int, high: int | None, detail: str) -> int:
    try:
        number = int(value)
    except ValueError:
        raise HTTPException(400, detail)
    if number < low or (high is not None and number > high):
        raise HTTPException(400, detail)
    return number


@router.get("", response_model=PlaceListOut)
def list_places(
    page: str = "1",
    size: str = "20",
    contenttypeid: str | None = None,
    q: str | None = None,
    db: Session = Depends(get_db),
):
    page_no = parse_int(page, 1, None, "page는 1 이상의 정수여야 합니다.")
    size_no = parse_int(size, 1, 100, "size는 1에서 100 사이의 정수여야 합니다.")
    if contenttypeid is not None and contenttypeid not in CONTENT_TYPE_IDS:
        raise HTTPException(400, "올바르지 않은 장소 종류입니다.")

    conditions = []
    if contenttypeid is not None:
        conditions.append(Place.contenttypeid == contenttypeid)
    if q is not None and q.strip():
        conditions.append(Place.title.contains(q.strip(), autoescape=True))

    total = db.scalar(select(func.count()).select_from(Place).where(*conditions))
    items = db.scalars(
        select(Place)
        .where(*conditions)
        .order_by(Place.title, Place.contentid)
        .offset((page_no - 1) * size_no)
        .limit(size_no)
    ).all()
    return {"items": items, "total": total, "page": page_no, "size": size_no}
