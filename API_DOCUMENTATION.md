# 🎵 Music App API Documentation

**Base URL:** `http://localhost:5030/api`

---

## 🔐 Authentication

Tất cả endpoint có đánh dấu 🔒 yêu cầu JWT token:

```bash
# Header
Authorization: Bearer {token}

# Hoặc
token: {token}

# Hoặc query param
?token={token}
```

---

## 📋 Table of Contents

1. [Authentication APIs](#authentication-apis)
2. [Deezer Music APIs](#deezer-music-apis)
3. [Listening History APIs](#listening-history-apis)

---

## 1️⃣ Authentication APIs

### 1.1. Đăng Ký
```
POST /auth/register
```

**Request:**
```json
{
  "username": "user123",
  "email": "user@example.com",
  "password": "password123",
  "full_name": "John Doe"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGc...",
  "token_type": "bearer",
  "expires_in": 604800,
  "user": {
    "id": 1,
    "username": "user123",
    "email": "user@example.com",
    "full_name": "John Doe"
  }
}
```

---

### 1.2. Đăng Nhập
```
POST /auth/login
```

**Request:**
```json
{
  "username": "user123",
  "password": "password123"
}
```

**Response:** Giống như đăng ký

---

### 1.3. Lấy Thông Tin User 🔒
```
GET /auth/me
```

**Response:**
```json
{
  "id": 1,
  "username": "user123",
  "email": "user@example.com",
  "full_name": "John Doe",
  "is_active": true
}
```

---

### 1.4. Cập Nhật User 🔒
```
PUT /auth/me
```

**Request:**
```json
{
  "full_name": "John Updated",
  "phone": "0123456789",
  "address": "123 Street"
}
```

---

## 2️⃣ Deezer Music APIs

### 2.1. Tìm Bài Hát
```
GET /deezer/search/tracks?q={query}&limit=10&offset=0
```

**Example:**
```bash
GET /deezer/search/tracks?q=adele&limit=3
```

**Response:**
```json
{
  "code": 200,
  "data": {
    "tracks": [
      {
        "id": "82715364",
        "title": "Skyfall",
        "artist": "Adele",
        "artist_id": "75798",
        "album": "Skyfall",
        "duration": 286,
        "preview_url": "https://...",
        "cover_url": "https://...",
        "link": "https://www.deezer.com/track/82715364"
      }
    ],
    "total": 151
  }
}
```

---

### 2.2. Chi Tiết Bài Hát
```
GET /deezer/tracks/{track_id}
```

**Example:**
```bash
GET /deezer/tracks/82715364
```

**Response:**
```json
{
  "code": 200,
  "data": {
    "id": "82715364",
    "title": "Skyfall",
    "artist": "Adele",
    "album": "Skyfall",
    "duration": 286,
    "rank": 967275,
    "preview_url": "https://...",
    "cover_url": "https://...",
    "cover_xl": "https://...",
    "release_date": "2012-10-04"
  }
}
```

---

### 2.3. Phát Bài Hát + Lưu History 🔒 ⭐
```
POST /deezer/tracks/{track_id}/play?play_duration_seconds=180
```

**Tự động:**
- Lấy info từ Deezer
- Lưu vào listening history
- Trả về chi tiết bài hát

**Response:** Giống như 2.2

---

### 2.4. Tìm Nghệ Sĩ
```
GET /deezer/search/artists?q={query}&limit=10
```

**Response:**
```json
{
  "code": 200,
  "data": {
    "artists": [
      {
        "id": "75798",
        "name": "Adele",
        "picture_url": "https://...",
        "nb_album": 7,
        "nb_fan": 12500000,
        "link": "https://www.deezer.com/artist/75798"
      }
    ],
    "total": 50
  }
}
```

---

### 2.5. Chi Tiết Nghệ Sĩ
```
GET /deezer/artists/{artist_id}
```

---

### 2.6. Top Bài Hát Của Nghệ Sĩ
```
GET /deezer/artists/{artist_id}/top?limit=10
```

**Response:**
```json
{
  "code": 200,
  "data": {
    "tracks": [
      {
        "id": "82715364",
        "title": "Skyfall",
        "artist": "Adele",
        "album": "Skyfall",
        "duration": 286,
        "rank": 967275,
        "preview_url": "https://...",
        "cover_url": "https://..."
      }
    ],
    "total": 10
  }
}
```

---

### 2.7. Bảng Xếp Hạng
```
GET /deezer/chart?limit=10
```

**Response:**
```json
{
  "code": 200,
  "data": {
    "top_tracks": [
      {
        "id": "1733710517",
        "title": "Heroes Tonight",
        "artist": "Janji",
        "album": "Heroes Tonight",
        "duration": 208,
        "rank": 565438,
        "preview_url": "https://...",
        "cover_url": "https://..."
      }
    ],
    "top_artists": [
      {
        "id": "1191615",
        "name": "Jul",
        "picture_url": "https://...",
        "nb_fan": 0
      }
    ]
  }
}
```

---

## 3️⃣ Listening History APIs 🔒

### 3.1. Thêm Vào Lịch Sử (Manual)
```
POST /history
```

**Request:**
```json
{
  "track_id": "82715364",
  "track_name": "Skyfall",
  "artist_name": "Adele",
  "album": "Skyfall",
  "duration_ms": 286000,
  "play_duration_seconds": 180
}
```

**Response:**
```json
{
  "id": 1,
  "user_id": 1,
  "track_id": "82715364",
  "track_name": "Skyfall",
  "artist_name": "Adele",
  "album": "Skyfall",
  "duration_ms": 286000,
  "listened_at": "2025-11-02T15:18:28.611029",
  "play_duration_seconds": 180
}
```

---

### 3.2. Lấy Lịch Sử
```
GET /history?limit=20&offset=0&track_id={optional}
```

**Query Params:**
- `limit` (int): Số bản ghi (default: 20)
- `offset` (int): Vị trí bắt đầu (default: 0)
- `track_id` (string): Lọc theo track (optional)

**Response:**
```json
{
  "history": [
    {
      "id": 6,
      "track_id": "82715364",
      "track_name": "Skyfall",
      "artist_name": "Adele",
      "album": "Skyfall",
      "duration_ms": 286000,
      "listened_at": "2025-11-02T15:18:28.611029",
      "play_duration_seconds": 180
    }
  ],
  "total": 100,
  "limit": 20,
  "offset": 0
}
```

---

### 3.3. Thống Kê
```
GET /history/stats
```

**Response:**
```json
{
  "total_plays": 150,
  "unique_tracks": 45,
  "top_tracks": [
    {
      "track_id": "82715364",
      "track_name": "Skyfall",
      "artist_name": "Adele",
      "play_count": 25
    }
  ],
  "top_artists": [
    {
      "artist_name": "Adele",
      "play_count": 50
    }
  ]
}
```

---

## 💻 Code Examples

### React + Axios

```typescript
import axios from 'axios';

const API_URL = 'http://localhost:5030/api';
const token = localStorage.getItem('token');

// 1. Đăng nhập
const login = async (username: string, password: string) => {
  const { data } = await axios.post(`${API_URL}/auth/login`, {
    username,
    password
  });
  localStorage.setItem('token', data.access_token);
  return data;
};

// 2. Tìm bài hát (NO AUTH)
const searchTracks = async (query: string) => {
  const { data } = await axios.get(`${API_URL}/deezer/search/tracks`, {
    params: { q: query, limit: 20 }
  });
  return data.data.tracks;
};

// 3. Phát bài + Lưu history (AUTH)
const playTrack = async (trackId: string, duration: number) => {
  const { data } = await axios.post(
    `${API_URL}/deezer/tracks/${trackId}/play`,
    null,
    {
      params: { play_duration_seconds: duration },
      headers: { Authorization: `Bearer ${token}` }
    }
  );
  return data.data;
};

// 4. Lấy lịch sử (AUTH)
const getHistory = async (limit = 20, offset = 0) => {
  const { data } = await axios.get(`${API_URL}/history`, {
    params: { limit, offset },
    headers: { Authorization: `Bearer ${token}` }
  });
  return data.history;
};

// 5. Lấy bảng xếp hạng (NO AUTH)
const getChart = async () => {
  const { data } = await axios.get(`${API_URL}/deezer/chart`, {
    params: { limit: 10 }
  });
  return data.data;
};

// 6. Thống kê (AUTH)
const getStats = async () => {
  const { data } = await axios.get(`${API_URL}/history/stats`, {
    headers: { Authorization: `Bearer ${token}` }
  });
  return data;
};
```

---

## 🚀 Quick Start

### 1. Đăng ký & Login
```bash
# Đăng ký
curl -X POST "http://localhost:5030/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "email": "test@example.com",
    "password": "password123",
    "full_name": "Test User"
  }'

# Lưu token từ response
TOKEN="eyJhbGc..."
```

### 2. Tìm bài hát
```bash
curl "http://localhost:5030/api/deezer/search/tracks?q=adele&limit=5"
```

### 3. Phát bài hát
```bash
curl -X POST "http://localhost:5030/api/deezer/tracks/82715364/play?play_duration_seconds=180" \
  -H "Authorization: Bearer $TOKEN"
```

### 4. Xem lịch sử
```bash
curl "http://localhost:5030/api/history?limit=10" \
  -H "Authorization: Bearer $TOKEN"
```

### 5. Xem thống kê
```bash
curl "http://localhost:5030/api/history/stats" \
  -H "Authorization: Bearer $TOKEN"
```

### 6. Bảng xếp hạng
```bash
curl "http://localhost:5030/api/deezer/chart?limit=10"
```

---

## 📌 Notes

### Deezer API
- ✅ **Không cần auth** cho search, get track, chart
- ✅ **Preview URL** - Link nghe 30s
- ✅ **Duration** tính bằng **giây** (không phải ms)
- ✅ **Track ID** là số nguyên dạng string

### Authentication
- Token expires sau **7 ngày**
- Token có thể gửi qua: Header, Query param
- Prefix `Bearer` là optional

### Rate Limits
- Deezer: ~50 requests/5s
- Backend: Không giới hạn

---

## 🎯 Workflow Khuyến Nghị

**Cho người dùng:**
1. Login → Nhận token
2. Tìm bài hát → `/deezer/search/tracks`
3. Phát bài hát → `/deezer/tracks/{id}/play` (tự động lưu history)
4. Xem lịch sử → `/history`
5. Xem thống kê → `/history/stats`

**Không cần gọi thủ công:** `POST /history` - Endpoint `/play` đã tự động lưu!

---

## ✅ Status

- **API Status:** ✅ Running
- **Database:** ✅ PostgreSQL Connected
- **Authentication:** ✅ Working
- **Deezer Integration:** ✅ Active
- **Documentation:** ✅ Complete

**Last Updated:** November 2, 2025
