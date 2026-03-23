# BI System - Real-time Website Analytics Pipeline

## 1. Mục tiêu dự án

Trong dự án này, mình xây dựng một pipeline phân tích hành vi người dùng theo thời gian thực trên Google Cloud, từ lúc phát sinh log ở ứng dụng local đến lúc hiển thị dashboard và huấn luyện mô hình dự đoán mua hàng.

Mục tiêu chính:

- Thu thập log hành vi người dùng theo thời gian thực.
- Tự động enrich dữ liệu bằng điểm cảm xúc từ phản hồi text.
- Lưu dữ liệu vào BigQuery để phân tích và trực quan hóa.
- Huấn luyện mô hình ML (BigQuery ML) để dự đoán khả năng purchase.

## 2. Kiến trúc hệ thống

Luồng xử lý end-to-end:

1. Ứng dụng local tạo event hành vi người dùng.
2. Event được publish lên Pub/Sub topic.
3. Cloud Function nhận message từ Pub/Sub.
4. Nếu có feedback text, Cloud Function gọi Natural Language API để lấy sentiment score.
5. Cloud Function ghi dữ liệu chuẩn hóa vào BigQuery table.
6. Dữ liệu BigQuery được dùng cho:
	- Dashboard trên Looker Studio.
	- Huấn luyện mô hình dự đoán purchase bằng BigQuery ML.

## 3. Những gì mình đã triển khai

### 3.1 Simulator phát sinh log local

File: `simulator/simulator.py`

- Viết script mô phỏng traffic website liên tục (1 event/giây).
- Sinh các trường dữ liệu chính: `timestamp`, `user_id`, `action`, `page`, `response_time_ms`, `feedback`.
- Tạo ngẫu nhiên feedback text (xác suất 30%) để phục vụ sentiment analysis.
- Publish payload JSON lên Pub/Sub topic.

### 3.2 Cloud Function xử lý dữ liệu real-time

File: `cloud-function/main.py`

- Nhận CloudEvent từ Pub/Sub (Gen 2 style payload).
- Decode base64 và parse JSON message.
- Gọi Google Cloud Natural Language API để tính `sentiment_score` khi có `feedback`.
- Chuẩn hóa bản ghi và insert vào BigQuery table `analytics_ds.website_logs`.
- Có xử lý lỗi ở các bước decode, gọi API, và insert BigQuery.

### 3.3 Mô hình dự đoán purchase bằng BigQuery ML

File: `model.sql`

- Tạo model logistic regression `purchase_prediction`.
- Label: `is_purchase` (suy ra từ `action='purchase'`).
- Feature đầu vào: `sentiment_score`, `response_time_ms`.
- Chỉ lấy các bản ghi có sentiment hợp lệ (`sentiment_score IS NOT NULL`).

### 3.4 Tầng báo cáo BI

- Dùng BigQuery table làm nguồn dữ liệu cho Looker Studio dashboard.
- Dashboard giúp theo dõi xu hướng hành vi và tín hiệu mua hàng theo thời gian.

## 4. Cấu trúc thư mục

```text
.
|-- model.sql
|-- README.md
|-- cloud-function/
|   |-- main.py
|   `-- requirements.txt
|-- simulator/
|   |-- simulator.py
|   `-- requirements.txt
`-- docs/
```

## 5. Công nghệ sử dụng

- Python
- Google Cloud Pub/Sub
- Google Cloud Functions (Functions Framework)
- Google Cloud Natural Language API
- BigQuery
- BigQuery ML (Logistic Regression)
- Looker Studio

## 6. Cách chạy demo

### 6.1 Chạy simulator local

```bash
cd simulator
pip install -r requirements.txt
python simulator.py
```

Lưu ý:

- Cần cấu hình Google Cloud credentials cho môi trường local.
- Cần cập nhật `PROJECT_ID` và `TOPIC_ID` trong `simulator.py` đúng với tài nguyên GCP của bạn.

### 6.2 Deploy Cloud Function

```bash
cd cloud-function
pip install -r requirements.txt
```

Sau đó deploy function theo trigger Pub/Sub topic của bạn.

Lưu ý:

- Cần cập nhật `table_id` trong `cloud-function/main.py` thành đúng `<project_id>.analytics_ds.website_logs`.
- Service Account của Cloud Function phải có quyền gọi Natural Language API và ghi BigQuery.

### 6.3 Huấn luyện model trong BigQuery

- Chạy file `model.sql` trong BigQuery SQL Workspace.
- Cập nhật project/dataset cho đúng môi trường trước khi chạy.

## 7. Kết quả đầu ra

Sau khi pipeline chạy ổn định, hệ thống có thể:

- Thu thập và lưu log hành vi theo thời gian thực.
- Bổ sung điểm cảm xúc tự động từ dữ liệu feedback.
- Cung cấp dữ liệu sạch cho dashboard BI.
- Tạo mô hình dự đoán hành vi mua hàng để hỗ trợ phân tích và ra quyết định.

## 8. Hướng mở rộng

- Bổ sung feature cho mô hình: `page`, `action`, time features, session features.
- Theo dõi drift dữ liệu và retrain model định kỳ.
- Thiết lập monitoring/alert cho pipeline (Pub/Sub backlog, function errors, BigQuery insert errors).
- Chuẩn hóa CI/CD cho deploy function và cập nhật SQL model.