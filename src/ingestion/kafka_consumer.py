import json
import logging
import asyncio
from confluent_kafka import Consumer, KafkaError
from config.settings import settings
from src.ingestion.email_ingestor import EmailIngestor
from src.models.registry import registry
from src.alert.quarantine import QuarantineManager
from src.recovery.incident_response import IncidentResponder

logger = logging.getLogger(__name__)

from src.scoring.engine import scoring_engine
from src.db.session import async_session

class PhishingKafkaConsumer:
    def __init__(self, topic: str = "raw_emails"):
        self.topic = topic
        
        self.consumer = Consumer({
            'bootstrap.servers': settings.kafka_bootstrap_servers,
            'group.id': 'phishing_detection_group',
            'auto.offset.reset': 'earliest'
        })
        
        self.ingestor = EmailIngestor()

    async def start(self):
        self.consumer.subscribe([self.topic])
        logger.info(f"Started Kafka consumer listening to topic: {self.topic}")
        
        try:
            while True:
                # Use a loop to handle poll in an async-friendly way
                msg = await asyncio.to_thread(self.consumer.poll, 1.0)
                
                if msg is None:
                    continue
                    
                if msg.error():
                    if msg.error().code() == KafkaError._PARTITION_EOF:
                        continue
                    else:
                        logger.error(f"Kafka error: {msg.error()}")
                        break

                await self._process_message(msg)
                
        except KeyboardInterrupt:
            logger.info("Kafka consumer stopped by user.")
        finally:
            self.consumer.close()
            
    async def _process_message(self, msg):
        async with async_session() as db:
            try:
                payload_str = msg.value().decode('utf-8')
                payload_data = json.loads(payload_str)
                raw_mime = payload_data.get('raw_mime', '')
                
                # 1. Parse MIME
                email_payload = self.ingestor.parse_mime(raw_mime)
                
                # 2. Analyze and Log via Scoring Engine
                res = await scoring_engine.analyze_and_log(email_payload, db)
                
                logger.info(f"Processed email {email_payload.message_id} | Verdict: {res['verdict'].value} | Score: {res['threat_score']:.1f}")
                
            except Exception as e:
                logger.error(f"Failed to process message from Kafka: {str(e)}")

if __name__ == "__main__":
    consumer = PhishingKafkaConsumer()
    asyncio.run(consumer.start())
