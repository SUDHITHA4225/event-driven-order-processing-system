import json
import pg8000
import boto3
import random
import datetime

def log(level, message, **kwargs):
    log_entry = {
        "timestamp": datetime.datetime.utcnow().isoformat(),
        "level": level,
        "message": message
    }
    log_entry.update(kwargs)
    print(json.dumps(log_entry))


def lambda_handler(event, context):

    log("INFO", "OrderProcessor started")

    conn = pg8000.connect(
        host="ecommerce-order-processing-system-db-1",
        database="orders_db",
        user="admin",
        password="admin",
        port=5432
    )

    cursor = conn.cursor()

    sns = boto3.client(
        "sns",
        endpoint_url="http://localstack:4566",
        region_name="us-east-1"
    )

    topic_arn = "arn:aws:sns:us-east-1:000000000000:OrderStatusNotifications"

    for record in event["Records"]:
        body = json.loads(record["body"])
        order_id = body["order_id"]

        log("INFO", "Processing order", order_id=order_id)

        status = random.choice(["CONFIRMED", "FAILED"])

        # Idempotency check
        cursor.execute("SELECT status FROM orders WHERE id=%s", (order_id,))
        result = cursor.fetchone()

        if result and result[0] != "PENDING":
            log("INFO", "Order already processed", order_id=order_id)
            continue

        # Update order status
        cursor.execute(
            "UPDATE orders SET status=%s WHERE id=%s",
            (status, order_id)
        )

        conn.commit()

        log("INFO", "Order status updated",
            order_id=order_id,
            new_status=status)

        # Publish notification
        sns.publish(
            TopicArn=topic_arn,
            Message=json.dumps({
                "order_id": order_id,
                "status": status
            })
        )

        log("INFO", "SNS notification sent",
            order_id=order_id,
            status=status)

    log("INFO", "OrderProcessor completed")

    return {"status": "processed"}