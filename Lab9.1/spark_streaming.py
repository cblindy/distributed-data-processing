from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.sql.types import *

spark = SparkSession.builder \
	.appName("IoTStreamProcessing") \
	.config("spark.mongodb.write.connection.uri", "mongodb://localhost:27017") \
	.getOrCreate()

spark.sparkContext.setLogLevel("WARN")

schema = StructType([
	StructField("sensor_id", StringType()),
	StructField("sensor_type", StringType()),
	StructField("value", DoubleType()),
	StructField("location", StringType()),
	StructField("timestamp", TimestampType()),
	StructField("status", StringType())
])

# Чтение из Kafka
kafka_df = spark.readStream \
	.format("kafka") \
	.option("kafka.bootstrap.servers", "localhost:9092") \
	.option("subscribe", "sensor-data") \
	.option("startingOffsets", "latest") \
	.load()

parsed_df = kafka_df.select(
	from_json(col("value").cast("string"), schema).alias("data")
).select("data.*")

# Оконные агрегации
windowed_metrics = parsed_df \
	.withWatermark("timestamp", "5 minutes") \
	.groupBy(
	window(col("timestamp"), "1 minute", "30 seconds"),
	col("sensor_type"),
	col("location")
) \
	.agg(
	avg("value").alias("avg_value"),
	max("value").alias("max_value"),
	min("value").alias("min_value"),
	count("*").alias("message_count")
)

# Аномалии
anomalies = parsed_df.filter(col("status") == "anomaly") \
	.withColumn(
	"alert_type",
	when(col("value") > 90, "CRITICAL")
	.when(col("value") > 80, "WARNING")
	.otherwise("INFO")
)


# Запись агрегатов
def write_metrics(batch_df, batch_id):
	batch_df.write \
		.format("mongo") \
		.mode("append") \
		.option("uri", "mongodb://localhost:27017/iot_analytics.sensor_metrics") \
		.save()


query_metrics = windowed_metrics.writeStream \
	.foreachBatch(write_metrics) \
	.outputMode("update") \
	.option("checkpointLocation", "checkpoints/metrics") \
	.start()


# Запись аномалий
def write_anomalies(batch_df, batch_id):
	batch_df.write \
		.format("mongo") \
		.mode("append") \
		.option("uri", "mongodb://localhost:27017/iot_analytics.anomaly_alerts") \
		.save()


query_anomalies = anomalies.writeStream \
	.foreachBatch(write_anomalies) \
	.outputMode("append") \
	.option("checkpointLocation", "checkpoints/anomalies") \
	.start()

spark.streams.awaitAnyTermination()
