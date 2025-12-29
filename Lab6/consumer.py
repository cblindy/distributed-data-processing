from kafka import KafkaConsumer
import json
import time
from collections import defaultdict

consumer = KafkaConsumer(
	'kafka-logs',
	bootstrap_servers='localhost:9092',
	auto_offset_reset='earliest',
	enable_auto_commit=True,
	group_id='log-consumers',
	value_deserializer=lambda x: json.loads(x.decode('utf-8'))
)

log_counter = defaultdict(int)
messages_per_minute = 0
start_time = time.time()

error_log_file = open("error_logs.txt", "a")

for message in consumer:
	log = message.value
	log_counter[log['level']] += 1
	messages_per_minute += 1

	# Фильтрация ERROR логов
	if log['level'] == 'ERROR':
		error_log_file.write(json.dumps(log) + "\n")

	# Вывод статистики раз в минуту
	if time.time() - start_time >= 60:
		print("=== Статистика за минуту ===")
		print(f"Сообщений в минуту: {messages_per_minute}")
		print("Распределение по типам:")
		for level, count in log_counter.items():
			print(f"{level}: {count}")

		messages_per_minute = 0
		log_counter.clear()
		start_time = time.time()
