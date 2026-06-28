#!/usr/bin/env python3
"""
=========================================================
NetMon v2.0

Metrics Collection Module

Collects:

1. End-to-End Delay
2. Packet Delivery Ratio
3. Packet Loss
4. Bandwidth Utilization
5. CPU Usage
6. Memory Usage
7. Routing Overhead

=========================================================
"""

import re
import time
import subprocess
from datetime import datetime

import psutil
import config


class MetricsManager:

    def __init__(self, network):

        self.network = network

        self.net = network.get_network()

        self.hosts = network.get_hosts()

        self.h1 = self.hosts["h1"]

        self.h2 = self.hosts["h2"]

        self.destination = config.H2_IPV6.split("/")[0]

        self.link_capacity = config.LINK_BANDWIDTH

        self.routing_overhead = 0




   ####################################################
   # Ping Once
   ####################################################

    def run_ping(self):
	
       self.last_ping_output = self.h1.cmd(

       f"ping6 -c 10 {self.destination}"

    )

       return self.last_ping_output

    ####################################################
    # Delay
    ####################################################

    def get_delay(self):
      
        output = self.last_ping_output

        match = re.search(
            r'=\s*([\d\.]+)/([\d\.]+)/',
            output
        )

        if match:

            return round(float(match.group(2)), 3)

        return 0.0


    ####################################################
    # Packet Loss
    ####################################################

    def get_packet_loss(self):

       output = self.last_ping_output
       match = re.search(
        r'(\d+)% packet loss',
            output
        )

       if match:

            return float(match.group(1))

       return 100.0


    ####################################################
    # Packet Delivery Ratio
    ####################################################

    def get_pdr(self):

        output = self.last_ping_output

        tx = re.search(
            r'(\d+) packets transmitted',
            output
        )

        rx = re.search(
            r'(\d+) received',
            output
        )

        if tx and rx:

            sent = int(tx.group(1))

            received = int(rx.group(1))

            if sent == 0:

                return 0.0

            return round(
                (received / sent) * 100,
                2
            )

        return 0.0


    ####################################################
    # Bandwidth Utilization
    ####################################################

    def get_bandwidth_utilization(self):

        try:

            self.h2.cmd("pkill -f iperf3")

            self.h2.popen("iperf3 -s -1")

            time.sleep(1)

            output = self.h1.cmd(
                f"iperf3 -6 -c {self.destination} -t 3"
            )

            match = re.search(
                r'([\d\.]+)\s+Mbits/sec',
                output
            )

            if match:

                throughput = float(match.group(1))

                utilization = (
                    throughput / self.link_capacity
                ) * 100

                if utilization > 100:

                    utilization = 100

                return round(utilization, 2)

        except Exception:

            pass

        return 0.0


    ####################################################
    # CPU Usage
    ####################################################

    def get_cpu_usage(self):

        return round(
            psutil.cpu_percent(interval=1),
            2
        )


    ####################################################
    # Memory Usage
    ####################################################

    def get_memory_usage(self):

        return round(
            psutil.virtual_memory().percent,
            2
        )


    ####################################################
    # Routing Overhead
    ####################################################

    def increment_routing_overhead(self):

        self.routing_overhead += 1


    def reset_routing_overhead(self):

        self.routing_overhead = 0


    def get_routing_overhead(self):

        return self.routing_overhead


    ####################################################
    # Collect All Metrics
    ####################################################

    def collect_metrics(self):
	   
       self.run_ping()
       
       metrics = {

            "timestamp": datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            ),

            "delay_ms": self.get_delay(),

            "packet_loss": self.get_packet_loss(),

            "pdr": self.get_pdr(),

            "bandwidth_utilization":
                self.get_bandwidth_utilization(),

            "cpu_usage":
                self.get_cpu_usage(),

            "memory_usage":
                self.get_memory_usage(),

            "routing_overhead":
                self.get_routing_overhead()

        }

       return metrics


