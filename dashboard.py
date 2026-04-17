from flask import Flask, render_template_string
from flask_socketio import SocketIO
from sensors import read_water_flow, detect_leak
import csv
from datetime import datetime
import time
import threading

app = Flask(__name__)
socketio = SocketIO(app)

flow_history = []
total_water = 0


def log_data(flow, status):
    with open("water_log.csv", "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([datetime.now(), flow, status])


HTML = """
<!DOCTYPE html>
<html>

<head>

<title>AquaSmart Live Dashboard</title>

<script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
<script src="https://cdn.socket.io/4.6.1/socket.io.min.js"></script>

<style>

body{
font-family:Arial;
background:linear-gradient(135deg,#0f2027,#203a43,#2c5364);
color:white;
margin:0;
}

header{
background:#021c2c;
padding:25px;
font-size:32px;
text-align:center;
font-weight:bold;
}

.dashboard{
width:95%;
margin:auto;
margin-top:30px;
}

.grid{
display:grid;
grid-template-columns:repeat(4,1fr);
gap:20px;
}

.card{
background:#ffffff10;
padding:25px;
border-radius:12px;
text-align:center;
}

.big{
font-size:28px;
font-weight:bold;
}

.green{color:#00ffb3;}
.red{color:#ff4d4d;}

.chart-box{
margin-top:40px;
background:#ffffff10;
padding:30px;
border-radius:12px;
}

</style>

</head>

<body>

<header>
💧 AquaSmart Live Water Monitoring
</header>

<div class="dashboard">

<div class="grid">

<div class="card">
<h3>Current Flow</h3>
<div class="big" id="flow">0</div>
</div>

<div class="card">
<h3>Total Water Used</h3>
<div class="big" id="total">0</div>
</div>

<div class="card">
<h3>Status</h3>
<div class="big" id="status">Starting...</div>
</div>

<div class="card">
<h3>Time</h3>
<div class="big" id="time"></div>
</div>

</div>

<div class="chart-box">
<canvas id="flowChart"></canvas>
</div>

</div>

<script>

var socket = io();

const ctx = document.getElementById('flowChart').getContext('2d');

const chart = new Chart(ctx, {
type: 'line',
data: {
labels: [],
datasets: [{
label: 'Water Flow',
data: [],
borderColor: '#00e5ff',
backgroundColor: 'rgba(0,229,255,0.2)',
borderWidth: 3,
tension: 0.4,
fill:true
}]
}
});

socket.on('update', function(data){

document.getElementById("flow").innerHTML = data.flow + " L/min"
document.getElementById("total").innerHTML = data.total + " L"
document.getElementById("status").innerHTML = data.status
document.getElementById("time").innerHTML = data.time

chart.data.labels.push("")
chart.data.datasets[0].data.push(data.flow)

if(chart.data.labels.length > 15){
chart.data.labels.shift()
chart.data.datasets[0].data.shift()
}

chart.update()

});

</script>

</body>
</html>
"""


@app.route("/")
def home():
    return render_template_string(HTML)


def sensor_loop():

    global total_water

    while True:

        flow = read_water_flow()
        status = detect_leak(flow)

        total_water += flow

        log_data(flow, status)

        data = {
            "flow": round(flow,2),
            "total": round(total_water,2),
            "status": status,
            "time": datetime.now().strftime("%H:%M:%S")
        }

        socketio.emit("update", data)

        time.sleep(3)


thread = threading.Thread(target=sensor_loop)
thread.daemon = True
thread.start()


if __name__ == "__main__":
    socketio.run(app, host="0.0.0.0", port=5000)