from scapy.all import sniff
from scapy.layers.inet import IP, TCP, UDP

packets = []

def process_packet(packet):
    if IP in packet:
        protocol = "OTHER"
        if TCP in packet:
            protocol = "TCP"
        elif UDP in packet:
            protocol = "UDP"

        data = {
            "src": packet[IP].src,
            "dst": packet[IP].dst,
            "protocol": protocol
        }

        packets.append(data)
        print(data)  # optional, prints to console

def start_sniffing():
    sniff(prn=process_packet, store=False)