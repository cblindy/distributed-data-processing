import time
from pyspark.sql import SparkSession
from pyspark.sql.functions import rand

spark = (
	SparkSession.builder
	.appName("Lab9-Streaming-Metrics")
	.getOrCreate()
)

# Эмуляция стрима
stream_df = (
	spark.readStream
	.format("rate")
	.option("rowsPerSecond", 1000)
	.load()
	.withColumn("amount", rand() * 5000)
)


def log_metrics(batch_df, batch_id):
	start = time.time()
	count = batch_df.count()
	latency = time.time() - start
	throughput = count / latency if latency > 0 else 0

	print(
		f"[METRICS] batch={batch_id} | "
		f"events={count} | "
		f"latency={latency:.3f}s | "
		f"throughput={throughput:.2f} events/sec"
	)


query = (
	stream_df.writeStream
	.foreachBatch(log_metrics)
	.outputMode("append")
	.trigger(processingTime="5 seconds")
	.start()
)

query.awaitTermination()
