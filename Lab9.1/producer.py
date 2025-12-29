from kafka import KafkaProducer
import json
import time
import random
from datetime import datetime

producer = KafkaProducer(
	bootstrap_servers='localhost:9092',
	value_serializer=lambda v: json.dumps(v).encode('utf-8'),
	acks='all',
	retries=3
)

sensor_types = ['temperature', 'humidity', 'pressure', 'vibration']
locations = ['factory-floor', 'warehouse', 'office', 'outdoor']


def generate_sensor_data():
	while True:
		data = {
			'sensor_id': f"sensor_{random.randint(1, 1000):04d}",
			'sensor_type': random.choice(sensor_types),
			'value': round(random.uniform(0, 100), 2),
			'location': random.choice(locations),
			'timestamp': datetime.utcnow().isoformat(),
			'status': 'normal' if random.random() > 0.05 else 'anomaly'
		}
		producer.send('sensor-data', value=data)
		time.sleep(0.001)  # ~1000 сообщений/сек


if __name__ == "__main__":
	generate_sensor_data()
