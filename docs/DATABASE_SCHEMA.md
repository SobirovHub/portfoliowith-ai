# Maʼlumotlar bazasi sxemasi (DATABASE_SCHEMA)

```mermaid
erDiagram
  users ||--o{ homes : owns
  users ||--o{ referrals : inviter
  users ||--o{ user_items : has
  users ||--o{ visits : makes
  homes ||--o{ home_decorations : has
  homes ||--o{ production_state : has
  regions ||--o{ users : chosen
  items ||--o{ user_items : catalog
  quests ||--o{ user_quests : assigned
  audit_log }o--|| users : actor
```

## Asosiy jadvallar
- users(id, telegram_id, display_name, region_id, created_at, blocked)
- regions(id, code, name_uz)
- homes(id, user_id, tier, created_at)
- home_decorations(id, home_id, item_id, x, y)
- items(id, code, name_uz, type, price_coin, price_wood)
- user_items(id, user_id, item_id, qty)
- production_state(id, home_id, wood_accrued, food_accrued, last_collected_at, capacity_wood, capacity_food)
- quests(id, code, title_uz, reward_coin, reward_wood, reward_food)
- user_quests(id, user_id, quest_id, status, assigned_date)
- referrals(id, inviter_id, invitee_id, status, created_at, reward_granted_at)
- visits(id, visitor_id, host_id, created_at, gift_type)
- audit_log(id, actor_id, action, payload, created_at)
- moderation_reports(id, reporter_id, target_id, reason, created_at)