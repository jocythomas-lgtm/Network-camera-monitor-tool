Network Camera Monitor Tool

An open-source diagnostic utility designed for network engineers and CCTV maintainers to quickly identify connected switch ports, test device reachability, and estimate physical cable distances for IP cameras.

Overview

Troubleshooting large-scale IP camera deployments often requires jumping between multiple switch CLIs, VMS dashboards, and physical patch panels. This tool streamlines field diagnostics by combining layer-2 discovery, ICMP monitoring, and Time-Domain Reflectometry (TDR) cable diagnostics into a single workflow.

Key Features

• Switch Port Identification: Uses LLDP/CDP and MAC address table lookups to pinpoint the exact switch IP and physical interface a camera is connected to.
• Automated Ping & Latency Testing: Runs continuous or batch ICMP ping checks across camera subnets to detect packet loss, jitter, or offline devices.
• Approximate Cable Distance: Queries switch TDR (Time-Domain Reflectometry) diagnostics via SNMP/SSH to estimate Ethernet cable length and detect pair faults (open/short circuits).
• Bulk Subnet Scanning: Supports scanning entire VLANs or IP ranges to map cameras in bulk.

Prerequisites

• Python 3.8 or higher
• Managed network switches with LLDP/CDP and TDR cable diagnostics enabled
• SNMPv2c/v3 or SSH read access to target network switches

Installation

1. Clone the repository:bash
git clone https://github.com/jocythomas-lgtm/Network-camera-monitor-tool.git
cd Network-camera-monitor-tool
Use code with caution.
2. Install the required dependencies:bash
pip install -r requirements.txt
Use code with caution.

Usage

Run a diagnostic check against a specific camera IP address:
bash
python monitor.py --camera-ip 192.168.10.55 --switch-ip 192.168.10.1
Use code with caution.

Example Output

text
[+] Target Camera   : 192.168.10.55 (MAC: 00:1A:2B:3C:4D:5E)
[+] Ping Status     : ONLINE (Avg: 1.4ms, Loss: 0%)
[+] Connected Switch: Core-SW-01 (192.168.10.1)
[+] Switch Port     : GigabitEthernet1/0/24
[+] Cable Distance  : ~42 meters (Status: Normal / All pairs OK)
Use code with caution.

Roadmap

• [ ] Add ONVIF device discovery integration
• [ ] Support bulk CSV export for site audit reports
• [ ] Add PoE power draw monitoring per switch port
• [ ] Web-based dashboard UI for real-time status tracking

Contributing

Contributions, bug reports, and feature requests are welcome! Feel free to open an issue or submit a pull request to help improve multi-vendor switch support.

License

This project is licensed under the MIT License - see the LICENSE file for details.
