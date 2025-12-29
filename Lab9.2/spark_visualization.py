from pyspark.sql import SparkSession
import matplotlib.pyplot as plt
import seaborn as sns

spark = (
	SparkSession.builder
	.appName("Lab9-Visualization")
	.getOrCreate()
)

# Загружаем parquet
df = spark.read.parquet("data/parquet/sales")
df.createOrReplaceTempView("sales")

# =========================
# 1. HEATMAP: регионы × месяцы
# =========================
heatmap_df = spark.sql("""
    SELECT
        region,
        sale_month,
        SUM(amount) AS total_revenue
    FROM sales
    GROUP BY region, sale_month
""")

pdf_heatmap = heatmap_df.toPandas()

pivot = (
	pdf_heatmap
	.pivot(index="region", columns="sale_month", values="total_revenue")
	.fillna(0)
	.astype(float)
)

plt.figure(figsize=(10, 6))
sns.heatmap(pivot, cmap="YlOrRd", annot=False)
plt.title("Revenue Heatmap by Region and Month")
plt.xlabel("Month")
plt.ylabel("Region")
plt.tight_layout()
plt.savefig("revenue_heatmap.png")
plt.show()

# =========================
# 2. TIME SERIES: продажи во времени
# =========================
timeseries_df = spark.sql("""
    SELECT
        sale_date,
        SUM(amount) AS daily_revenue
    FROM sales
    GROUP BY sale_date
    ORDER BY sale_date
""")

pdf_ts = timeseries_df.toPandas()

plt.figure(figsize=(12, 5))
plt.plot(pdf_ts["sale_date"], pdf_ts["daily_revenue"])
plt.title("Total Sales Revenue Over Time")
plt.xlabel("Date")
plt.ylabel("Revenue")
plt.tight_layout()
plt.savefig("sales_time_series.png")
plt.show()

spark.stop()
