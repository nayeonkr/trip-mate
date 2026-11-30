# placelist 계약 테스트 — spec/placelist.md의 Backend 절

import pytest
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)

ITEM_KEYS = {'contentid', 'contenttypeid', 'title', 'addr1', 'firstimage', 'cpyrhtDivCd'}


# 1. 기본 호출
def test_기본_호출은_첫_페이지_20곳():
    res = client.get('/api/places')
    assert res.status_code == 200
    body = res.json()
    assert body['total'] == 638
    assert len(body['items']) == 20
    assert body['page'] == 1
    assert body['size'] == 20


# 2. 종류 필터
def test_종류로_거른다():
    res = client.get('/api/places', params={'contenttypeid': '39'})
    assert res.status_code == 200
    body = res.json()
    assert body['total'] == 214
    assert all(item['contenttypeid'] == '39' for item in body['items'])


# 3. 제목 검색
def test_제목으로_검색한다():
    first = client.get('/api/places').json()['items'][0]
    q = first['title'][:2]
    res = client.get('/api/places', params={'q': q, 'size': 100})
    assert res.status_code == 200
    items = res.json()['items']
    assert first['contentid'] in [item['contentid'] for item in items]
    assert all(q in item['title'] for item in items)


# 4. 필터 + 검색
def test_종류와_검색을_함께_쓴다():
    first = client.get('/api/places', params={'contenttypeid': '39'}).json()['items'][0]
    q = first['title'][:2]
    res = client.get('/api/places', params={'contenttypeid': '39', 'q': q, 'size': 100})
    assert res.status_code == 200
    items = res.json()['items']
    assert first['contentid'] in [item['contentid'] for item in items]
    assert all(item['contenttypeid'] == '39' and q in item['title'] for item in items)


# 5. 페이지를 넘겨도 겹치지 않는다
def test_페이지끼리_겹치지_않는다():
    page1 = client.get('/api/places', params={'page': 1, 'size': 20}).json()['items']
    page2 = client.get('/api/places', params={'page': 2, 'size': 20}).json()['items']
    assert len(page2) == 20
    ids1 = {item['contentid'] for item in page1}
    ids2 = {item['contentid'] for item in page2}
    assert ids1.isdisjoint(ids2)


# 6. 범위를 넘은 page는 오류가 아니다
def test_범위를_넘은_page는_빈_목록():
    res = client.get('/api/places', params={'page': 1000})
    assert res.status_code == 200
    body = res.json()
    assert body['items'] == []
    assert body['total'] == 638


# 7. 목록에는 정해진 6개 컬럼만
def test_목록_항목은_6개_컬럼만():
    items = client.get('/api/places').json()['items']
    assert items
    assert all(set(item) == ITEM_KEYS for item in items)


# 8. 잘못된 종류
def test_잘못된_종류는_400():
    res = client.get('/api/places', params={'contenttypeid': '99'})
    assert res.status_code == 400
    assert res.json()['detail'] == '올바르지 않은 장소 종류입니다.'


# 9. 잘못된 page · size
@pytest.mark.parametrize('page', ['0', '-1', 'abc'])
def test_잘못된_page는_400(page):
    res = client.get('/api/places', params={'page': page})
    assert res.status_code == 400
    assert res.json()['detail'] == 'page는 1 이상의 정수여야 합니다.'


@pytest.mark.parametrize('size', ['0', '101', 'abc'])
def test_잘못된_size는_400(size):
    res = client.get('/api/places', params={'size': size})
    assert res.status_code == 400
    assert res.json()['detail'] == 'size는 1에서 100 사이의 정수여야 합니다.'
