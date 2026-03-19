import base64
import json
from google.cloud import language_v1
from google.cloud import bigquery
import functions_framework

# Khởi tạo các Client bên ngoài hàm để tối ưu hiệu suất
client_ai = language_v1.LanguageServiceClient()
client_bq = bigquery.Client()

@functions_framework.cloud_event
def process_log(cloud_event):
    # 1. Lấy dữ liệu từ Cloud Event (đã được giải mã một phần bởi framework)
    # Ở Gen 2, dữ liệu nằm trong cloud_event.data["message"]["data"]
    try:
        data_payload = cloud_event.data["message"]["data"]
        pubsub_message = base64.b64decode(data_payload).decode("utf-8")
        data = json.loads(pubsub_message)
    except Exception as e:
        print(f"Lỗi khi giải mã tin nhắn: {e}")
        return

    sentiment_score = 0.0
    
    # 2. Phân tích cảm xúc nếu có feedback [cite: 31, 32]
    if data.get("feedback"):
        try:
            document = language_v1.Document(
                content=data["feedback"], 
                type_=language_v1.Document.Type.PLAIN_TEXT
            )
            sentiment = client_ai.analyze_sentiment(request={'document': document}).document_sentiment
            sentiment_score = sentiment.score 
        except Exception as e:
            print(f"Lỗi gọi Natural Language API: {e}")
    
    table_id = "project_id.analytics_ds.website_logs"
    
    rows_to_insert = [{
        "timestamp": data.get("timestamp"),
        "user_id": data.get("user_id"),
        "action": data.get("action"),
        "page": data.get("page"),
        "response_time_ms": data.get("response_time_ms"),
        "feedback": data.get("feedback"),
        "sentiment_score": sentiment_score
    }]
    
    errors = client_bq.insert_rows_json(table_id, rows_to_insert)
    if errors:
        print(f"Lỗi khi chèn dữ liệu BigQuery: {errors}")
    else:
        print(f"Đã lưu thành công log của user: {data.get('user_id')}")