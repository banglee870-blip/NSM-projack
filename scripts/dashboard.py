from flask import Flask, jsonify, render_template_string
import os, re

app = Flask(__name__)
LOG_DIR = "logs"

# ================= HTML TEMPLATE ===================
TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
  <title>NSM Projack - Live Dashboard</title>
  <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
  <style>
    body { font-family: 'Segoe UI', sans-serif; background-color: #0b0c10; color: #c5c6c7; margin: 0; }
    h1 { background-color: #1f2833; padding: 20px; text-align: center; color: #66fcf1; margin: 0; }
    .container { padding: 20px; display: flex; flex-direction: column; gap: 30px; }
    .chart-box { background: #1f2833; padding: 20px; border-radius: 12px; box-shadow: 0 0 10px #000; }
    .log-box { background: #1f2833; padding: 20px; border-radius: 12px; max-height: 300px; overflow-y: scroll; }
    canvas { width: 100%; height: 300px; }
    footer { text-align: center; padding: 10px; color: #888; font-size: 0.9em; }
    pre { white-space: pre-wrap; color: #66fcf1; }
  </style>
</head>
<body>
  <h1>🛰️ NSM Projack - Live Dashboard</h1>
  <div class="container">
    <div class="chart-box">
      <h2>📊 Protocol Distribution</h2>
      <canvas id="protoChart"></canvas>
    </div>

    <div class="log-box" id="log-box">
      <h2>🧾 Recent Logs</h2>
      <div id="log-content"><p>Loading...</p></div>
    </div>
  </div>

  <footer>Real-time update every 3 seconds | NSM Projack</footer>

  <script>
    let chart;
    async function fetchData() {
      const res = await fetch('/api/data');
      const data = await res.json();

      // --- update chart ---
      if (chart) {
        chart.data.datasets[0].data = [data.icmp, data.tcp, data.udp];
        chart.update();
      }

      // --- update logs ---
      const logDiv = document.getElementById('log-content');
      logDiv.innerHTML = '';
      for (const [fname, content] of Object.entries(data.logs)) {
        const div = document.createElement('div');
        div.innerHTML = `<h3>${fname}</h3><pre>${content}</pre>`;
        logDiv.appendChild(div);
      }
    }

    function initChart() {
      const ctx = document.getElementById('protoChart');
      chart = new Chart(ctx, {
        type: 'bar',
        data: {
          labels: ['ICMP', 'TCP', 'UDP'],
          datasets: [{
            label: 'Packet Count',
            data: [0, 0, 0],
            backgroundColor: ['#45a29e', '#66fcf1', '#c5c6c7']
          }]
        },
        options: { scales: { y: { beginAtZero: true } } }
      });
    }

    initChart();
    fetchData();
    setInterval(fetchData, 3000);
  </script>
</body>
</html>
"""

# ================== API ==================
@app.route("/")
def index():
    return render_template_string(TEMPLATE)

@app.route("/api/data")
def api_data():
    logs = {}
    proto_counts = {"ICMP": 0, "TCP": 0, "UDP": 0}
    
    if os.path.exists(LOG_DIR):
        for f in sorted(os.listdir(LOG_DIR)):
            if f.endswith(".txt"):
                path = os.path.join(LOG_DIR, f)
                try:
                    with open(path) as fh:
                        content = fh.read()
                        logs[f] = content
                        # Parse protocol counts from log content
                        for proto in proto_counts:
                            match = re.findall(proto, content)
                            proto_counts[proto] += len(match)
                except Exception as e:
                    logs[f] = f"Error reading file: {e}"

    return jsonify({
        "icmp": proto_counts["ICMP"],
        "tcp": proto_counts["TCP"],
        "udp": proto_counts["UDP"],
        "logs": logs
    })


if __name__ == "__main__":
    print("🚀 NSM Projack Dashboard running at http://127.0.0.1:5000")
    app.run(host="0.0.0.0", port=5000, debug=False)
