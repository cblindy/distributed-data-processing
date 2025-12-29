import csv
import random
from datetime import datetime, timedelta

TOTAL_ROWS = 10_000_000
BATCH_SIZE = 100_000
OUTPUT_FILE = "sales_10m.csv"

regions = ["North", "South", "East", "West", "Central"]
categories = ["Electronics", "Clothing", "Food", "Books", "Home", "Sports"]

start_date = datetime(2020, 1, 1)
end_date = datetime(2024, 12, 31)
date_range = (end_date - start_date).days


def random_date():
	return start_date + timedelta(days=random.randint(0, date_range))


with open(OUTPUT_FILE, "w", newline="") as f:
	writer = csv.writer(f)
	writer.writerow(["sale_date", "region", "category", "amount"])

	written = 0
	while written < TOTAL_ROWS:
		batch = []
		for _ in range(min(BATCH_SIZE, TOTAL_ROWS - written)):
			batch.append([
				random_date().date(),
				random.choice(regions),
				random.choice(categories),
				round(random.uniform(10, 5000), 2)
			])
		writer.writerows(batch)
		written += len(batch)
		print(f"Generated {written:,} rows")
