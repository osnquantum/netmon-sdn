#!/usr/bin/env python3
"""
=========================================================
NetMon v2.0

Main Monitoring Application

=========================================================
"""
import subprocess
import os
import time
import threading
from flask import Flask, jsonify, render_template, send_from_directory

from topology import NetworkManager
from metrics import MetricsManager
from logger import LoggerManager

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

app = Flask(
       __name__,
       template_folder=os.path.join(BASE_DIR, "templates"),
       static_folder=os.path.join(BASE_DIR, "static")
       )

class Monitor:

    def __init__(self):

        self.network = None

        self.logger = LoggerManager()

        self.metrics = None

        self.running = False

        self.latest_metrics = {}


    def start_network(self):

        print("\n========================================")
        print("Starting Network")
        print("========================================")
        
        self.network = NetworkManager()

        self.network.start()

        self.metrics = MetricsManager(self.network)

        self.running = True

        self.logger.write_event("Network Started")


    def stop_network(self):

        print("\nStopping Network...")

        self.running = False

        self.logger.write_event("Network Stopped")

        self.network.stop()


    ####################################################
    # Metrics Collection Thread
    ####################################################

    def metrics_loop(self):

        while self.running:

            try:

                data = self.metrics.collect_metrics()

                self.latest_metrics = data

                self.logger.write_metrics(data)

                time.sleep(1)

            except Exception as error:

                print(f"Metrics Error: {error}")

                time.sleep(1)

monitor = Monitor()

@app.route("/")

def home():
       return render_template("index.html")


@app.route("/metrics")

def metrics():

    return jsonify(monitor.latest_metrics)

@app.route("/logs/<path:filename>")

def download_log(filename):
       return send_from_directory(
       os.path.join(os.path.dirname(__file__), "logs"),
       filename,
       as_attachment=True)

def main():

    try:
       
       print("Cleaning Mininet...")
       subprocess.run(
       ["mn", "-c"],
       stdout=subprocess.DEVNULL,
       stderr=subprocess.DEVNULL)
       print("Freeing port 5000...")
       subprocess.run(
       ["fuser", "-k", "5000/tcp"],
       stdout=subprocess.DEVNULL,
       stderr=subprocess.DEVNULL)
       monitor.start_network()

       metrics_thread = threading.Thread(
       target=monitor.metrics_loop,
       daemon=True
        )

       metrics_thread.start()

       print("\n========================================")
       print("NetMon Running")
       print("========================================")
       print("Dashboard : http://192.168.1.100:5000")
       print("Metrics   : http://192.168.1.100:5000/metrics")
       print("Press CTRL+C to stop.\n")
       print("Current working directory:", os.getcwd())
       print("Static folder:", app.static_folder)
       print("Template folder:", app.template_folder)
       app.run(
            host="0.0.0.0",
            port=5000,
            debug=False,
            use_reloader=False
        )

    except KeyboardInterrupt:

        print("\nStopping NetMon...")

    finally:

        monitor.stop_network()


if __name__ == "__main__":

    main()

