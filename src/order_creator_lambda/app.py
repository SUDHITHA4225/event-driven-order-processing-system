import json
import uuid
import os
import pg8000
import boto3

def lambda_handler(event, context):

    try:
        body = json.loads(event["body"])

        user_id = body.get("user_id")
        product_id = body.get("product_id")
        quantity = body.get("quantity")

        if not user_id or not product_id or not isinstance(quantity, int) or quantity <= 0:
            return {
                "statusCode": 400,
                "body": json.dumps({"error": "Invalid order payload"})
            }

        order_id = str(uuid.uuid4())

        conn = pg8000.connect(
            host=os.environ["DB_HOST"],
            user=os.environ["DB_USER"],
            password=os.environ["DB_PASSWORD"],
            database=os.environ["DB_NAME"],
            port=5432
        )

        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO orders (id,user_id,product_id,quantity,status) VALUES (%s,%s,%s,%s,%s)",
            (order_id, user_id, product_id, quantity, "PENDING")
        )

        conn.commit()

        sqs = boto3.client(
            "sqs",
            endpoint_url=os.environ["AWS_ENDPOINT"],
            region_name="us-east-1"
        )

        queue_url = sqs.get_queue_url(QueueName="OrderProcessingQueue")["QueueUrl"]

        sqs.send_message(
            QueueUrl=queue_url,
            MessageBody=json.dumps({"order_id": order_id})
        )

        return {
            "statusCode": 202,
            "body": json.dumps({"order_id": order_id})
        }

    except Exception as e:
        print(json.dumps({"error": str(e)}))
        return {"statusCode": 500, "body": str(e)}
