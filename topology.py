#!/usr/bin/env python3
"""
=========================================================
NetMon v2.0

IPv6 Network Performance & Packet Recovery Framework

Topology

h1 -------- s1 -------- s2 -------- s3 -------- h2

This module only creates and manages the network.
It does NOT start the dashboard or monitoring.

=========================================================
"""

import config

from mininet.link import TCLink
from mininet.log import setLogLevel
from mininet.net import Mininet
from mininet.node import OVSSwitch
from mininet.topo import Topo


class NetMonTopo(Topo):

    def build(self):

        # Hosts
        h1 = self.addHost("h1", mac="00:00:00:00:00:01")
        h2 = self.addHost("h2", mac="00:00:00:00:00:02")

        # Switches
        s1 = self.addSwitch("s1", failMode="standalone")
        s2 = self.addSwitch("s2", failMode="standalone")
        s3 = self.addSwitch("s3", failMode="standalone")

        # Links
        self.addLink(
            h1,
            s1,
            cls=TCLink,
            bw=config.LINK_BANDWIDTH,
            delay=config.LINK_DELAY
        )

        self.addLink(
            s1,
            s2,
            cls=TCLink,
            bw=config.LINK_BANDWIDTH,
            delay=config.LINK_DELAY
        )

        self.addLink(
            s2,
            s3,
            cls=TCLink,
            bw=config.LINK_BANDWIDTH,
            delay=config.LINK_DELAY
        )

        self.addLink(
            s3,
            h2,
            cls=TCLink,
            bw=config.LINK_BANDWIDTH,
            delay=config.LINK_DELAY
        )


class NetworkManager:

    def __init__(self):

        self.topo = NetMonTopo()

        self.net = Mininet(
            topo=self.topo,
            controller=None,
            switch=OVSSwitch,
            link=TCLink,
            autoSetMacs=False,
            autoStaticArp=True,
            cleanup=True
        )

    def configure_ipv6(self):

        h1 = self.net.get("h1")
        h2 = self.net.get("h2")

        print("\nConfiguring IPv6...")

        # Remove IPv4 addresses
        h1.cmd("ip -4 addr flush dev h1-eth0")
        h2.cmd("ip -4 addr flush dev h2-eth0")

        # Configure IPv6
        h1.cmd(f"ip -6 addr add {config.H1_IPV6} dev h1-eth0")
        h2.cmd(f"ip -6 addr add {config.H2_IPV6} dev h2-eth0")

        # Enable interfaces
        h1.cmd("ip link set h1-eth0 up")
        h2.cmd("ip link set h2-eth0 up")


    def verify_network(self):

        h1 = self.net.get("h1")
        h2 = self.net.get("h2")

        destination = config.H2_IPV6.split("/")[0]

        print("\n========================================")
        print("IPv6 Configuration")
        print("========================================")

        print(h1.cmd("ip -6 addr show h1-eth0"))
        print(h2.cmd("ip -6 addr show h2-eth0"))

        print("\n========================================")
        print("IPv6 Connectivity Test")
        print("========================================")

        result = h1.cmd(f"ping6 -c 4 {destination}")

        print(result)

        return result


    def get_network(self):

        return self.net


    def get_host(self, host_name):

        return self.net.get(host_name)

    def get_hosts(self):

        return {
            "h1": self.net.get("h1"),
            "h2": self.net.get("h2")
        }
    def start(self):

        print("\n========================================")
        print("Starting NetMon Topology")
        print("========================================")

        self.net.start()

        self.configure_ipv6()

        self.verify_network()


    def stop(self):

        print("\n========================================")
        print("Stopping NetMon Topology")
        print("========================================")

        self.net.stop()


def create_network():

    """
    Create and start the Mininet network.

    Returns
    -------
    NetworkManager
        Running NetworkManager instance.
    """

    setLogLevel("info")

    network = NetworkManager()

    network.start()

    return network


def stop_network(network):

    """
    Stop the running Mininet network.
    """

    if network is not None:
        network.stop()

