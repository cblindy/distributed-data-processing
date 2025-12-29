from pyspark.sql import SparkSession
from pyspark.sql.functions import year, month

spark = (
	SparkSession.builder
	.appName("Lab9-Batch-ETL")
	.config("spark.sql.adaptive.enabled", "true")
	.getOrCreate()
)

jdbc_url = "jdbc:postgresql://localhost:5432/sales_db"
jdbc_props = {
	"user": "postgres",
	"password": "1234",
	"driver": "org.postgresql.Driver"
}

df = (
	spark.read
	.jdbc(
		url=jdbc_url,
		table="sales",
		column="id",
		lowerBound=1,
		upperBound=10_000_000,
		numPartitions=8,
		properties=jdbc_props
	)
)

df = (
	df.withColumn("sale_year", year("sale_date"))
	.withColumn("sale_month", month("sale_date"))
)

(
	df.write
	.mode("overwrite")
	.partitionBy("sale_year", "sale_month")
	.parquet("data/parquet/sales")
)

spark.stop()
