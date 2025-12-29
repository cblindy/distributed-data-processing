from kafka import KafkaProducer
import json
import time
import random

producer = KafkaProducer(
	bootstrap_servers='localhost:9092',
	value_serializer=lambda v: json.dumps(v).encode('utf-8'),
	acks='all',
	retries=3
)

log_levels = ['INFO', 'WARNING', 'ERROR', 'DEBUG']
services = ['web-server', 'auth-service', 'payment-service']

for i in range(100):
	log_entry = {
		'timestamp': time.time(),
		'level': random.choice(log_levels),
		'message': f'Log message number {i}',
		'service': random.choice(services),
		'ip': f'192.168.1.{random.randint(1, 255)}'
	}
	producer.send('kafka-logs', value=log_entry)
	time.sleep(0.1)

producer.flush()
producer.close()
