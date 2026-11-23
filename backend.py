import socket
import time
import ipaddress
import math
class Cache:
    def __init__(self):
        self.data = {}

    def get(self, name):
        key = name.lower().rstrip(".")
        if key not in self.data:
            return None
        ip, ttl, received_time = self.data[key]
        elapsed = int(time.monotonic() - received_time)
        remaining_ttl = ttl - elapsed
        if remaining_ttl < 1:
            del self.data[key]
            return None
        return ip, remaining_ttl
    def put(self, name, ip, ttl):
        if ttl <= 0:
            return
        key = name.lower().rstrip(".")
        received_time = time.monotonic()
        self.data[key] = (ip, ttl, received_time)
    def clear(self):
        self.data.clear()
def query_upstream(nae, cfg):
    try:
        upstream_ip = str(
            ipaddress.IPv4Address(cfg["upstream_ip"])
        )
        upstream_port = int(cfg["upstream_port"])
        timeout = float(cfg["upstream_timeout_sec"])

            if not 1 <= upstream_port <= 65535:
            return ("SERVER_ERROR", None, None)
        if not math.isfinite(timeout) or timeout <= 0:
            return ("SERVER_ERROR", None, None)
        message = f"QUERY {name}".encode("utf-8")
        with socket.socket(
            socket.AF_INET,
            socket.SOCK_DGRAM
        ) as client:
            client.settimeout(timeout)

        
            client.sendto(
                message,
                (upstream_ip, upstream_port)
            )

        
            response, _ = client.recvfrom(1024)

            
            response = response.decode("utf-8").strip()
            parts = response.split()
            if len(parts) == 3 and parts[0] == "OK":

                ip = parts[1]
                ipaddress.IPv4Address(ip)

                if not parts[2].isdecimal():
                    return ("SERVER_ERROR", None, None)

                ttl = int(parts[2])

                return ("OK", ip, ttl)

           
            if response == "NOT_FOUND":
                return ("NOT_FOUND", None, None)
            return ("SERVER_ERROR", None, None)

    except (
        OSError,
        ValueError,
        KeyError,
        TypeError,
        UnicodeDecodeError,
        OverflowError
    ):
        return ("SERVER_ERROR", None, None)
