# Gas Monitoring System

🔥 Hệ thống giám sát khí gas thông minh với ML predictions và Telegram alerts.

---

## 🚀 Quick Start (5 phút)

```powershell
# 1. Start Docker services
docker-compose up -d

# 2. Start ML API
python ml_predictor_hybrid.py

# 3. Access dashboards
# Node-RED: http://localhost:1880
# Grafana: http://localhost:3000 (admin/adminpass)
# API: http://localhost:8000
```

✅ **Done!** Hệ thống đã chạy.

---

## 📦 Stack

- **Node-RED** (1880) - Data collection + Flow control
- **InfluxDB 1.8** (8086) - Time-series database
- **Grafana** (3000) - Visualization
- **FastAPI** (8000) - ML predictions (3 LSTM + 1 SVM)
- **Telegram Bot** - Real-time alerts

---

## 🧠 ML Models

### LSTM Regression (3 models)
- **CO prediction**: `lstm_co_model.h5` (20×17 features)
- **Ethanol prediction**: `lstm_eth_model_gen.h5` (20×17 features)
- **Temperature prediction**: `lstm_ht_model.h5` (20×9 features)

### SVM Classification (1 model)
- **Temp/Humidity status**: `svm_ht_model_downsampled_10x.pkl` (10 features)
- **Classes**: NORMAL, WARNING, DANGER
- **Scaler**: `ht_sensor_scaler.pkl`

---

## 🚨 Alert System

| Condition | Level | Action |
|-----------|-------|--------|
| CO > 0.7 OR Temp > 0.8 OR SVM=DANGER | 🚨 **DANGER** | Telegram alert |
| CO > 0.5 OR Ethanol > 0.6 OR SVM=WARNING | ⚠️ **WARNING** | Telegram alert |
| All OK AND SVM=NORMAL | ✅ **NORMAL** | No alert |

---

## 📁 Project Structure

```
gas-dashboard/
├── ml_predictor_hybrid.py       # FastAPI + LSTM + SVM
├── ml_predictor_mocked.py       # FastAPI + LSTM only
├── docker-compose.yml           # Docker services
├── nodered-flow-telegram.json   # Node-RED flow với Telegram
├── grafana-dashboard-direct.json
├── requirements.txt
│
├── lstm_co_model.h5             # LSTM models
├── lstm_eth_model_gen.h5
├── lstm_ht_model.h5
├── svm_ht_model_downsampled_10x.pkl  # SVM model
├── ht_sensor_scaler.pkl         # MinMaxScaler
│
├── SETUP-GUIDE.md               # 📘 Installation + Configuration
├── TROUBLESHOOTING.md           # 🔧 Common issues
├── DEVELOPER.md                 # 💻 Architecture + Development
└── README.md                    # This file
```

---

## 📚 Documentation

**Setup và sử dụng:**
- **[SETUP-GUIDE.md](SETUP-GUIDE.md)** - Hướng dẫn cài đặt đầy đủ (Docker, API, Telegram)
- **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)** - Xử lý lỗi thường gặp

**Cho developers:**
- **[DEVELOPER.md](DEVELOPER.md)** - Kiến trúc hệ thống, models, API endpoints

---

## 🔄 Data Flow

```
Sensors (MQ135, MQ5, R1-R8, Temp, Humidity)
   ↓ (Node-RED every 10s)
InfluxDB (gas_data)
   ↓ (Last 20 timesteps)
ML API (FastAPI)
   ├─ 3 LSTM models → Regression predictions
   └─ 1 SVM model → Classification (NORMAL/WARNING/DANGER)
   ↓
InfluxDB (gas_predictions) + Telegram Alerts
   ↓
Grafana Dashboard
```

---

## 🎯 Features

✅ Hybrid ML: LSTM regression + SVM classification  
✅ Real-time predictions (every 10s)  
✅ Telegram alerts (3-tier: NORMAL/WARNING/DANGER)  
✅ Grafana dashboard (10 panels)  
✅ InfluxDB time-series storage  
✅ Docker containerized  
✅ FastAPI với auto-reload  

---

## 🛠️ Requirements

- **Python**: 3.10+
- **Docker**: Docker Desktop
- **RAM**: 4GB minimum
- **OS**: Windows 10/11

---

## 📱 Telegram Setup (Optional)

```powershell
# 1. Create bot: @BotFather → /newbot
# 2. Get Chat ID: @getidsbot
# 3. Node-RED → Install: node-red-contrib-telegrambot
# 4. Import: nodered-flow-telegram.json
# 5. Configure bot (Token + Chat ID)
# 6. Deploy
```

Chi tiết: [SETUP-GUIDE.md](SETUP-GUIDE.md#-telegram-integration)

---

## 🔍 API Endpoints

```bash
# Health check
GET http://localhost:8000/health

# Models info
GET http://localhost:8000/models

# Predict
POST http://localhost:8000/predict
{
  "MQ135": 250,
  "MQ5": 150
}

# Response
{
  "co": 0.42,
  "ethanol": 0.35,
  "temperature": 0.68,
  "svm_classification": {
    "class": "WARNING",
    "confidence": 0.87
  },
  "alert_level": "WARNING"
}
```

---

## 🆘 Troubleshooting

**Docker không tìm thấy:**
```powershell
# Install: https://www.docker.com/products/docker-desktop/
docker --version
```

**API không start:**
```powershell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python ml_predictor_hybrid.py
```

**Dashboard không hiển thị:**
```powershell
# Wait 3-4 minutes cho data collection
# Check: http://localhost:8086/query?db=gasdb&q=SHOW+MEASUREMENTS
```

Xem thêm: [TROUBLESHOOTING.md](TROUBLESHOOTING.md)

---

## 📊 Development

```powershell
# Local dev với auto-reload
uvicorn ml_predictor_hybrid:app --reload

# Run tests
pytest tests/

# Train models
python train_lstm_co.py
python train_lstm_eth_generator.py
```

Chi tiết: [DEVELOPER.md](DEVELOPER.md)

---

## 📄 License

MIT License

---

✅ **Hệ thống hoạt động ổn định. Giám sát khí gas thông minh!**
   - Xác nhận cấu hình:
     - Host: `influxdb`
     - Port: `8086`
     - Database: `gasdb`
     - Username: `admin`
     - Password: `adminpass`
     - Version: `1.8`
2. Click **Done** → **Deploy** (góc trên phải)
3. Flow sẽ tự động gửi dữ liệu mô phỏng mỗi 5 giây

### Kiểm tra dữ liệu

Bật Debug node để xem payload:
1. Click vào node "Debug payload"
2. Trong properties, set **Output** to **complete msg object**
3. Bật switch bên phải node (chuyển từ xám sang xanh)
4. Click **Deploy**
5. Xem kết quả trong tab **Debug** (bên phải)

---

## 🐍 Sử dụng Python (Thay thế Node-RED)

Nếu bạn muốn dùng Python thay vì Node-RED:

### Cài đặt dependencies

```powershell
pip install requests
```

### Chạy script

```powershell
python send_influx.py
```

Script sẽ gửi dữ liệu mô phỏng mỗi 5 giây. Nhấn `Ctrl+C` để dừng.

---

## 📊 Cấu hình Grafana Dashboard

### Bước 1: Đăng nhập Grafana

1. Mở: http://localhost:3000
2. Login với:
   - Username: `admin`
   - Password: `admin`
3. Đổi mật khẩu khi được yêu cầu

### Bước 2: Thêm Data Source

**Cách 1:** Click **Plugins and data** (sidebar bên trái) → **Data sources**

**Cách 2:** Mở trực tiếp: http://localhost:3000/connections/datasources

1. Click **Add data source** (hoặc **Add new data source**)
2. Chọn **InfluxDB**
3. Cấu hình:

```
Query Language: InfluxQL
URL: http://influxdb:8086
Database: gasdb
User: admin
Password: adminpass
HTTP Method: GET
```

5. Click **Save & Test** → Phải hiển thị "Data source is working"

### Bước 3: Tạo Dashboard

#### 3.1 Tạo Dashboard mới

1. Click ➕ **Create** → **Dashboard**
2. Click **Add new panel**

#### 3.2 Panel 1: Time Series Graph (MQ135 & MQ5)

**Query Configuration:**
```
FROM: gas_data
SELECT: field(MQ135) mean()
WHERE: 
GROUP BY: time($__interval) fill(null)
ALIAS BY: MQ135

+ Add Query (click dấu + bên dưới query)

FROM: gas_data
SELECT: field(MQ5) mean()
WHERE:
GROUP BY: time($__interval) fill(null)
ALIAS BY: MQ5
```

**Panel Settings:**
- Panel Title: `Gas Sensor Readings`
- Visualization: `Time series`
- Graph styles: Lines

**Field overrides (tùy chọn):**
- MQ135: Color → Green
- MQ5: Color → Blue

Nhấn **Apply** để lưu panel.

#### 3.3 Panel 2: Gauge - MQ135 (Độ nguy hiểm)

1. Click **Add panel** → **Add new panel**
2. Query:

```
FROM: gas_data
SELECT: field(MQ135) mean()
WHERE:
GROUP BY: 
```

3. Visualization: **Gauge**
4. Settings:
   - Title: `MQ135 Level`
   - Min: 0
   - Max: 600
   
5. **Thresholds** (ngưỡng cảnh báo):
   - Base (green): 0
   - Yellow: 200
   - Orange: 350
   - Red: 450

6. **Apply**

#### 3.4 Panel 3: Gauge - MQ5

Tương tự Panel 2, nhưng:
- Query: field(MQ5)
- Title: `MQ5 Level`
- Max: 400
- Thresholds:
  - Green: 0
  - Yellow: 150
  - Orange: 250
  - Red: 320

#### 3.5 Panel 4: Stat - Latest Values

1. Add panel → Visualization: **Stat**
2. Query: Giống Panel 1 (cả MQ135 và MQ5)
3. Title: `Current Readings`
4. Value options:
   - Calculation: Last (not null)
   - Show: All values

**Apply** và lưu dashboard: Click 💾 **Save dashboard** (góc trên phải)

---

## 🔔 Cấu hình Alert (Cảnh báo)

### Bước 1: Tạo Contact Point (Email/Webhook)

1. Click 🔔 **Alerting** → **Contact points**
2. Click **New contact point**
3. Chọn loại:
   - **Email**: Cần cấu hình SMTP
   - **Webhook**: Gửi POST request tới URL
   - **Telegram/Discord**: Cần bot token

**Ví dụ Webhook:**
```
Name: webhook-alert
Type: Webhook
URL: https://your-webhook-url.com/alert
```

### Bước 2: Tạo Alert Rule

1. Quay lại dashboard → Chọn panel MQ135
2. Click **Edit** (panel title → menu)
3. Tab **Alert** → **Create alert rule from this panel**
4. Cấu hình:

```
Rule name: High MQ135 Alert
Evaluate every: 1m
For: 2m

Condition:
WHEN avg() OF query(A, 1m, now) IS ABOVE 400

Contact point: Chọn contact point đã tạo
```

5. **Save rule and exit**

---

## 🧪 Kiểm tra dữ liệu

### Kiểm tra từ Terminal

```powershell
# Xem tất cả databases
curl.exe -s "http://localhost:8086/query?q=SHOW+DATABASES"

# Xem 10 bản ghi mới nhất
curl.exe -G "http://localhost:8086/query" --data-urlencode "db=gasdb" --data-urlencode "q=SELECT * FROM gas_data ORDER BY time DESC LIMIT 10"

# Xem thống kê
curl.exe -G "http://localhost:8086/query" --data-urlencode "db=gasdb" --data-urlencode "q=SELECT COUNT(*) FROM gas_data"
```

### Xem logs Docker

```powershell
# Xem logs Node-RED
docker logs nodered

# Xem logs InfluxDB
docker logs influxdb

# Xem logs Grafana
docker logs grafana

# Theo dõi logs realtime
docker logs -f nodered
```

---

## 🛠️ Quản lý Docker

### Dừng services

```powershell
docker compose down
```

### Khởi động lại

```powershell
docker compose up -d
```

### Xóa tất cả (bao gồm data)

```powershell
docker compose down -v
```

### Khởi động lại 1 service

```powershell
docker compose restart nodered
```

---

## 🌐 Các URL quan trọng

- **Node-RED**: http://localhost:1880
- **Grafana**: http://localhost:3000
- **InfluxDB API**: http://localhost:8086

---

## 📝 Thông tin đăng nhập

### Grafana
- Username: `admin`
- Password: `admin` (đổi sau lần đầu login)

### InfluxDB
- Database: `gasdb`
- Username: `admin`
- Password: `adminpass`

### Node-RED
- Không có authentication mặc định

---

## 🚨 Xử lý lỗi thường gặp

### Node-RED không ghi được vào InfluxDB

**Nguyên nhân:** Sai cấu hình hostname

**Giải pháp:**
- Hostname phải là `influxdb` (tên service trong docker-compose)
- KHÔNG dùng `localhost` hoặc `127.0.0.1`

### Grafana không thấy dữ liệu

**Kiểm tra:**
1. Đảm bảo Node-RED đang chạy và deploy flow
2. Kiểm tra data trong InfluxDB:
   ```powershell
   curl.exe -G "http://localhost:8086/query" --data-urlencode "db=gasdb" --data-urlencode "q=SELECT COUNT(*) FROM gas_data"
   ```
3. Kiểm tra Time Range trong Grafana (chọn Last 5 minutes)

### Docker container không khởi động

```powershell
# Xem logs để biết lỗi
docker logs <container_name>

# Khởi động lại Docker Desktop
# Restart Docker Desktop từ system tray
```

---

## 🎯 Các bước tiếp theo (Tùy chọn)

1. **Kết nối cảm biến thật:**
   - Thay inject node bằng MQTT hoặc serial input
   - Kết nối với Arduino/ESP32

2. **Deploy lên Raspberry Pi:**
   - Copy `docker-compose.yml`
   - Chạy `docker compose up -d` trên Pi

3. **Bảo mật:**
   - Thêm authentication cho Node-RED
   - Bật HTTPS
   - Thay đổi mật khẩu mặc định

4. **Backup dữ liệu:**
   - Backup folder `influxdb_data/`
   - Export Grafana dashboard

---

## 📚 Tài liệu tham khảo

- [Node-RED Documentation](https://nodered.org/docs/)
- [InfluxDB 1.8 Documentation](https://docs.influxdata.com/influxdb/v1.8/)
- [Grafana Documentation](https://grafana.com/docs/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)

---

## 📞 Support

Nếu gặp vấn đề, hãy kiểm tra:
1. Docker containers đang chạy: `docker ps`
2. Logs của services: `docker logs <service_name>`
3. Kết nối mạng giữa containers

---

**Chúc bạn thành công! 🎉**
