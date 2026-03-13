# Project Tracking API — Team Webhook + ICS (Django + DRF, SQLite, API-only)

**Nhóm:** Phuc, Khoa, Tai, Thanh Tam  
1) **Team Webhook** (Teams/Slack/Discord): khi **tạo** hoặc **hoàn thành** Task sẽ gửi message vào **webhook của Team**.  
2) **ICS Calendar feed (public, không JWT)**: `GET /api/calendar/ics/?user=<id>` — có thể **subscribe** vào Google Calendar/Outlook.


---

## I. Chạy bằng Docker — **1 lệnh**
```bash
docker compose up --build
```
Mở:
- Swagger: http://localhost:8000/api/schema/swagger-ui/
- Redoc:   http://localhost:8000/api/schema/redoc/
- `/` tự redirect sang Swagger.

**DB:** Có `db.sqlite3` sẵn → container **bỏ qua migrate**.  
**Email:** console backend (thấy nội dung email trong log container).

### Tài khoản mẫu
- `admin / password123` (staff)
- `phuc / password123`
- `khoa / password123`
- `tai / password123`
- `thanhtam / password123`

---

## II. Chạy LOCAL (không Docker)
```bash
python3 -m venv venv
source .venv/bin/activate
pip install -r requirements.txt

# Nếu muốn DB mới: xoá db.sqlite3 rồi migrate:
# python manage.py migrate

python manage.py runserver
```
Swagger/Redoc như phần Docker.

---

## III. Team Webhook (Teams/Slack/Discord)
### Cách cấu hình
- Vào **Django admin** (`/admin/`) → **Teams** → mở team **UIT Demo Team** → dán **webhook URL** vào field `webhook_url` và **Save**.  
  - Slack Incoming Webhook có dạng `https://hooks.slack.com/services/...`  
  - Discord Webhook có dạng `https://discord.com/api/webhooks/...`
- (Tuỳ chọn) Đặt **GLOBAL_WEBHOOK_URL** trong `.env` nếu muốn dùng webhook chung cho mọi team khi team chưa có `webhook_url`.

### Hành vi
- **Tạo Task** → gửi: `:sparkles: New task: *<title>* in project *<project>*`  
- **Hoàn thành Task** (`status=done`) → gửi: `:white_check_mark: Completed: *<title>* in project *<project>*`

> Payload tương thích Teams/Slack/Discord: server gửi cả `text` và `content` trong JSON để 2 bên đều hiểu.

---

## IV. ICS Calendar (Public, không JWT)
- Endpoint: `GET /api/calendar/ics/?user=<id>&days=60`  
- Nội dung: tất cả Task **được assign** cho user có `due_date` trong quá khứ 7 ngày đến tương lai `days` ngày (mặc định 60).  
- Cách dùng:
  1. Lấy URL: `http://localhost:8000/api/calendar/ics/?user=2` (ví dụ user `phuc` có id=2).
  2. Google Calendar → **Other calendars** → **From URL** → dán URL ở trên → **Add calendar**.
  3. Lịch sẽ hiển thị các deadline (all-day events).

> Vì public nên *không cần JWT*. Dùng cho demo nội bộ. Nếu muốn private, đổi `permission_classes` sang `IsAuthenticated`.

---

## V. Auth (JWT)
- `POST /api/auth/login/`  → `{ "access", "refresh" }`
- `POST /api/auth/refresh/` → `{ "access" }`
- `POST /api/auth/register/` → đăng ký public (demo)  
Trong Swagger, bấm **Authorize** rồi dán `Bearer <ACCESS_TOKEN>`.

---

## VI. Endpoints chính
- `GET/POST /api/teams/` — viết bằng `member_ids`, có field `webhook_url`
- `GET/POST /api/projects/` — viết bằng `owner_id`
- `GET/POST /api/tasks/` — viết bằng `assignee_ids`, `tag_ids`; email + webhook khi tạo; webhook khi hoàn thành
- `GET/POST /api/subtasks/`
- `GET/POST /api/time-entries/`
- `GET/POST /api/tags/`
- Analytics:
  - `GET /api/analytics/summary/?from=&to=&project=&user=&tag=`
  - `GET /api/analytics/burndown/?project=<id>&days=14`

---

## VII. Postman
Import `postman_collection.json` (đã kèm):  
- Login, List Projects, Create Task (thử webhook), Complete Task (thử webhook), Analytics, ICS.

---

## VIII. Ghi chú
- `.env` là demo public (không dùng cho prod). Đổi `SECRET_KEY` sẽ làm token cũ invalid.
- Quyền: user thường thấy data trong team của mình (hoặc task được assign); staff thấy toàn bộ.
