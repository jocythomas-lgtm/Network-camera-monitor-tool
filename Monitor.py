import argparse
import platform
import re
import subprocess
from netmiko import ConnectHandler


def ping_camera(ip_address, count=4):
    """Pings the target camera and returns reachability and average latency."""
    param = "-n" if platform.system().lower() == "windows" else "-c"
    command = ["ping", param, str(count), ip_address]

    try:
        output = subprocess.check_output(
            command, stderr=subprocess.STDOUT, universal_newlines=True
        )
        loss_match = re.search(r"(\d+)%\s*(packet\s*)?loss", output, re.IGNORECASE)
        loss = loss_match.group(1) if loss_match else "0"
        return True, f"ONLINE (Loss: {loss}%)"
    except subprocess.CalledProcessError:
        return False, "OFFLINE (100% Loss)"


def get_mac_from_arp(ip_address):
    """Attempts to resolve the camera's MAC address from the local ARP table."""
    try:
        output = subprocess.check_output(["arp", "-a", ip_address], universal_newlines=True)
        mac_match = re.search(r"([0-9a-fA-F]{2}[:-]){5}[0-9a-fA-F]{2}", output)
        if mac_match:
            return mac_match.group(0).replace("-", ":").lower()
    except Exception:
        pass
    return None


def check_switch_port_and_cable(switch_ip, username, password, mac_address, device_type="cisco_ios"):
    """Connects to the switch via SSH to locate the port and run TDR cable diagnostics."""
    device = {
        "device_type": device_type,
        "host": switch_ip,
        "username": username,
        "password": password,
    }

    port = "Unknown"
    cable_info = "Not supported or unavailable"

    try:
        with ConnectHandler(**device) as conn:
            if mac_address:
                # Format MAC for standard Cisco/Huawei table lookup (xxxx.xxxx.xxxx)
                clean_mac = mac_address.replace(":", "")
                formatted_mac = f"{clean_mac[0:4]}.{clean_mac[4:8]}.{clean_mac[8:12]}"
                mac_output = conn.send_command(f"show mac address-table | include {formatted_mac}")
                
                for line in mac_output.splitlines():
                    parts = line.split()
                    if parts:
                        port = parts[-1]
                        break

            if port != "Unknown":
                # Run TDR cable diagnostic on the discovered interface
                conn.send_command(f"test cable-diagnostics tdr interface {port}")
                tdr_output = conn.send_command(f"show cable-diagnostics tdr interface {port}")
                
                length_match = re.search(r"(\d+)\s*\+/-\s*\d+\s*m", tdr_output)
                if length_match:
                    cable_info = f"~{length_match.group(1)} meters (TDR Check Complete)"
                else:
                    cable_info = "TDR triggered (check switch CLI for pair details)"

    except Exception as e:
        return "Connection Failed", str(e)

    return port, cable_info


def main():
    parser = argparse.ArgumentParser(description="Network Camera Monitor & Switch Diagnostic Tool")
    parser.add_argument("--camera-ip", required=True, help="Target IP Camera address")
    parser.add_argument("--switch-ip", required=True, help="Connected Switch IP address")
    parser.add_argument("--user", default="admin", help="Switch SSH username")
    parser.add_argument("--password", default="admin", help="Switch SSH password")
    parser.add_argument("--device-type", default="cisco_ios", help="Netmiko device type (e.g., cisco_ios, huawei)")

    args = parser.parse_args()

    print(f"\n[*] Running diagnostics for camera {args.camera_ip}...\n")
    is_online, ping_status = ping_camera(args.camera_ip)
    mac_address = get_mac_from_arp(args.camera_ip) if is_online else None

    port, cable_status = check_switch_port_and_cable(
        args.switch_ip, args.user, args.password, mac_address, args.device_type
    )

    print(f"[+] Target Camera   : {args.camera_ip} (MAC: {mac_address or 'Unresolved'})")
    print(f"[+] Ping Status     : {ping_status}")
    print(f"[+] Connected Switch: {args.switch_ip}")
    print(f"[+] Switch Port     : {port}")
    print(f"[+] Cable Distance  : {cable_status}\n")


if __name__ == "__main__":
    main()
