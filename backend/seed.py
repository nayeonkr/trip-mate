import json
from pathlib import Path

from database import SessionLocal
from models import Place

PLACES_JSON = Path(__file__).parent.parent / "data" / "places.json"


def seed():
    places = json.loads(PLACES_JSON.read_text(encoding="utf-8"))
    with SessionLocal() as db:
        for item in places:
            # contentid가 같으면 덮어써서 여러 번 돌려도 638곳이 유지된다
            db.merge(Place(**{c: item.get(c, "") for c in Place.__table__.columns.keys()}))
        db.commit()
    print(f"{len(places)}곳을 저장했습니다.")


if __name__ == "__main__":
    seed()
