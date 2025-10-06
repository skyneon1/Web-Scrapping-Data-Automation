import os
from typing import Optional, List, Dict
from fastapi import FastAPI, Depends, Query
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import SQLModel, Session, create_engine, select
from datetime import datetime
from pydantic import BaseModel, AnyHttpUrl
import requests
from bs4 import BeautifulSoup

from scrapers import scrape_techcrunch_articles, scrape_remoteok_jobs
from .models import Item


DATA_DIR = os.path.join("data")
DB_PATH = os.path.join(DATA_DIR, "app.db")
DATABASE_URL = f"sqlite:///{DB_PATH}"

os.makedirs(DATA_DIR, exist_ok=True)
engine = create_engine(DATABASE_URL, echo=False)


def get_session():
    with Session(engine) as session:
        yield session


app = FastAPI(title="Web Scraping & Data Automation API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def on_startup() -> None:
    SQLModel.metadata.create_all(engine)
    # mount static once DB ready
    app.mount("/static", StaticFiles(directory=os.path.join(os.path.dirname(__file__), "static")), name="static")


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok", "time": datetime.utcnow().isoformat()}


@app.post("/scrape/techcrunch")
def scrape_tc(pages: int = 2, session: Session = Depends(get_session)) -> Dict[str, int]:
    df = scrape_techcrunch_articles(pages=pages)
    inserted = 0
    for row in df.to_dict(orient="records"):
        item = Item(
            source=row.get("source"),
            title=row.get("title"),
            link=row.get("link"),
            company=row.get("company"),
        )
        # Deduplicate by link
        exists = session.exec(select(Item).where(Item.link == item.link)).first()
        if exists is None:
            session.add(item)
            inserted += 1
    session.commit()
    return {"inserted": inserted, "fetched": len(df)}


@app.post("/scrape/remoteok")
def scrape_remoteok(session: Session = Depends(get_session)) -> Dict[str, int]:
    df = scrape_remoteok_jobs()
    inserted = 0
    for row in df.to_dict(orient="records"):
        item = Item(
            source=row.get("source"),
            title=row.get("title"),
            link=row.get("link"),
            company=row.get("company"),
        )
        exists = session.exec(select(Item).where(Item.link == item.link)).first()
        if exists is None:
            session.add(item)
            inserted += 1
    session.commit()
    return {"inserted": inserted, "fetched": len(df)}


@app.get("/items", response_model=List[Item])
def list_items(
    session: Session = Depends(get_session),
    source: Optional[str] = Query(None),
    q: Optional[str] = Query(None, description="Search in title"),
    limit: int = Query(100, ge=1, le=1000),
    offset: int = Query(0, ge=0),
):
    stmt = select(Item)
    if source:
        stmt = stmt.where(Item.source == source)
    if q:
        # Simple LIKE search
        stmt = stmt.where(Item.title.ilike(f"%{q}%"))
    stmt = stmt.order_by(Item.created_at.desc()).offset(offset).limit(limit)
    items = session.exec(stmt).all()
    return items


@app.get("/stats/sources")
def stats_sources(session: Session = Depends(get_session)) -> Dict[str, int]:
    rows = session.exec(select(Item.source)).all()
    counts: Dict[str, int] = {}
    for src in rows:
        counts[src] = counts.get(src, 0) + 1
    return counts


class GenericScrapeRequest(BaseModel):
    url: AnyHttpUrl
    selector: Optional[str] = None
    source: Optional[str] = None


@app.post("/scrape/url")
def scrape_generic(req: GenericScrapeRequest, session: Session = Depends(get_session)) -> Dict[str, int]:
    headers = {"User-Agent": "Mozilla/5.0"}
    resp = requests.get(str(req.url), headers=headers, timeout=20)
    resp.raise_for_status()
    soup = BeautifulSoup(resp.text, "html.parser")

    elements = soup.select(req.selector) if req.selector else soup.select("a[href]")
    items = []
    for el in elements:
        href = el.get("href")
        text = el.get_text(strip=True) or href
        if not href:
            continue
        link = requests.compat.urljoin(str(req.url), href)
        items.append({
            "source": req.source or "Generic",
            "title": text,
            "link": link,
            "company": None,
        })

    inserted = 0
    for row in items:
        item = Item(
            source=row.get("source"),
            title=row.get("title"),
            link=row.get("link"),
            company=row.get("company"),
        )
        exists = session.exec(select(Item).where(Item.link == item.link)).first()
        if exists is None:
            session.add(item)
            inserted += 1
    session.commit()
    return {"inserted": inserted, "fetched": len(items)}

