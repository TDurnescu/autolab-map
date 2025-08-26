from slugify import slugify
from sqlalchemy import select
from .config import settings
from .db import SessionLocal, engine            # ✅ engine comes from db.py
from .models import Base, Entity, Source        # ✅ models only defines ORM models
from .discovery.search import seed_candidates
from .crawl.fetch import fetch_clean
from .extract.extractor import extract_simple
from .enrich.openalex import org_by_domain, works_by_institution
from urllib.parse import urlsplitfrom slugify import slugify
from sqlalchemy import select
from .config import settings
from .db import SessionLocal
from .models import Base, engine, Entity, Source
from .discovery.search import seed_candidates
from .crawl.fetch import fetch_clean
from .extract.extractor import extract_simple
from .enrich.openalex import org_by_domain, works_by_institution
from urllib.parse import urlsplit

def upsert_entity(sess, name: str, website: str, etype="Academic"):
    slug = slugify(name)
    ent = sess.scalar(select(Entity).where(Entity.slug==slug))
    if not ent:
        ent = Entity(slug=slug, name=name, website=website, type=etype,
                     domains=[], capabilities=[], compounds=[], meta={})
        sess.add(ent); sess.commit(); sess.refresh(ent)
    return ent

def seed_and_run():
    Base.metadata.create_all(engine)
    urls = seed_candidates(settings.bing_api_key)
    print(f"Seeded {len(urls)} candidate URLs")

    with SessionLocal() as s:
        for u in urls[:15]:  # small batch to test
            try:
                page = fetch_clean(u, settings.user_agent)
                host = urlsplit(page["final_url"]).hostname or "unknown"
                name_guess = host.replace("www.","")
                ent = upsert_entity(s, name_guess, page["final_url"])
                extr = extract_simple(page["text"], page["final_url"])

                # persist fields conservatively (only add, don't overwrite yet)
                ent.capabilities = sorted(set((ent.capabilities or []) + extr.capabilities))
                if extr.stated_goals and not ent.stated_goals:
                    ent.stated_goals = extr.stated_goals
                if extr.earliest_evidence_year and (ent.earliest_year is None or extr.earliest_evidence_year < ent.earliest_year):
                    ent.earliest_year = extr.earliest_evidence_year
                s.add(ent); s.commit()

                for sn in extr.snippets:
                    s.add(Source(entity_id=ent.id, url=sn["url"], field=sn["field"], quote=sn["quote"], confidence=sn["confidence"]))
                s.commit()

                # try OpenAlex by domain
                inst = org_by_domain(host) if host and "." in host else None
                if inst:
                    meta = ent.meta or {}
                    meta["openalex_institution"] = inst.get("id")
                    meta["openalex_display_name"] = inst.get("display_name")
                    # fetch a few works (IDs + titles)
                    works = works_by_institution(inst["id"])
                    meta["openalex_sample_works"] = [{"id": w["id"], "title": w.get("title")} for w in works[:10]]
                    ent.meta = meta
                    s.add(ent); s.commit()

                print(f"OK: {ent.name} ({ent.website})")

            except Exception as e:
                print("ERR", u, e)

if __name__ == "__main__":
    import sys
    cmd = sys.argv[1] if len(sys.argv)>1 else "seed-and-run"
    if cmd == "seed-and-run":
        seed_and_run()
