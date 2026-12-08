import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))
os.chdir(os.path.join(os.path.dirname(__file__), '..', 'backend'))
from database import Base, engine, SessionLocal
from models import Region
Base.metadata.create_all(bind=engine)
db = SessionLocal()
if not db.query(Region).count():
    for code,name in [("TOS","Toshkent"),("SAM","Samarqand")]:
        db.add(Region(code=code,name_uz=name))
    db.commit()
print("seeded")