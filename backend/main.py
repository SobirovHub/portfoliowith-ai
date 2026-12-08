import os
from fastapi import FastAPI, Depends, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from database import get_db, Base, engine
from models import *
from datetime import datetime, timedelta
import hashlib, hmac, json, urllib.parse

Base.metadata.create_all(bind=engine)

app = FastAPI(title="O'zbekona Uy API")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

# Serve frontend build if present (single-service deploy)
import os
from fastapi.staticfiles import StaticFiles
frontend_dist = os.path.join(os.path.dirname(__file__), "..", "frontend", "dist")
if os.path.isdir(frontend_dist):
    app.mount("/", StaticFiles(directory=frontend_dist, html=True), name="frontend")

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
DEV_MODE = os.getenv("DEV_MODE", "true").lower() == "true"

def audit(db, actor_id, action, payload=None):
    db.add(AuditLog(actor_id=actor_id, action=action, payload=json.dumps(payload) if payload else None))
    db.commit()

def get_or_create_user(db, telegram_id, display_name):
    u = db.query(User).filter(User.telegram_id == telegram_id).first()
    if not u:
        u = User(telegram_id=telegram_id, display_name=display_name)
        db.add(u); db.commit(); db.refresh(u)
        # starter home
        h = Home(user_id=u.id, tier=1)
        db.add(h); db.commit(); db.refresh(h)
        db.add(ProductionState(home_id=h.id))
        db.commit()
    return u

def validate_init_data(init_data: str):
    if DEV_MODE and init_data.startswith("dev:"):
        # dev mode: dev:<telegram_id>:<name>
        parts = init_data.split(":", 2)
        return parts[1], parts[2] if len(parts)>2 else "Dev User"
    if not BOT_TOKEN:
        raise HTTPException(400, "BOT_TOKEN not set")
    parsed = urllib.parse.parse_qs(init_data, keep_blank_values=True)
    received_hash = parsed.get("hash", [None])[0]
    if not received_hash:
        raise HTTPException(401, "no hash")
    data_check = []
    for k in sorted(parsed.keys()):
        if k == "hash": continue
        data_check.append(f"{k}={parsed[k][0]}")
    data_check_str = "\n".join(data_check)
    calc = hmac.new(BOT_TOKEN.encode(), data_check_str.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(calc, received_hash):
        raise HTTPException(401, "bad hash")
    user_json = parsed.get("user", [None])[0]
    if not user_json:
        raise HTTPException(401, "no user")
    u = json.loads(user_json)
    return str(u["id"]), u.get("first_name", "User")

@app.post("/auth/web-login")
def web_login(name: str, db: Session = Depends(get_db)):
    tg_id = "web:" + name
    u = get_or_create_user(db, tg_id, name)
    return {"init_data": f"dev:{tg_id}:{name}", "user": {"id": u.id, "display_name": u.display_name}}

def current_user(x_init_data: str = Header(None, alias="X-Init-Data"), db: Session = Depends(get_db)):
    if not x_init_data:
        raise HTTPException(401, "missing init data")
    tg_id, name = validate_init_data(x_init_data)
    return get_or_create_user(db, tg_id, name)

@app.get("/health")
def health():
    return {"ok": True}

@app.get("/regions")
def regions(db: Session = Depends(get_db)):
    if not db.query(Region).count():
        for code, name in [("TOS","Toshkent"),("SAM","Samarqand"),("BUX","Buxoro"),("XIV","Xiva"),("FAR","Farg'ona"),("AND","Andijon"),("NAM","Namangan"),("QAS","Qashqadaryo"),("SUR","Surxondaryo"),("NAV","Navoiy"),("JIZ","Jizzax"),("SIR","Sirdaryo"),("QOR","Qoraqalpog'iston"),("XOR","Xorazm")]:
            db.add(Region(code=code, name_uz=name))
        db.commit()
    return [{"id":r.id,"code":r.code,"name_uz":r.name_uz} for r in db.query(Region).all()]

@app.post("/profile/region")
def set_region(region_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    user.region_id = region_id
    db.commit()
    audit(db, user.id, "set_region", {"region_id": region_id})
    return {"ok": True}

@app.get("/me")
def me(user: User = Depends(current_user), db: Session = Depends(get_db)):
    home = db.query(Home).filter(Home.user_id==user.id).first()
    return {"id":user.id,"display_name":user.display_name,"region_id":user.region_id,"home_tier":home.tier if home else None}

@app.get("/home")
def home(user: User = Depends(current_user), db: Session = Depends(get_db)):
    h = db.query(Home).filter(Home.user_id==user.id).first()
    decs = [{"id":d.id,"item_id":d.item_id,"x":d.x,"y":d.y} for d in h.decorations]
    prod = h.production
    # accrue
    now = datetime.utcnow()
    delta = (now - prod.last_collected_at).total_seconds()/3600.0
    wood_add = min(prod.capacity_wood - prod.wood_accrued, delta*1.0)
    food_add = min(prod.capacity_food - prod.food_accrued, delta*2.0)
    prod.wood_accrued += max(0, wood_add)
    prod.food_accrued += max(0, food_add)
    prod.last_collected_at = now
    db.commit()
    return {"tier":h.tier,"decorations":decs,"wood":prod.wood_accrued,"food":prod.food_accrued,"capacity_wood":prod.capacity_wood,"capacity_food":prod.capacity_food}

@app.post("/home/collect")
def collect(user: User = Depends(current_user), db: Session = Depends(get_db)):
    h = db.query(Home).filter(Home.user_id==user.id).first()
    prod = h.production
    w = int(prod.wood_accrued); f = int(prod.food_accrued)
    prod.wood_accrued = 0; prod.food_accrued = 0
    # store in user_items as virtual? We'll track via a simple balance: add to a "wallet" item-less. Use UserItem with special items.
    def add_res(code, qty):
        it = db.query(Item).filter(Item.code==code).first()
        if not it:
            it = Item(code=code, name_uz=code, type="resource"); db.add(it); db.commit(); db.refresh(it)
        ui = db.query(UserItem).filter(UserItem.user_id==user.id, UserItem.item_id==it.id).first()
        if not ui:
            ui = UserItem(user_id=user.id, item_id=it.id, qty=0); db.add(ui)
        ui.qty += qty; db.commit()
    add_res("coin", 0)
    add_res("wood", w); add_res("food", f)
    audit(db, user.id, "collect", {"wood":w,"food":f})
    return {"wood":w,"food":f}

@app.get("/balance")
def balance(user: User = Depends(current_user), db: Session = Depends(get_db)):
    out = {}
    for code in ["coin","wood","food"]:
        it = db.query(Item).filter(Item.code==code).first()
        if it:
            ui = db.query(UserItem).filter(UserItem.user_id==user.id, UserItem.item_id==it.id).first()
            out[code] = ui.qty if ui else 0
        else:
            out[code] = 0
    # xp
    it = db.query(Item).filter(Item.code=="xp").first()
    if it:
        ui = db.query(UserItem).filter(UserItem.user_id==user.id, UserItem.item_id==it.id).first()
        out["xp"] = ui.qty if ui else 0
    else:
        out["xp"] = 0
    return out

@app.post("/home/upgrade")
def upgrade(user: User = Depends(current_user), db: Session = Depends(get_db)):
    h = db.query(Home).filter(Home.user_id==user.id).first()
    costs = {1:(100,20), 2:(300,60)}
    if h.tier not in costs:
        raise HTTPException(400, "max tier")
    coin_cost, wood_cost = costs[h.tier]
    # check balance
    def get_qty(code):
        it = db.query(Item).filter(Item.code==code).first()
        if not it: return 0
        ui = db.query(UserItem).filter(UserItem.user_id==user.id, UserItem.item_id==it.id).first()
        return ui.qty if ui else 0
    if get_qty("coin") < coin_cost or get_qty("wood") < wood_cost:
        raise HTTPException(400, "not enough resources")
    def dec(code, qty):
        it = db.query(Item).filter(Item.code==code).first()
        ui = db.query(UserItem).filter(UserItem.user_id==user.id, UserItem.item_id==it.id).first()
        ui.qty -= qty; db.commit()
    dec("coin", coin_cost); dec("wood", wood_cost)
    h.tier += 1
    db.commit()
    audit(db, user.id, "upgrade", {"tier":h.tier})
    return {"tier":h.tier}

@app.get("/items")
def items(db: Session = Depends(get_db)):
    if not db.query(Item).filter(Item.type=="decoration").count():
        for code,name,pc,pw in [("suzani","Suzani",20,5),("abrabandi","Abrabandi",25,5),("anor","Anor daraxti",30,10),("tandir","Tandir",40,15),("ayvon","Ayvon ustuni",50,20)]:
            db.add(Item(code=code,name_uz=name,type="decoration",price_coin=pc,price_wood=pw))
        db.commit()
    return [{"id":i.id,"code":i.code,"name_uz":i.name_uz,"type":i.type,"price_coin":i.price_coin,"price_wood":i.price_wood} for i in db.query(Item).filter(Item.type=="decoration").all()]

@app.post("/shop/buy")
def buy(item_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    it = db.query(Item).filter(Item.id==item_id).first()
    if not it: raise HTTPException(404,"item not found")
    def get_qty(code):
        i = db.query(Item).filter(Item.code==code).first()
        if not i: return 0
        ui = db.query(UserItem).filter(UserItem.user_id==user.id, UserItem.item_id==i.id).first()
        return ui.qty if ui else 0
    if get_qty("coin") < it.price_coin or get_qty("wood") < it.price_wood:
        raise HTTPException(400, "not enough")
    def dec(code, qty):
        i = db.query(Item).filter(Item.code==code).first()
        ui = db.query(UserItem).filter(UserItem.user_id==user.id, UserItem.item_id==i.id).first()
        ui.qty -= qty; db.commit()
    if it.price_coin: dec("coin", it.price_coin)
    if it.price_wood: dec("wood", it.price_wood)
    ui = db.query(UserItem).filter(UserItem.user_id==user.id, UserItem.item_id==it.id).first()
    if not ui:
        ui = UserItem(user_id=user.id, item_id=it.id, qty=0); db.add(ui)
    ui.qty += 1; db.commit()
    audit(db, user.id, "buy", {"item":it.code})
    return {"ok": True}

@app.post("/home/decorate")
def decorate(item_id: int, x: float=0, y: float=0, user: User = Depends(current_user), db: Session = Depends(get_db)):
    # consume one from inventory
    ui = db.query(UserItem).filter(UserItem.user_id==user.id, UserItem.item_id==item_id).first()
    if not ui or ui.qty < 1:
        raise HTTPException(400, "no item")
    ui.qty -= 1; db.commit()
    h = db.query(Home).filter(Home.user_id==user.id).first()
    db.add(HomeDecoration(home_id=h.id, item_id=item_id, x=x, y=y)); db.commit()
    return {"ok": True}

@app.get("/quests")
def quests(user: User = Depends(current_user), db: Session = Depends(get_db)):
    if not db.query(Quest).count():
        for code,title,rc,rw,rf in [("q1","Kunlik: 1 marta yig'ish",10,2,2),("q2","Kunlik: 1 bezak sotib olish",15,0,0),("q3","Kunlik: do'st taklif qilish",20,5,5)]:
            db.add(Quest(code=code,title_uz=title,reward_coin=rc,reward_wood=rw,reward_food=rf))
        db.commit()
    today = datetime.utcnow().date().isoformat()
    # assign if none today
    assigned = db.query(UserQuest).filter(UserQuest.user_id==user.id, UserQuest.assigned_date==today).all()
    if not assigned:
        for q in db.query(Quest).all():
            db.add(UserQuest(user_id=user.id, quest_id=q.id, assigned_date=today))
        db.commit()
        assigned = db.query(UserQuest).filter(UserQuest.user_id==user.id, UserQuest.assigned_date==today).all()
    out = []
    for uq in assigned:
        q = db.query(Quest).filter(Quest.id==uq.quest_id).first()
        out.append({"id":uq.id,"title_uz":q.title_uz,"status":uq.status,"reward_coin":q.reward_coin,"reward_wood":q.reward_wood,"reward_food":q.reward_food})
    return out

@app.post("/quests/{uq_id}/complete")
def complete_quest(uq_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    uq = db.query(UserQuest).filter(UserQuest.id==uq_id, UserQuest.user_id==user.id).first()
    if not uq or uq.status=="done":
        raise HTTPException(400, "invalid")
    q = db.query(Quest).filter(Quest.id==uq.quest_id).first()
    uq.status = "done"; db.commit()
    def add(code, qty):
        if qty<=0: return
        it = db.query(Item).filter(Item.code==code).first()
        if not it:
            it = Item(code=code,name_uz=code,type="resource"); db.add(it); db.commit(); db.refresh(it)
        ui = db.query(UserItem).filter(UserItem.user_id==user.id, UserItem.item_id==it.id).first()
        if not ui:
            ui = UserItem(user_id=user.id, item_id=it.id, qty=0); db.add(ui)
        ui.qty += qty; db.commit()
    add("coin", q.reward_coin); add("wood", q.reward_wood); add("food", q.reward_food)
    audit(db, user.id, "quest_complete", {"quest":q.code})
    return {"ok": True}

@app.post("/referral/create")
def referral_create(invitee_telegram_id: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    # invitee must exist
    invitee = db.query(User).filter(User.telegram_id==invitee_telegram_id).first()
    if not invitee:
        raise HTTPException(404, "invitee not found")
    if invitee.id == user.id:
        raise HTTPException(400, "self referral")
    exists = db.query(Referral).filter(Referral.inviter_id==user.id, Referral.invitee_id==invitee.id).first()
    if exists:
        return {"status": exists.status}
    r = Referral(inviter_id=user.id, invitee_id=invitee.id, status="pending")
    db.add(r); db.commit(); db.refresh(r)
    audit(db, user.id, "referral_create", {"invitee":invitee.id})
    return {"status": r.status}

@app.post("/referral/milestone")
def referral_milestone(invitee_telegram_id: str, milestone: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    invitee = db.query(User).filter(User.telegram_id==invitee_telegram_id).first()
    if not invitee: raise HTTPException(404,"invitee not found")
    r = db.query(Referral).filter(Referral.inviter_id==user.id, Referral.invitee_id==invitee.id).first()
    if not r: raise HTTPException(404,"referral not found")
    # delayed reward: grant on milestone
    if r.reward_granted_at is None:
        # cap check
        count = db.query(Referral).filter(Referral.inviter_id==user.id, Referral.reward_granted_at!=None).count()
        if count >= 50:
            raise HTTPException(400, "cap reached")
        # grant to both
        def add(uid, code, qty):
            it = db.query(Item).filter(Item.code==code).first()
            if not it:
                it = Item(code=code,name_uz=code,type="resource"); db.add(it); db.commit(); db.refresh(it)
            ui = db.query(UserItem).filter(UserItem.user_id==uid, UserItem.item_id==it.id).first()
            if not ui:
                ui = UserItem(user_id=uid, item_id=it.id, qty=0); db.add(ui)
            ui.qty += qty; db.commit()
        for uid in (user.id, invitee.id):
            add(uid,"coin",50); add(uid,"wood",10); add(uid,"food",10)
        r.reward_granted_at = datetime.utcnow(); r.status="rewarded"; db.commit()
        audit(db, user.id, "referral_reward", {"invitee":invitee.id,"milestone":milestone})
    return {"status": r.status}

@app.post("/visits")
def visit(host_telegram_id: str, gift: str = "salom", user: User = Depends(current_user), db: Session = Depends(get_db)):
    host = db.query(User).filter(User.telegram_id==host_telegram_id).first()
    if not host: raise HTTPException(404,"host not found")
    db.add(Visit(visitor_id=user.id, host_id=host.id, gift_type=gift)); db.commit()
    audit(db, user.id, "visit", {"host":host.id})
    return {"ok": True}

@app.post("/report")
def report(target_telegram_id: str, reason: str, user: User = Depends(current_user), db: Session = Depends(get_db)):
    target = db.query(User).filter(User.telegram_id==target_telegram_id).first()
    if not target: raise HTTPException(404,"target not found")
    db.add(ModerationReport(reporter_id=user.id, target_id=target.id, reason=reason)); db.commit()
    audit(db, user.id, "report", {"target":target.id})
    return {"ok": True}