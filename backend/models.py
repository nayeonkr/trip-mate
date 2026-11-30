from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column

from database import Base


# 컬럼 이름 · 값은 TourAPI가 준 그대로 둔다 (mapx · mapy · modifiedtime도 문자열)
class Place(Base):
    __tablename__ = "places"

    contentid: Mapped[str] = mapped_column(String, primary_key=True)
    contenttypeid: Mapped[str] = mapped_column(String, index=True)
    title: Mapped[str] = mapped_column(String)
    addr1: Mapped[str] = mapped_column(String)
    firstimage: Mapped[str] = mapped_column(String)  # 빈 문자열일 수 있다
    cpyrhtDivCd: Mapped[str] = mapped_column(String)
    mapx: Mapped[str] = mapped_column(String)
    mapy: Mapped[str] = mapped_column(String)
    modifiedtime: Mapped[str] = mapped_column(String)
    overview: Mapped[str] = mapped_column(Text)
