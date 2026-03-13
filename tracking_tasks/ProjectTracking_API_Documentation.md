# Project Tracking API — Tài liệu API & Cách Test (Teams Webhook + ICS)

> **Base URL (local):** `http://localhost:8000`  
> **Swagger:** `http://localhost:8000/api/schema/swagger-ui/`  
> **Redoc:** `http://localhost:8000/api/schema/redoc/`  
> **Ghi chú:** Server sử dụng Django + DRF, JWT (SimpleJWT), SQLite (đã seed).

---

## 0) Chuẩn bị & Tài khoản mẫu
- Server đang chạy ở `http://localhost:8000` (Docker hoặc local).
- **Users mẫu:**
  - `admin / password123` (staff)
  - `phuc / password123`
  - `khoa / password123`
  - `tai / password123`
  - `thanhtam / password123`

Token JWT cần cho hầu hết API **trừ** ICS (public). Lấy token ở **Auth → Login**.

---

## 1) Auth (JWT)
### 1.1 Đăng ký
**POST** `/api/auth/register/`  
**Body:**
```json
{
  "username": "newuser",
  "email": "newuser@example.com",
  "password": "password123"
}
```
**200/201:** `{ "detail": "Đăng ký thành công!" }`

### 1.2 Đăng nhập (lấy access/refresh)
**POST** `/api/auth/login/`  
**Body:**
```json
{ "username": "phuc", "password": "password123" }
```
**200 OK (ví dụ):**
```json
{
  "refresh": "<REFRESH_TOKEN>",
  "access": "<ACCESS_TOKEN>"
}
```
> Dùng `access` trong header: `Authorization: Bearer <ACCESS_TOKEN>`

### 1.3 Refresh access token
**POST** `/api/auth/refresh/`  
**Body:**
```json
{ "refresh": "<REFRESH_TOKEN>" }
```
**200 OK:**
```json
{ "access": "<NEW_ACCESS>" }
```

---

## 2) Microsoft Teams Webhook (Thông báo khi Tạo/Hoàn thành Task)
### 2.1 Cấu hình Webhook
- **Cách A (theo Team – khuyên dùng):** `/admin → Teams → UIT Demo Team → webhook_url` dán **Teams Incoming Webhook URL** (dạng `https://*.webhook.office.com/webhookb2/...`) → **Save**.
- **Cách B (toàn cục qua .env):** đặt
  ```env
  GLOBAL_WEBHOOK_URL=https://*.webhook.office.com/webhookb2/...
  ```
  rồi **restart** app.  
**Ưu tiên:** dùng `Team.webhook_url` trước; nếu trống mới dùng `GLOBAL_WEBHOOK_URL`.

### 2.2 Sự kiện sẽ gửi
- **Tạo Task mới** → gửi message: `New task: <title> in project <project>`
- **Chuyển Task sang `done`** → gửi message: `Completed: <title> in project <project>`

### 2.3 Cách test nhanh
1) Lấy `access` token (Login).  
2) **POST** `/api/tasks/` với body ví dụ bên dưới → Teams channel sẽ nhận **New task**.  
3) **PATCH** `/api/tasks/{id}/` body `{ "status": "done" }` → Teams nhận **Completed**.

---

## 3) ICS Calendar feed (PUBLIC – không cần JWT)
**GET** `/api/calendar/ics/?user=<id>&days=60`  
- Trả về `text/calendar` (ICS).  
- Lấy các Task **assign cho user `<id>`** có `due_date` từ 7 ngày trước đến `days` ngày tới (mặc định 60).

**Cách dùng với Google Calendar:**
- `Other calendars` → `From URL` → dán link ICS:  
  `http://localhost:8000/api/calendar/ics/?user=2` (ví dụ: user `phuc` id=2).

---

## 4) Resources & CRUD Endpoints

> **Pagination:** DRF PageNumberPagination mặc định `page_size=10`.  
> **Auth:** trừ ICS, các API bên dưới yêu cầu JWT. Staff (admin) thấy toàn bộ; user thường bị giới hạn theo team/assignment.

### 4.1 Team
- **GET/POST** `/api/teams/`
- **GET/PATCH/DELETE** `/api/teams/{id}/`

**Fields quan trọng:**
```json
{
  "id": 1,
  "name": "UIT Demo Team",
  "members": [{ "id": 2, "username": "phuc", "email": "..." }, ...],
  "member_ids": [2,3,4,5],   // dùng khi POST/PATCH
  "webhook_url": "https://*.webhook.office.com/webhookb2/..." // Incoming Webhook Teams
}
```

**Test tạo Team:**
```json
{
  "name": "New Team",
  "member_ids": [2,3]
}
```

### 4.2 Project
- **GET/POST** `/api/projects/`
- **GET/PATCH/DELETE** `/api/projects/{id}/`

**Fields:**
```json
{
  "id": 1,
  "team": 1,
  "name": "Project Tracking API",
  "description": "Demo API-only",
  "owner": { "id": 2, "username": "phuc", "email": "phuc@example.com" },
  "owner_id": 2,
  "created_at": "2025-09-13T10:00:00Z"
}
```

**Test tạo Project:**
```json
{
  "team": 1,
  "name": "My Project",
  "description": "Description",
  "owner_id": 2
}
```

### 4.3 Task
- **GET/POST** `/api/tasks/`
- **GET/PATCH/DELETE** `/api/tasks/{id}/`

> **Sự kiện:** Khi **create** → gửi email + Teams webhook. Khi **status** → `done` → webhook “Completed”.

**Fields:**
```json
{
  "id": 10,
  "project": 1,
  "title": "Implement endpoints",
  "description": "",
  "status": "todo",           // todo | in_progress | done
  "assignees": [{ "id": 2, "username": "phuc" }],
  "assignee_ids": [2],        // dùng khi POST/PATCH
  "estimate_minutes": 480,
  "due_date": "2025-09-20",
  "tags": [{ "id": 1, "name": "feature" }],
  "tag_ids": [1],             // dùng khi POST/PATCH
  "created_at": "...",
  "completed_at": null
}
```

**Test tạo Task (triggers Teams “New task”):**
```json
{
  "project": 1,
  "title": "Test Teams webhook",
  "estimate_minutes": 30,
  "assignee_ids": [2]
}
```

**Test hoàn thành Task (triggers “Completed”):**
```json
{ "status": "done" }
```

### 4.4 Subtask
- **GET/POST** `/api/subtasks/`
- **GET/PATCH/DELETE** `/api/subtasks/{id}/`

**Fields:**
```json
{
  "id": 21,
  "task": 10,
  "title": "Write unit tests",
  "status": "in_progress",
  "created_at": "...",
  "completed_at": null
}
```

**Test tạo Subtask:**
```json
{ "task": 10, "title": "Write unit tests" }
```

### 4.5 TimeEntry
- **GET/POST** `/api/time-entries/`
- **GET/PATCH/DELETE** `/api/time-entries/{id}/`

**Fields:**
```json
{
  "id": 5,
  "task": 10,
  "user": { "id": 2, "username": "phuc" },
  "user_id": 2,               // dùng khi POST/PATCH
  "minutes": 90,
  "is_pomodoro": true,
  "started_at": "2025-09-12T02:12:00Z",
  "created_at": "2025-09-12T02:12:00Z"
}
```

**Test tạo TimeEntry:**
```json
{
  "task": 10,
  "user_id": 2,
  "minutes": 45,
  "is_pomodoro": false,
  "started_at": "2025-09-13T08:00:00Z"
}
```

### 4.6 Tag
- **GET/POST** `/api/tags/`
- **GET/PATCH/DELETE** `/api/tags/{id}/`

**Fields:**
```json
{ "id": 1, "name": "feature", "color": "#10b981" }
```

**Test tạo Tag:**
```json
{ "name": "research", "color": "#8b5cf6" }
```

---

## 5) Analytics
### 5.1 Summary
**GET** `/api/analytics/summary/?from=&to=&project=&user=&tag=`

**Query params:**
- `from` / `to` (YYYY-MM-DD): lọc theo ngày của `started_at` (TimeEntry)
- `project` (id), `user` (id), `tag` (id)

**200 OK (ví dụ):**
```json
{
  "total_minutes": 195,
  "by_user": [
    { "id": 2, "name": "phuc", "minutes": 60 },
    { "id": 3, "name": "khoa", "minutes": 90 }
  ],
  "by_project": [
    { "id": 1, "name": "Project Tracking API", "minutes": 195 }
  ],
  "by_tag": [
    { "id": 1, "name": "feature", "minutes": 150 },
    { "id": 2, "name": "doc", "minutes": 45 }
  ]
}
```

### 5.2 Burndown
**GET** `/api/analytics/burndown/?project=<id>&days=14`

**200 OK (ví dụ):**
```json
{
  "project": { "id": 1, "name": "Project Tracking API" },
  "total_estimate_minutes": 810,
  "days": 14,
  "series": [
    { "date": "2025-09-01", "remaining_minutes": 780 },
    { "date": "2025-09-02", "remaining_minutes": 700 }
  ]
}
```

---

## 6) Cách test nhanh (Swagger & cURL)

### 6.1 Swagger
1) Mở `http://localhost:8000/api/schema/swagger-ui/`  
2) Bấm **Authorize** → `Bearer <ACCESS_TOKEN>` (lấy ở Login).  
3) Thứ tự gợi ý:
   - **Auth → Login**
   - **Teams → PATCH /api/teams/1/** (gán `webhook_url` nếu test Teams)
   - **Tasks → POST** (triggers Teams “New task”)
   - **Tasks → PATCH /{id}/** `{"status":"done"}` (triggers “Completed”)
   - **Analytics → Summary**
   - **ICS**: mở `GET /api/calendar/ics/?user=2` (no JWT)

### 6.2 cURL mẫu
```bash
# Login
ACCESS=$(curl -s -X POST http://localhost:8000/api/auth/login/   -H 'Content-Type: application/json'   -d '{"username":"phuc","password":"password123"}' | python - <<'PY'
import sys, json
print(json.load(sys.stdin)['access'])
PY
)

# Tạo task (triggers Teams)
curl -X POST http://localhost:8000/api/tasks/   -H "Authorization: Bearer $ACCESS" -H "Content-Type: application/json"   -d '{"project":1,"title":"Test Teams webhook","estimate_minutes":30,"assignee_ids":[2]}'

# Hoàn thành task id=1 (ví dụ)
curl -X PATCH http://localhost:8000/api/tasks/1/   -H "Authorization: Bearer $ACCESS" -H "Content-Type: application/json"   -d '{"status":"done"}'

# ICS (public)
curl "http://localhost:8000/api/calendar/ics/?user=2&days=60"
```

---

## 7) Lỗi thường gặp & Cách xử lý
- **401 Unauthorized / Token expired**: đăng nhập lại để có access token mới.  
- **403 Forbidden**: user thường truy cập resource không thuộc team/assignment.  
- **Không thấy thông báo Teams**: kiểm tra `webhook_url` đã dán đúng **và Save**; nếu dùng `.env` phải **restart**; tenant đã bật **Incoming Webhooks**.

---

## 8) Phụ lục — Mô hình dữ liệu (rút gọn)
- **Team(name, members[M2M User], webhook_url)**
- **Project(team→Team, name, description, owner→User, created_at)**
- **Task(project→Project, title, description, status, assignees[M2M User], estimate_minutes, due_date, tags[M2M Tag], created_at, completed_at)**
- **Subtask(task→Task, title, status, created_at, completed_at)**
- **TimeEntry(task→Task, user→User, minutes, is_pomodoro, started_at, created_at)**
- **Tag(name, color)**

---

