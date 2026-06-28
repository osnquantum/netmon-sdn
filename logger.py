#!/usr/bin/env python3

import csv
import os
from datetime import datetime


class LoggerManager:

    def __init__(self):

        self.log_directory = "logs"

        os.makedirs(
            self.log_directory,
            exist_ok=True
        )

        self.csv_file = os.path.join(
            self.log_directory,
            "metrics.csv"
        )

        self.event_file = os.path.join(
            self.log_directory,
            "events.log"
        )

        self.latest_metrics = {}

        self.create_csv()


    def create_csv(self):

        if os.path.exists(self.csv_file):
            return

        with open(
            self.csv_file,
            "w",
            newline=""
        ) as file:

            writer = csv.writer(file)

            writer.writerow([
                "Timestamp",
                "Delay(ms)",
                "Packet Loss(%)",
                "PDR(%)",
                "Bandwidth Utilization(%)",
                "CPU Usage(%)",
                "Memory Usage(%)",
                "Routing Overhead"
            ])


    def write_metrics(self, metrics):

        with open(
            self.csv_file,
            "a",
            newline=""
        ) as file:

            writer = csv.writer(file)

            writer.writerow([
                metrics["timestamp"],
                metrics["delay_ms"],
                metrics["packet_loss"],
                metrics["pdr"],
                metrics["bandwidth_utilization"],
                metrics["cpu_usage"],
                metrics["memory_usage"],
                metrics["routing_overhead"]
            ])

        self.latest_metrics = metrics


    def write_event(self, message):

        timestamp = datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )

        with open(
            self.event_file,
            "a"
        ) as file:

            file.write("=" * 60 + "\n")
            file.write(timestamp + "\n")
            file.write(message + "\n")
            file.write("=" * 60 + "\n\n")


    def get_latest_metrics(self):

        return self.latest_metrics


    def get_csv_file(self):

        return self.csv_file


    def get_event_file(self):

        return self.event_file

