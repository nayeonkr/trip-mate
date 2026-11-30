# placelist

경주 장소 목록 페이지. 시드된 638곳을 종류별로 거르고 제목으로 찾아 카드로 보여 준다.

범위 밖: 장소 상세 페이지, 지도, 즐겨찾기, 로그인.

## 공통 결정

- 페이지로 나눈다: `page`(1부터) · `size`
- 필터는 종류(`contenttypeid`) 하나, 검색은 제목(`q`) 부분 일치
- 정렬은 `title` 오름차순, 같으면 `contentid` 오름차순 (페이지를 넘겨도 순서가 흔들리지 않게)
- 컬럼 이름 · 값은 TourAPI 그대로 쓴다

## Backend

### 엔드포인트

`GET /api/places`

### 쿼리 파라미터

| 이름 | 타입 | 기본값 | 필수 | 규칙 |
|---|---|---|---|---|
| `page` | int | 1 | 아니오 | 1 이상 |
| `size` | int | 20 | 아니오 | 1 ~ 100 |
| `contenttypeid` | string | 없음(전체) | 아니오 | 12 · 14 · 15 · 25 · 28 · 32 · 38 · 39 중 하나 |
| `q` | string | 없음 | 아니오 | `title`에 포함된 글자 검색. 앞뒤 공백은 지우고, 비면 없는 것으로 본다 |

### 응답 `200`

```json
{
  "items": [
    {
      "contentid": "2744431",
      "contenttypeid": "28",
      "title": "오글오글오토캠핑장",
      "addr1": "경상북도 경주시 산내면 문복로 1637-32",
      "firstimage": "https://tong.visitkorea.or.kr/cms/resource/50/2744350_image2_1.jpg",
      "cpyrhtDivCd": "Type3"
    }
  ],
  "total": 638,
  "page": 1,
  "size": 20
}
```

- `items`의 항목은 위 6개 컬럼만 담는다. `overview` · `mapx` · `mapy` · `modifiedtime`은 목록에 싣지 않는다
- `total`은 필터 · 검색을 적용한 전체 개수다 (현재 페이지 개수가 아니다)
- 범위를 넘은 `page`는 오류가 아니다. `items`가 빈 배열이고 `total`은 그대로다
- 사진이 없는 곳은 `firstimage`와 `cpyrhtDivCd`가 `""` 그대로 내려간다 (값을 바꾸지 않는다)

### 에러

| 상황 | 상태 코드 | `detail` |
|---|---|---|
| `contenttypeid`가 허용 목록에 없음 | 400 | `올바르지 않은 장소 종류입니다.` |
| `page`가 1 미만이거나 정수가 아님 | 400 | `page는 1 이상의 정수여야 합니다.` |
| `size`가 1 ~ 100 밖이거나 정수가 아님 | 400 | `size는 1에서 100 사이의 정수여야 합니다.` |

### 파일

- `routers/places.py` — 라우터 (`prefix="/api/places"`)
- `schemas.py` — `PlaceItem` · `PlaceListOut` 응답 스키마
- `main.py` — 라우터 등록

### 테스트 `tests/test_places.py`

실제 DB(시드한 638곳)로 확인한다. 새로 만드는 데이터가 없으니 정리할 것은 없다.

1. 기본 호출: `total == 638`, `len(items) == 20`, `page == 1`, `size == 20`
2. `contenttypeid=39`: `total == 214`, 모든 항목의 `contenttypeid`가 `"39"`
3. `q`: 첫 페이지 항목의 `title` 일부로 검색하면 그 항목이 결과에 포함되고, 모든 결과의 `title`에 검색어가 들어 있다
4. 필터 + 검색을 함께 쓰면 두 조건을 모두 만족한다
5. 페이지 넘김: `page=1`과 `page=2`의 `contentid`가 겹치지 않는다
6. 마지막 페이지를 넘기면 `items == []`, `total == 638`
7. `items`의 키는 6개뿐이다 (`overview` 없음)
8. 잘못된 `contenttypeid=99` → 400 + 위 `detail`
9. `page=0` · `size=0` · `size=101` → 400 + 위 `detail`

## Frontend

### 라우트

- 경로 `/places` → `src/routes/PlaceList.jsx`
- `src/routes/App.jsx`에 `<Route path="/places" ...>` 추가

### 화면

위에서 아래로:

1. 제목 "경주 장소"
2. 필터 줄: 종류 선택(전체 · 관광지 · 문화시설 · 축제 · 여행코스 · 레포츠 · 숙박 · 쇼핑 · 음식점) + 제목 검색창 + 검색 버튼
3. 결과 개수 "총 N곳"
4. 카드 목록 (Bootstrap 그리드: 한 줄에 모바일 1 · 태블릿 2 · 데스크톱 4)
5. 페이지 이동 (이전 · 다음 · "현재/전체 페이지")

카드 한 장에 보일 것: 사진, 제목, 종류 이름(배지), 주소(`addr1`).

### 종류 이름

`12` 관광지 · `14` 문화시설 · `15` 축제 · `25` 여행코스 · `28` 레포츠 · `32` 숙박 · `38` 쇼핑 · `39` 음식점

### 사진

- `firstimage`가 있으면 사진을 보이고, 바로 아래에 "사진 출처: 한국관광공사"를 작은 글씨로 함께 보인다 (`cpyrhtDivCd`가 `Type1` · `Type3` 둘 다 출처 표시 대상이라 문구는 같다)
- `firstimage`가 `""`이면 회색 박스에 `bi-image` 아이콘과 "사진 없음"을 보이고, 출처 문구는 보이지 않는다
- 사진 비율이 들쭉날쭉하지 않게 카드 사진 영역의 높이를 고정하고 `object-fit: cover`를 쓴다

### 상태별 화면

| 상태 | 보이는 것 |
|---|---|
| 불러오는 중 | "불러오는 중..." (스피너) |
| 결과 없음 (`items`가 빔) | "조건에 맞는 장소가 없습니다." |
| 오류 | 서버가 준 `detail`을 경고 상자에 그대로 보인다 |

### API 호출

- `src/api.js`의 `api()`만 쓴다. 예: `api('/api/places?page=2&contenttypeid=39&q=불국')`
- 값이 없는 파라미터(전체 종류, 빈 검색어)는 쿼리스트링에서 뺀다
- 주소의 쿼리스트링이 상태의 원천이다: `/places?contenttypeid=39&q=불국&page=2` (react-router의 `useSearchParams`)
  - 종류를 바꾸거나 검색하면 `page`를 1로 돌린다
  - 새로고침해도 같은 화면이 나오고, 뒤로 가기가 이전 필터로 돌아간다
- 한 페이지 크기는 20으로 고정한다 (`size` 선택 UI는 없다)

### 브라우저 확인 체크리스트

`backend`: `uv run fastapi dev`, `frontend`: `npm run dev` 후 `http://localhost:5173/places`

- [ ] 처음 열면 카드 20장과 "총 638곳"이 보인다
- [ ] 사진 있는 카드에는 "사진 출처: 한국관광공사"가 있고, 사진 없는 카드는 "사진 없음" 박스만 있다
- [ ] 종류를 "음식점"으로 바꾸면 "총 214곳"이 되고 주소창에 `contenttypeid=39`가 붙는다
- [ ] "다음"을 누르면 다른 카드가 나오고 주소창에 `page=2`가 붙는다. 새로고침해도 2페이지다
- [ ] 첫 페이지에서 "이전"이 눌리지 않고, 마지막 페이지에서 "다음"이 눌리지 않는다
- [ ] 존재하지 않는 제목(예: "zzzz")으로 검색하면 "조건에 맞는 장소가 없습니다."가 보인다
- [ ] 주소창에 `?contenttypeid=99`를 직접 넣으면 "올바르지 않은 장소 종류입니다."가 보인다
- [ ] 브라우저 뒤로 가기가 이전 필터 상태로 돌아간다

## 완료 기준

- Backend: `cd backend && uv run pytest -q` 전부 통과
- Frontend: 위 체크리스트를 모두 통과, 확인한 서버는 끝내기 전에 끈다
