import { useEffect, useState } from 'react'
import { useSearchParams } from 'react-router'
import { api } from '../api.js'

const SIZE = 20

const TYPES = {
  12: '관광지',
  14: '문화시설',
  15: '축제',
  25: '여행코스',
  28: '레포츠',
  32: '숙박',
  38: '쇼핑',
  39: '음식점',
}

export default function PlaceList() {
  const [params, setParams] = useSearchParams()
  const contenttypeid = params.get('contenttypeid') ?? ''
  const q = params.get('q') ?? ''
  const page = params.get('page') ?? '1'

  const [keyword, setKeyword] = useState(q)
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  // 뒤로 가기 등으로 주소의 q가 바뀌면 검색창도 맞춘다
  useEffect(() => {
    setKeyword(q)
  }, [q])

  useEffect(() => {
    let ignore = false
    const query = new URLSearchParams({ page, size: SIZE })
    if (contenttypeid) query.set('contenttypeid', contenttypeid)
    if (q) query.set('q', q)

    setLoading(true)
    setError('')
    api(`/api/places?${query}`)
      .then((body) => {
        if (!ignore) setData(body)
      })
      .catch((e) => {
        if (!ignore) {
          setData(null)
          setError(e.message)
        }
      })
      .finally(() => {
        if (!ignore) setLoading(false)
      })
    return () => {
      ignore = true
    }
  }, [contenttypeid, q, page])

  // 값이 없는 항목은 주소에서 뺀다
  function update(next) {
    const merged = { contenttypeid, q, page, ...next }
    const clean = Object.fromEntries(
      Object.entries(merged).filter(([k, v]) => v && !(k === 'page' && v === '1')),
    )
    setParams(clean)
  }

  function search(e) {
    e.preventDefault()
    update({ q: keyword.trim(), page: '1' })
  }

  const totalPages = data ? Math.max(1, Math.ceil(data.total / SIZE)) : 1
  const current = Number(page) || 1

  return (
    <div className="container py-4">
      <h1 className="h3 mb-3">경주 장소</h1>

      <form className="row g-2 mb-3" onSubmit={search}>
        <div className="col-12 col-md-3">
          <select
            className="form-select"
            value={contenttypeid}
            onChange={(e) => update({ contenttypeid: e.target.value, page: '1' })}
          >
            <option value="">전체 종류</option>
            {Object.entries(TYPES).map(([id, name]) => (
              <option key={id} value={id}>
                {name}
              </option>
            ))}
          </select>
        </div>
        <div className="col">
          <input
            className="form-control"
            placeholder="제목으로 검색"
            value={keyword}
            onChange={(e) => setKeyword(e.target.value)}
          />
        </div>
        <div className="col-auto">
          <button className="btn btn-primary" type="submit">
            <i className="bi bi-search me-1" />
            검색
          </button>
        </div>
      </form>

      {loading && (
        <div className="text-center py-5">
          <div className="spinner-border spinner-border-sm me-2" />
          불러오는 중...
        </div>
      )}

      {!loading && error && <div className="alert alert-danger">{error}</div>}

      {!loading && data && (
        <>
          <p className="text-muted">총 {data.total}곳</p>

          {data.items.length === 0 ? (
            <p className="text-center text-muted py-5">조건에 맞는 장소가 없습니다.</p>
          ) : (
            <div className="row row-cols-1 row-cols-md-2 row-cols-lg-4 g-3">
              {data.items.map((place) => (
                <div className="col" key={place.contentid}>
                  <PlaceCard place={place} />
                </div>
              ))}
            </div>
          )}

          <div className="d-flex justify-content-center align-items-center gap-3 mt-4">
            <button
              className="btn btn-outline-secondary"
              disabled={current <= 1}
              onClick={() => update({ page: String(current - 1) })}
            >
              이전
            </button>
            <span>
              {current} / {totalPages}
            </span>
            <button
              className="btn btn-outline-secondary"
              disabled={current >= totalPages}
              onClick={() => update({ page: String(current + 1) })}
            >
              다음
            </button>
          </div>
        </>
      )}
    </div>
  )
}

function PlaceCard({ place }) {
  return (
    <div className="card h-100">
      {place.firstimage ? (
        <>
          <img
            src={place.firstimage}
            alt={place.title}
            className="card-img-top"
            style={{ height: 160, objectFit: 'cover' }}
          />
          <div className="px-3 pt-1 text-muted small">사진 출처: 한국관광공사</div>
        </>
      ) : (
        <div
          className="bg-light text-muted d-flex flex-column align-items-center justify-content-center"
          style={{ height: 160 }}
        >
          <i className="bi bi-image fs-3" />
          <span className="small">사진 없음</span>
        </div>
      )}
      <div className="card-body">
        <span className="badge text-bg-secondary mb-2">
          {TYPES[place.contenttypeid] ?? place.contenttypeid}
        </span>
        <h2 className="h6 card-title">{place.title}</h2>
        <p className="card-text small text-muted mb-0">{place.addr1}</p>
      </div>
    </div>
  )
}
