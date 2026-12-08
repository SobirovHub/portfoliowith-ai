from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean, Text, JSON
from sqlalchemy.orm import relationship
from database import Base
from datetime import datetime

class Region(Base):
    __tablename__ = "regions"
    id = Column(Integer, primary_key=True)
    code = Column(String, unique=True)
    name_uz = Column(String)

class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    telegram_id = Column(String, unique=True, index=True)
    display_name = Column(String)
    region_id = Column(Integer, ForeignKey("regions.id"), nullable=True)
    blocked = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    homes = relationship("Home", back_populates="owner")
    items = relationship("UserItem", back_populates="user")

class Home(Base):
    __tablename__ = "homes"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    tier = Column(Integer, default=1)
    created_at = Column(DateTime, default=datetime.utcnow)
    owner = relationship("User", back_populates="homes")
    decorations = relationship("HomeDecoration", back_populates="home")
    production = relationship("ProductionState", back_populates="home", uselist=False)

class HomeDecoration(Base):
    __tablename__ = "home_decorations"
    id = Column(Integer, primary_key=True)
    home_id = Column(Integer, ForeignKey("homes.id"))
    item_id = Column(Integer, ForeignKey("items.id"))
    x = Column(Float, default=0)
    y = Column(Float, default=0)
    home = relationship("Home", back_populates="decorations")

class Item(Base):
    __tablename__ = "items"
    id = Column(Integer, primary_key=True)
    code = Column(String, unique=True)
    name_uz = Column(String)
    type = Column(String)  # decoration, resource
    price_coin = Column(Integer, default=0)
    price_wood = Column(Integer, default=0)

class UserItem(Base):
    __tablename__ = "user_items"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    item_id = Column(Integer, ForeignKey("items.id"))
    qty = Column(Integer, default=0)
    user = relationship("User", back_populates="items")

class ProductionState(Base):
    __tablename__ = "production_state"
    id = Column(Integer, primary_key=True)
    home_id = Column(Integer, ForeignKey("homes.id"))
    wood_accrued = Column(Float, default=0)
    food_accrued = Column(Float, default=0)
    last_collected_at = Column(DateTime, default=datetime.utcnow)
    capacity_wood = Column(Integer, default=100)
    capacity_food = Column(Integer, default=200)
    home = relationship("Home", back_populates="production")

class Quest(Base):
    __tablename__ = "quests"
    id = Column(Integer, primary_key=True)
    code = Column(String, unique=True)
    title_uz = Column(String)
    reward_coin = Column(Integer, default=0)
    reward_wood = Column(Integer, default=0)
    reward_food = Column(Integer, default=0)

class UserQuest(Base):
    __tablename__ = "user_quests"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    quest_id = Column(Integer, ForeignKey("quests.id"))
    status = Column(String, default="assigned")  # assigned, done
    assigned_date = Column(String)

class Referral(Base):
    __tablename__ = "referrals"
    id = Column(Integer, primary_key=True)
    inviter_id = Column(Integer, ForeignKey("users.id"))
    invitee_id = Column(Integer, ForeignKey("users.id"))
    status = Column(String, default="pending")
    created_at = Column(DateTime, default=datetime.utcnow)
    reward_granted_at = Column(DateTime, nullable=True)

class Visit(Base):
    __tablename__ = "visits"
    id = Column(Integer, primary_key=True)
    visitor_id = Column(Integer, ForeignKey("users.id"))
    host_id = Column(Integer, ForeignKey("users.id"))
    gift_type = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class AuditLog(Base):
    __tablename__ = "audit_log"
    id = Column(Integer, primary_key=True)
    actor_id = Column(Integer, nullable=True)
    action = Column(String)
    payload = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class ModerationReport(Base):
    __tablename__ = "moderation_reports"
    id = Column(Integer, primary_key=True)
    reporter_id = Column(Integer, ForeignKey("users.id"))
    target_id = Column(Integer, ForeignKey("users.id"))
    reason = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)