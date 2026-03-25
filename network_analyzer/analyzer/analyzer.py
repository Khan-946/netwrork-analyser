from scapy.layers.inet import IP, TCP, UDP

packets_log = []

def process_packet(packet):

    if IP in packet:
        data = {
            "src": packet[IP].src,
            "dst": packet[IP].dst,
            "protocol": packet[IP].proto
        }

        if TCP in packet:
            data["protocol"] = "TCP"

        elif UDP in packet:
            data["protocol"] = "UDP"

        packets_log.append(data)

        print(data)