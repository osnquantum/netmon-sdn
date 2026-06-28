#!/usr/bin/env python3
"""
=========================================================
NetMon v1.0
IPv6 Network Performance Monitoring Framework

Topology

h1 ----- s1 ----- s2 ----- s3 ----- h2

=========================================================
"""

import config

from mininet.cli import CLI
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
        self.addLink(h1, s1, cls=TCLink,
                     bw=config.LINK_BANDWIDTH,
                     delay=config.LINK_DELAY)

        self.addLink(s1, s2, cls=TCLink,
                     bw=config.LINK_BANDWIDTH,
                     delay=config.LINK_DELAY)

        self.addLink(s2, s3, cls=TCLink,
                     bw=config.LINK_BANDWIDTH,
                     delay=config.LINK_DELAY)

        self.addLink(s3, h2, cls=TCLink,
                     bw=config.LINK_BANDWIDTH,
                     delay=config.LINK_DELAY)


class Network:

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

        # Remove IPv4
        h1.cmd("ip -4 addr flush dev h1-eth0")
        h2.cmd("ip -4 addr flush dev h2-eth0")

        # Configure IPv6
        h1.cmd(f"ip -6 addr add {config.H1_IPV6} dev h1-eth0")
        h2.cmd(f"ip -6 addr add {config.H2_IPV6} dev h2-eth0")

        # Bring interfaces up
        h1.cmd("ip link set h1-eth0 up")
        h2.cmd("ip link set h2-eth0 up")

    def show_ipv6(self):

        h1 = self.net.get("h1")
        h2 = self.net.get("h2")

        print("\n========================================")
        print("Host h1 IPv6")
        print("========================================")
        print(h1.cmd("ip -6 addr show h1-eth0"))

        print("\n========================================")
        print("Host h2 IPv6")
        print("========================================")
        print(h2.cmd("ip -6 addr show h2-eth0"))

    def test_connectivity(self):

        h1 = self.net.get("h1")

        destination = config.H2_IPV6.split("/")[0]

        print("\n========================================")
        print("IPv6 Ping Test")
        print("========================================")

        print(h1.cmd(f"ping6 -c 4 {destination}"))

    def start(self):

        print("\n========================================")
        print("Starting Mininet")
        print("========================================")

        self.net.start()

        self.configure_ipv6()

        self.show_ipv6()

        self.test_connectivity()

    def stop(self):

        print("\n========================================")
        print("Stopping Mininet")
        print("========================================")

        self.net.stop()


def main():

    setLogLevel("info")

    network = Network()

    try:

        network.start()

        print("\n========================================")
        print("NetMon v1.0")
        print("IPv6 Topology Running")
        print("========================================")
        print("Type 'exit' to stop the topology.\n")

        CLI(network.net)

    except KeyboardInterrupt:

        print("\nKeyboard Interrupt Detected.")

    finally:

        network.stop()


if __name__ == "__main__":

    main()
