# Anomaly Detection Using Machine Learning in SDN

![Topology](https://user-images.githubusercontent.com/84791557/132374979-7656ab1b-baab-4ead-ba1f-72405f73b5a7.png)

## Tools Used
- **Mininet**: Network topology simulator, accessible via Python API. [Download Mininet](https://github.com/mininet/mininet)
- **Ryu SDN Controller**: OpenFlow controller for SDN. [Download Ryu](https://github.com/faucetsdn/ryu)
- **Wireshark**: Packet capture tool to export PCAP files. [Download Wireshark](https://www.wireshark.org/)
- **MongoDB**: Database to store topology information. [Download MongoDB](https://www.mongodb.com/)
- **CICFlowMeter**: Feature extractor for PCAP files, exports data as CSV. [Download CICFlowMeter](https://github.com/ahlashkari/CICFlowMeter)

---

## Environment Setup

### 1. Shared Folder Setup
Configure a shared folder (e.g., using VirtualBox) between the Mininet server and the controller's server.

### 2. Run the Ryu Controller
Start the controller application:

```bash
ryu-manager --observe-links --verbose Topo_to_Mongo.py ofctl_rest.py