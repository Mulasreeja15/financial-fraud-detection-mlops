"""At-least-once Kafka bridge for a local scoring sandbox."""
import argparse
import json
from pydantic import ValidationError
from fastapi import HTTPException
from .api import Transaction, score


def route(event):
    key = f"{event.topic}:{event.partition}:{event.offset}".encode()
    try:
        row = Transaction.model_validate_json(event.value)
        return "risk-results", key, score(row)
    except (ValidationError, HTTPException) as exc:
        if isinstance(exc, HTTPException) and exc.status_code != 422:
            raise
        return "risk-invalid", key, {"error": "invalid transaction"}


def run(limit):
    from kafka import KafkaConsumer, KafkaProducer
    server = "127.0.0.1:9092"
    consumer = KafkaConsumer("risk-input", bootstrap_servers=server,
                             group_id="risk-v1", enable_auto_commit=False,
                             auto_offset_reset="earliest", max_poll_records=1)
    producer = KafkaProducer(bootstrap_servers=server, acks="all")
    try:
        for i, event in enumerate(consumer, 1):
            topic, key, payload = route(event)
            producer.send(topic, key=key, value=json.dumps(payload).encode()).get(timeout=30)
            consumer.commit()
            if i == limit:
                break
    finally:
        consumer.close()
        producer.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--limit", type=int, default=0)
    run(parser.parse_args().limit)
