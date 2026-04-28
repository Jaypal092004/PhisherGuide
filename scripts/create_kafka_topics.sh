#!/bin/bash

# Create raw emails ingestion topic
docker exec -it docker-kafka-1 kafka-topics --create \
  --bootstrap-server localhost:9092 \
  --replication-factor 1 \
  --partitions 3 \
  --topic raw_emails

# Create alerts topic for SIEM
docker exec -it docker-kafka-1 kafka-topics --create \
  --bootstrap-server localhost:9092 \
  --replication-factor 1 \
  --partitions 1 \
  --topic phishing_alerts

echo "Kafka topics created successfully."
