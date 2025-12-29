from pyspark.sql import SparkSession

spark = (
	SparkSession.builder
	.appName("Lab9-SQL-Analysis")
	.config("spark.sql.adaptive.enabled", "true")
	.getOrCreate()
)

df = spark.read.parquet("data/parquet/sales")
df.createOrReplaceTempView("sales")

# Кэширование
spark.sql("CACHE TABLE sales")

# 1. Анализ по регионам
region_analysis = spark.sql("""
    SELECT
        region,
        SUM(amount) AS total_revenue,
        AVG(amount) AS avg_sale
    FROM sales
    GROUP BY region
    ORDER BY total_revenue DESC
""")

region_analysis.show()

# 2. Скользящее среднее
trend_analysis = spark.sql("""
    SELECT
        sale_date,
        region,
        amount,
        AVG(amount) OVER (
            PARTITION BY region
            ORDER BY sale_date
            ROWS BETWEEN 6 PRECEDING AND CURRENT ROW
        ) AS rolling_avg
    FROM sales
""")

trend_analysis.show(20)

# 3. EXPLAIN
spark.sql("""
    EXPLAIN EXTENDED
    SELECT region, SUM(amount)
    FROM sales
    GROUP BY region
""").show(truncate=False)

spark.stop()
