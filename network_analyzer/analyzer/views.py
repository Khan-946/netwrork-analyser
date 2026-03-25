import subprocess
import re
import platform
import requests
import speedtest
import psutil
import time
from django.shortcuts import render

# -------------------------
# Home view: auto-detect IP
# -------------------------
def home(request):
    """
    Detect client IP automatically and render home page
    """
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip = x_forwarded_for.split(',')[0]
    else:
        ip = request.META.get('REMOTE_ADDR', '127.0.0.1')

    # Try to get public IP
    try:
        public_ip = requests.get('https://api.ipify.org', timeout=5).text
        ip = public_ip
    except:
        pass

    context = {"auto_ip": ip}
    return render(request, "home.html", context)


# -------------------------
# Helper: server-side bandwidth usage
# -------------------------
def get_bandwidth_usage(duration=1):
    """
    Measures download/upload bytes per second over the given duration (in seconds)
    Returns download_speed, upload_speed in Mbps
    """
    try:
        net1 = psutil.net_io_counters()
        bytes_sent1 = net1.bytes_sent
        bytes_recv1 = net1.bytes_recv

        time.sleep(duration)

        net2 = psutil.net_io_counters()
        bytes_sent2 = net2.bytes_sent
        bytes_recv2 = net2.bytes_recv

        upload_bps = (bytes_sent2 - bytes_sent1) / duration
        download_bps = (bytes_recv2 - bytes_recv1) / duration

        upload_mbps = round(upload_bps * 8 / 1_000_000, 2)
        download_mbps = round(download_bps * 8 / 1_000_000, 2)

        return download_mbps, upload_mbps
    except:
        return None, None


# -------------------------
# Result view
# -------------------------
def result(request):
    """
    Receive IP from GET request, ping it, get geolocation,
    speedtest-cli, server bandwidth, and render result page.
    """
    ip = request.GET.get("ip")
    if not ip:
        return render(request, "result.html", {"error": "No IP entered"})

    # -------------------------
    # 1️⃣ Platform-independent ping
    # -------------------------
    try:
        system = platform.system()
        if system == "Windows":
            ping_cmd = f"ping -n 5 {ip}"
            time_pattern = r'time[=<]\s*(\d+)'
        else:
            ping_cmd = f"ping -c 5 {ip}"
            time_pattern = r'time=(\d+\.\d+)'

        ping_output = subprocess.getoutput(ping_cmd)
        matches = re.findall(time_pattern, ping_output)
        ping_values = [float(x) for x in matches]

        if not ping_values:
            error = "No ping response. The host may be offline or blocking ping."
        else:
            error = None

    except Exception as e:
        ping_output = f"Error pinging IP: {str(e)}"
        ping_values = []
        error = "Ping failed."

    # -------------------------
    # 2️⃣ IP geolocation
    # -------------------------
    location = None
    try:
        response = requests.get(f"http://ip-api.com/json/{ip}", timeout=5)
        data = response.json()
        if data.get("status") == "success":
            location = {
                "lat": data.get("lat"),
                "lon": data.get("lon"),
                "city": data.get("city"),
                "region": data.get("regionName"),
                "country": data.get("country"),
                "isp": data.get("isp")
            }
    except:
        location = None

    # -------------------------
    # 3️⃣ Network speed test (speedtest-cli)
    # -------------------------
    download_speed = upload_speed = ping_speed = None
    try:
        st = speedtest.Speedtest()
        st.get_servers([])
        st.get_best_server()
        download_speed = round(st.download(threads=None) / 1_000_000, 2)
        upload_speed = round(st.upload(threads=None) / 1_000_000, 2)
        ping_speed = st.results.ping
    except Exception as e:
        print("Speedtest failed:", str(e))
        download_speed = upload_speed = ping_speed = None

    # -------------------------
    # 4️⃣ Server-side bandwidth usage (psutil)
    # -------------------------
    bw_download, bw_upload = get_bandwidth_usage(duration=1)

    # -------------------------
    # 5️⃣ Prepare context for template
    # -------------------------
    context = {
        "ip": ip,
        "ping_values": ping_values,
        "output": ping_output,
        "location": location,
        "error": error,
        "download_speed": download_speed,
        "upload_speed": upload_speed,
        "ping_speed": ping_speed,
        "bw_download": bw_download,
        "bw_upload": bw_upload
    }

    return render(request, "result.html", context)