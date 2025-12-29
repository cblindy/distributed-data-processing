import dash
from dash import dcc, html
from dash.dependencies import Input, Output
import plotly.express as px
from pymongo import MongoClient
import pandas as pd

client = MongoClient("mongodb://localhost:27017")
db = client.iot_analytics

app = dash.Dash(__name__)

app.layout = html.Div([
	html.H1("Real-time IoT Sensor Monitoring"),

	dcc.Graph(id="metrics-graph"),
	dcc.Graph(id="anomalies-graph"),

	dcc.Interval(
		id="interval",
		interval=5000,
		n_intervals=0
	)
])


@app.callback(
	[Output("metrics-graph", "figure"),
	 Output("anomalies-graph", "figure")],
	[Input("interval", "n_intervals")]
)
def update_graphs(n):
	metrics = list(db.sensor_metrics.find().sort("_id", -1).limit(200))
	anomalies = list(db.anomaly_alerts.find().sort("timestamp", -1).limit(100))

	metrics_df = pd.json_normalize(metrics)
	anomalies_df = pd.DataFrame(anomalies)

	metrics_fig = px.line(
		metrics_df,
		x="window.start",
		y="avg_value",
		color="sensor_type",
		title="Average Sensor Values"
	)

	anomaly_fig = px.bar(
		anomalies_df,
		x="timestamp",
		y="value",
		color="alert_type",
		title="Detected Anomalies"
	)

	return metrics_fig, anomaly_fig


if __name__ == "__main__":
	app.run(debug=True, port=8050)
