from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.sql.types import *

spark = SparkSession.builder \
	.appName("KafkaSparkIntegrationLab7") \
	.getOrCreate()

spark.sparkContext.setLogLevel("WARN")

# Чтение данных из Kafka
kafka_df = spark.readStream \
	.format("kafka") \
	.option("kafka.bootstrap.servers", "localhost:9092") \
	.option("subscribe", "real-time-transactions") \
	.option("startingOffsets", "earliest") \
	.load()

# Парсинг и преобразование данных
schema = StructType([
	StructField("transaction_id", StringType()),
	StructField("user_id", StringType()),
	StructField("amount", DoubleType()),
	StructField("type", StringType()),
	StructField("timestamp", StringType()),
	StructField("location", StringType())
])

parsed_df = kafka_df.select(
	from_json(col("value").cast("string"), schema).alias("data"),
	col("timestamp").alias("processing_time")
).select("data.*", "processing_time")

# Оконные агрегации (Structured Streaming)
windowed_agg = parsed_df \
	.withWatermark("processing_time", "1 minute") \
	.groupBy(
	window(col("processing_time"), "5 minutes"),
	col("type")
) \
	.agg(
	count("*").alias("transaction_count"),
	sum("amount").alias("total_amount"),
	avg("amount").alias("avg_amount")
)

suspicious_transactions = parsed_df.filter(
	(col("amount") > 500) &
	(col("type") == "withdrawal") &
	(col("location") == "online")
)

enriched_df = parsed_df.withColumn(
	"amount_category",
	when(col("amount") < 100, "small")
	.when(col("amount") < 500, "medium")
	.otherwise("large")
)

agg_query = windowed_agg.writeStream \
	.outputMode("update") \
	.format("console") \
	.option("truncate", "false") \
	.start()


suspicious_query = suspicious_transactions.writeStream \
	.outputMode("append") \
	.format("parquet") \
	.option("path", "output/suspicious_transactions") \
	.option("checkpointLocation", "checkpoints/suspicious") \
	.start()

spark.streams.awaitAnyTermination()

spark.read.parquet("output/suspicious_transactions").show(truncate=False)
