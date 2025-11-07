# API Lịch Sử Phát Nhạc - Deezer Integration

## Base URL
```
http://localhost:5030/api
```

## Authentication
Tất cả endpoint yêu cầu JWT token, có thể gửi qua:
- **Header**: `Authorization: Bearer {token}`
- **Header**: `token: {token}`
- **Query param**: `?token={token}`

---

## 🎵 DEEZER MUSIC API (NO AUTH REQUIRED)

### 1. Tìm Kiếm Bài Hát
**GET** `/deezer/search/tracks?q={query}&limit=10&offset=0`

**Response:**
```json
{
  "code": 200,
  "message": "Success",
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

### 2. Phát Bài Hát & Tự Động Lưu Lịch Sử ⭐ (CẦN AUTH)

**POST** `/deezer/tracks/{track_id}/play?play_duration_seconds=180`

**Response (200):**
```json
{
  "code": 200,
  "message": "Track played and saved to history",
  "data": {
    "id": "82715364",
    "title": "Skyfall",
    "artist": "Adele",
    "album": "Skyfall",
    "duration": 286,
    "rank": 967275,
    "preview_url": "https://...",
    "cover_url": "https://...",
    "release_date": "2012-10-04"
  }
}
```

**✨ Endpoint này TỰ ĐỘNG:**
- Lấy thông tin bài hát từ Deezer (không cần auth với Deezer)
- Lưu vào lịch sử của user
- Trả về thông tin chi tiết bài hát

---

### 3. Lấy Chi Tiết Bài Hát
**GET** `/deezer/tracks/{track_id}`

---

### 4. Tìm Nghệ Sĩ
**GET** `/deezer/search/artists?q={query}&limit=10`

---

### 5. Lấy Top Tracks Của Nghệ Sĩ
**GET** `/deezer/artists/{artist_id}/top?limit=10`

---

### 6. Lấy Bảng Xếp Hạng
**GET** `/deezer/chart?limit=10`

**Response:**
```json
{
  "code": 200,
  "data": {
    "top_tracks": [...],
    "top_artists": [...]
  }
}
```

---

## 📝 LISTENING HISTORY API (CẦN AUTH)

### 7. Thêm Bài Hát Vào Lịch Sử (Manual)

**POST** `/history`

### Request Body
```json
{
  "track_id": "string",
  "track_name": "string",
  "artist_name": "string",
  "album": "string",
  "duration_ms": 180000,
  "play_duration_seconds": 150
}
```

### Response (201)
```json
{
  "code": 201,
  "message": "Listening history added successfully",
  "data": {
    "id": 1,
    "user_id": 1,
    "track_id": "3n3Ppam7vgaVa1iaRUc9Lp",
    "track_name": "Mr. Brightside",
    "artist_name": "The Killers",
    "album": "Hot Fuss",
    "duration_ms": 180000,
    "listened_at": "2025-11-02T10:30:00",
    "play_duration_seconds": 150
  }
}
```

---

## 8. Lấy Lịch Sử Phát

**GET** `/history?limit=20&offset=0&track_id=optional`

### Query Parameters
- `limit` (int): Số bản ghi mỗi trang (default: 20)
- `offset` (int): Vị trí bắt đầu (default: 0)
- `track_id` (string): Lọc theo track_id (optional)

### Response (200)
```json
{
  "code": 200,
  "message": "Success",
  "data": {
    "items": [
      {
        "id": 1,
        "track_id": "3n3Ppam7vgaVa1iaRUc9Lp",
        "track_name": "Mr. Brightside",
        "artist_name": "The Killers",
        "album": "Hot Fuss",
        "duration_ms": 180000,
        "listened_at": "2025-11-02T10:30:00",
        "play_duration_seconds": 150
      }
    ],
    "total": 100,
    "limit": 20,
    "offset": 0
  }
}
```

---

## 9. Thống Kê Lịch Sử

**GET** `/history/stats`

### Response (200)
```json
{
  "code": 200,
  "message": "Success",
  "data": {
    "total_plays": 150,
    "unique_tracks": 45,
    "top_tracks": [
      {
        "track_id": "3n3Ppam7vgaVa1iaRUc9Lp",
        "track_name": "Mr. Brightside",
        "artist_name": "The Killers",
        "play_count": 25
      }
    ],
    "top_artists": [
      {
        "artist_name": "The Killers",
        "play_count": 50
      }
    ]
  }
}
```

---

## Code Example (React + Axios)

```typescript
import axios from 'axios';

const API_URL = 'http://localhost:5030/api';
const token = localStorage.getItem('token');

// ⭐ Tìm kiếm bài hát (NO AUTH)
const searchTracks = async (query: string, limit = 10) => {
  const response = await axios.get(`${API_URL}/deezer/search/tracks`, {
    params: { q: query, limit }
  });
  return response.data;
};

// ⭐ Phát bài hát & lưu lịch sử (KHUYẾN NGHỊ - CẦN AUTH)
const playTrack = async (trackId: string, playDuration: number = 0) => {
  const response = await axios.post(
    `${API_URL}/deezer/tracks/${trackId}/play`,
    null,
    {
      params: { play_duration_seconds: playDuration },
      headers: { Authorization: `Bearer ${token}` }
    }
  );
  return response.data;
};

// Lấy chi tiết bài hát (NO AUTH)
const getTrack = async (trackId: string) => {
  const response = await axios.get(`${API_URL}/deezer/tracks/${trackId}`);
  return response.data;
};

// Lấy bảng xếp hạng (NO AUTH)
const getChart = async (limit = 10) => {
  const response = await axios.get(`${API_URL}/deezer/chart`, {
    params: { limit }
  });
  return response.data;
};

// Manual: Thêm bài hát vào lịch sử (CẦN AUTH)
const addToHistory = async (trackData: any) => {
  const response = await axios.post(`${API_URL}/history`, trackData, {
    headers: { Authorization: `Bearer ${token}` }
  });
  return response.data;
};

// Lấy lịch sử (CẦN AUTH)
const getHistory = async (limit = 20, offset = 0) => {
  const response = await axios.get(`${API_URL}/history`, {
    params: { limit, offset },
    headers: { Authorization: `Bearer ${token}` }
  });
  return response.data;
};

// Lấy thống kê (CẦN AUTH)
const getStats = async () => {
  const response = await axios.get(`${API_URL}/history/stats`, {
    headers: { Authorization: `Bearer ${token}` }
  });
  return response.data;
};
```

---

## 🎯 Lợi Ích Của Deezer

✅ **KHÔNG CẦN authentication** cho search, get track, chart
✅ **Đơn giản hơn Spotify** - không cần Client ID/Secret
✅ **API công khai miễn phí** 
✅ **Preview URL** - có sẵn link nghe 30s
✅ **Cover images** - ảnh bìa album chất lượng cao

---

## ⚠️ Lưu Ý

- Deezer `duration` tính bằng **giây** (Spotify dùng ms)
- Deezer `track_id` là **số nguyên dạng string**
- Rate limit: ~50 requests/5s
- Preview chỉ 30 giây

---

## Error Responses

### 401 Unauthorized
```json
{
  "detail": "Could not validate credentials"
}
```

### 422 Validation Error
```json
{
  "detail": [
    {
      "loc": ["body", "track_id"],
      "msg": "field required",
      "type": "value_error.missing"
    }
  ]
}
```
