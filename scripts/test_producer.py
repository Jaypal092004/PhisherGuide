import sys
import os
import json
import uuid
from confluent_kafka import Producer
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import settings

def delivery_report(err, msg):
    if err is not None:
        print(f"Message delivery failed: {err}")
    else:
        print(f"Message delivered to {msg.topic()} [{msg.partition()}]")

def send_test_email(topic: str = "raw_emails"):
    producer = Producer({
        'bootstrap.servers': settings.kafka_bootstrap_servers
    })
    
    # Create a realistic MIME-like string
    raw_mime = """From: security@paypal-verification.com
To: employee@company.com
Subject: URGENT: Your account has been suspended
Message-ID: <{msg_id}@paypal.com>
Content-Type: text/plain; charset="utf-8"

Dear customer, 
Your account has been temporarily suspended due to unauthorized activity. 
Please verify your identity immediately to restore access. 
Go to http://paypal-update-account.com/login-verify-now
""".format(msg_id=str(uuid.uuid4()))

    payload = {
        "raw_mime": raw_mime
    }

    producer.produce(
        topic, 
        key=str(uuid.uuid4()), 
        value=json.dumps(payload), 
        callback=delivery_report
    )

    print(f"Sent test email to Kafka topic '{topic}'")
    producer.flush()

if __name__ == "__main__":
    # Wait a bit for Kafka to be ready if called immediately
    try:
        send_test_email()
    except Exception as e:
        print(f"Error: {e}")
