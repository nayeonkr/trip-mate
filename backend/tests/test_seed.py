from database import SessionLocal
from models import Place


def test_seed_has_638_places():
    with SessionLocal() as db:
        assert db.query(Place).count() == 638
