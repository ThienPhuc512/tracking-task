# 📚 HƯỚNG DẪN SỬ DỤNG PROJECT TRACKING API

## 🎯 Tổng quan
Dự án **Project Tracking API** là một hệ thống quản lý dự án và theo dõi tiến độ công việc được xây dựng bằng Django REST Framework và SQLite. Hệ thống hỗ trợ quản lý teams, projects, tasks, time tracking và tích hợp webhook thông báo.

---

## 🚀 CÁCH CHẠY DỰ ÁN

### Phương pháp 1: Sử dụng Docker (Khuyến nghị)

```bash
# 1. Khởi động Docker Desktop
open -a Docker

# 2. Chạy dự án
docker compose up --build

# 3. Truy cập ứng dụng
# - Swagger UI: http://localhost:8000/api/schema/swagger-ui/
# - Admin: http://localhost:8000/admin/
```

### Phương pháp 2: Chạy local

```bash
# 1. Tạo virtual environment
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# hoặc venv\Scripts\activate  # Windows

# 2. Cài đặt dependencies
pip install -r requirements.txt

# 3. Chạy migrations (nếu cần)
python manage.py migrate

# 4. Chạy server
python manage.py runserver
```

---

## 🔑 TÀI KHOẢN ĐĂNG NHẬP

| Username | Password | Vai trò | Mô tả |
|----------|----------|---------|-------|
| `admin` | `password123` | Superuser | Quản trị viên hệ thống |
| `phuc` | `password123` | User | Thành viên team |
| `khoa` | `password123` | User | Thành viên team |
| `tai` | `password123` | User | Thành viên team |
| `thanhtam` | `password123` | User | Thành viên team |

---

## 🌐 TRUY CẬP ỨNG DỤNG

### 1. Swagger UI (Giao diện API chính)
**URL**: http://localhost:8000/api/schema/swagger-ui/

**Tính năng**:
- Xem tất cả API endpoints
- Test API trực tiếp trên giao diện
- Xem request/response examples
- Đăng nhập và sử dụng JWT token

### 2. Django Admin
**URL**: http://localhost:8000/admin/

**Tính năng**:
- Quản lý users, teams, projects, tasks
- Cấu hình webhook URLs
- Xem và chỉnh sửa dữ liệu
- Phân quyền người dùng

### 3. ReDoc (Tài liệu API)
**URL**: http://localhost:8000/api/schema/redoc/

**Tính năng**:
- Tài liệu API chi tiết
- Schema definitions
- Request/Response examples

---

## 📊 CẤU TRÚC DỮ LIỆU

### Database: SQLite (`db.sqlite3`)

#### 1. **Teams** (Nhóm làm việc)
- `name`: Tên team
- `members`: Thành viên team (Many-to-Many với User)
- `webhook_url`: URL webhook cho thông báo

#### 2. **Projects** (Dự án)
- `team`: Team sở hữu dự án
- `name`: Tên dự án
- `description`: Mô tả dự án
- `owner`: Người sở hữu dự án

#### 3. **Tasks** (Công việc)
- `project`: Dự án chứa task
- `title`: Tiêu đề task
- `description`: Mô tả chi tiết
- `status`: Trạng thái (todo, in_progress, done)
- `assignees`: Người được giao (Many-to-Many với User)
- `estimate_minutes`: Ước tính thời gian (phút)
- `due_date`: Ngày hết hạn
- `tags`: Tags phân loại (Many-to-Many với Tag)

#### 4. **Subtasks** (Công việc con)
- `task`: Task cha
- `title`: Tiêu đề subtask
- `status`: Trạng thái

#### 5. **Time Entries** (Bản ghi thời gian)
- `task`: Task được theo dõi
- `user`: Người thực hiện
- `minutes`: Số phút làm việc
- `is_pomodoro`: Có phải Pomodoro không

#### 6. **Tags** (Nhãn phân loại)
- `name`: Tên tag
- `color`: Màu sắc hiển thị

---

## 🔐 XÁC THỰC VÀ PHÂN QUYỀN

### JWT Authentication
```bash
# Đăng nhập
POST /api/auth/login/
{
    "username": "admin",
    "password": "password123"
}

# Response
{
    "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
    "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}

# Sử dụng token
Authorization: Bearer <access_token>
```

### Refresh Token
```bash
POST /api/auth/refresh/
{
    "refresh": "<refresh_token>"
}
```

### Phân quyền
- **Superuser**: Truy cập tất cả dữ liệu
- **Staff**: Truy cập tất cả dữ liệu
- **User thường**: Chỉ xem dữ liệu trong team của mình

---

## 📡 API ENDPOINTS CHÍNH

### 1. **Authentication**
- `POST /api/auth/login/` - Đăng nhập
- `POST /api/auth/refresh/` - Làm mới token
- `POST /api/auth/register/` - Đăng ký (demo)

### 2. **Teams**
- `GET /api/teams/` - Danh sách teams
- `POST /api/teams/` - Tạo team mới
- `GET /api/teams/{id}/` - Chi tiết team
- `PUT /api/teams/{id}/` - Cập nhật team
- `DELETE /api/teams/{id}/` - Xóa team

### 3. **Projects**
- `GET /api/projects/` - Danh sách projects
- `POST /api/projects/` - Tạo project mới
- `GET /api/projects/{id}/` - Chi tiết project
- `PUT /api/projects/{id}/` - Cập nhật project
- `DELETE /api/projects/{id}/` - Xóa project

### 4. **Tasks**
- `GET /api/tasks/` - Danh sách tasks
- `POST /api/tasks/` - Tạo task mới
- `GET /api/tasks/{id}/` - Chi tiết task
- `PUT /api/tasks/{id}/` - Cập nhật task
- `DELETE /api/tasks/{id}/` - Xóa task

### 5. **Subtasks**
- `GET /api/subtasks/` - Danh sách subtasks
- `POST /api/subtasks/` - Tạo subtask mới
- `GET /api/subtasks/{id}/` - Chi tiết subtask
- `PUT /api/subtasks/{id}/` - Cập nhật subtask
- `DELETE /api/subtasks/{id}/` - Xóa subtask

### 6. **Time Entries**
- `GET /api/time-entries/` - Danh sách time entries
- `POST /api/time-entries/` - Tạo time entry mới
- `GET /api/time-entries/{id}/` - Chi tiết time entry
- `PUT /api/time-entries/{id}/` - Cập nhật time entry
- `DELETE /api/time-entries/{id}/` - Xóa time entry

### 7. **Tags**
- `GET /api/tags/` - Danh sách tags
- `POST /api/tags/` - Tạo tag mới
- `GET /api/tags/{id}/` - Chi tiết tag
- `PUT /api/tags/{id}/` - Cập nhật tag
- `DELETE /api/tags/{id}/` - Xóa tag

### 8. **Analytics**
- `GET /api/analytics/summary/` - Tổng quan thống kê
- `GET /api/analytics/burndown/` - Biểu đồ burndown

### 9. **Calendar**
- `GET /api/calendar/ics/` - ICS calendar feed

---

## 🔔 TÍNH NĂNG WEBHOOK

### Cấu hình Webhook
1. Truy cập Django Admin: http://localhost:8000/admin/
2. Vào **Teams** → Chọn team
3. Nhập **Webhook URL**:
   - **Slack**: `https://hooks.slack.com/services/...`
   - **Discord**: `https://discord.com/api/webhooks/...`
   - **Teams**: `https://outlook.office.com/webhook/...`

### Hành vi Webhook
- **Tạo Task mới**: `✨ New task: *<title>* in project *<project>*`
- **Hoàn thành Task**: `✅ Completed: *<title>* in project *<project>*`

---

## 📅 TÍNH NĂNG CALENDAR (ICS)

### Truy cập Calendar
```
GET /api/calendar/ics/?user=<user_id>&days=60
```

### Cách sử dụng với Google Calendar
1. Lấy URL: `http://localhost:8000/api/calendar/ics/?user=2`
2. Google Calendar → **Other calendars** → **From URL**
3. Dán URL → **Add calendar**

### Cách sử dụng với Outlook
1. Lấy URL: `http://localhost:8000/api/calendar/ics/?user=2`
2. Outlook → **Add calendar** → **From web**
3. Dán URL → **Import**

---

## 📊 ANALYTICS VÀ BÁO CÁO

### 1. Summary Analytics
```
GET /api/analytics/summary/?from=2024-01-01&to=2024-12-31&project=1&user=2&tag=1
```

**Tham số**:
- `from`: Ngày bắt đầu (YYYY-MM-DD)
- `to`: Ngày kết thúc (YYYY-MM-DD)
- `project`: ID project (optional)
- `user`: ID user (optional)
- `tag`: ID tag (optional)

### 2. Burndown Chart
```
GET /api/analytics/burndown/?project=1&days=14
```

**Tham số**:
- `project`: ID project
- `days`: Số ngày hiển thị (mặc định 14)

---

## 🛠️ QUẢN LÝ DATABASE

### Truy cập SQLite trực tiếp
```bash
# Xem tất cả tables
sqlite3 db.sqlite3 ".tables"

# Xem dữ liệu users
sqlite3 db.sqlite3 "SELECT * FROM auth_user;"

# Xem dữ liệu tasks
sqlite3 db.sqlite3 "SELECT id, title, status FROM tracker_task;"

# Xem dữ liệu teams
sqlite3 db.sqlite3 "SELECT * FROM tracker_team;"
```

### Backup Database
```bash
# Tạo backup
cp db.sqlite3 backup_$(date +%Y%m%d_%H%M%S).sqlite3

# Restore từ backup
cp backup_20241216_143000.sqlite3 db.sqlite3
```

---

## 🧪 TESTING VỚI POSTMAN

### Import Collection
1. Mở Postman
2. Import file `postman_collection.json`
3. Chạy các requests theo thứ tự:
   - Login → Lấy token
   - List Projects → Xem dự án
   - Create Task → Tạo task mới
   - Complete Task → Hoàn thành task
   - Analytics → Xem thống kê
   - ICS Calendar → Xem lịch

---

## 🐛 TROUBLESHOOTING

### Lỗi thường gặp

#### 1. Docker không chạy được
```bash
# Kiểm tra Docker daemon
docker --version
docker ps

# Khởi động Docker Desktop
open -a Docker
```

#### 2. Port 8000 đã được sử dụng
```bash
# Tìm process sử dụng port 8000
lsof -i :8000

# Kill process
kill -9 <PID>
```

#### 3. Database bị lỗi
```bash
# Xóa database và tạo lại
rm db.sqlite3
docker compose exec api python manage.py migrate
docker compose exec api python manage.py createsuperuser
```

#### 4. Lỗi JWT token
- Kiểm tra token có hết hạn không
- Đăng nhập lại để lấy token mới
- Kiểm tra format: `Bearer <token>`

---

## 📞 HỖ TRỢ

### Thông tin dự án
- **Framework**: Django 5.0.7 + Django REST Framework
- **Database**: SQLite3
- **Authentication**: JWT (Simple JWT)
- **Documentation**: Swagger UI + ReDoc
- **Container**: Docker + Docker Compose

### Liên hệ
- **Team**: Phuc, Khoa, Tai, Thanh Tam
- **Repository**: [GitHub URL]
- **Documentation**: [API Docs URL]

---

## 📝 CHANGELOG

### Version 1.1.0
- ✅ Thêm tính năng Team Webhook
- ✅ Thêm ICS Calendar feed
- ✅ Cải thiện Analytics
- ✅ Thêm Time Tracking
- ✅ Cải thiện UI/UX

### Version 1.0.0
- ✅ Cơ bản CRUD cho Teams, Projects, Tasks
- ✅ JWT Authentication
- ✅ Django Admin
- ✅ Swagger Documentation

---

**🎉 Chúc bạn sử dụng Project Tracking API hiệu quả!**
