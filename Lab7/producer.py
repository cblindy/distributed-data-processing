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

transaction_types = ['purchase', 'refund', 'transfer', 'withdrawal']
locations = ['online', 'store']

for i in range(1000):
	transaction = {
		'transaction_id': f'txn_{i:06d}',
		'user_id': f'user_{random.randint(1, 100)}',
		'amount': round(random.uniform(10.0, 1000.0), 2),
		'type': random.choice(transaction_types),
		'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
		'location': random.choice(locations)
	}
	producer.send('real-time-transactions', value=transaction)
	time.sleep(0.5)
