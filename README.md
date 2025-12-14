# Anomaly Detection with Machine Learning in SDN

Lightweight pipeline that collects OpenFlow flows via a Ryu controller, converts traffic to CSV, trains ML models to detect conflicts/anomalies, and generates reports/visualizations.

## Repository layout (important files)
- test data/data_collection_method_100000.py — Ryu app (batch save, 100k target)
- level4_conflict_classification.py — 7-class conflict classifier (Level 4)
- train_dt.py — Decision Tree training example
- compair.py — Paper vs. implementation comparison & visualization
- outputs/ — generated CSVs, charts, reports (create if missing)
- dataset_100k_batch.csv — example dataset (expected in `/home/cindy/Downloads/`)

## Quick start (Linux)
1. activate virtualenv:
   ```bash
   source /home/cindy/ryu-venv/bin/activate
   ```
2. start MongoDB:
   ```bash
   mongod --dbpath /home/cindy/mongodb-data
   ```
3. run the Ryu controller:
   ```bash
   ryu-manager --observe-links --verbose Topo_to_Mongo.py ofctl_rest.py
   ```
4. in a new terminal, generate traffic:
   ```bash
   sudo python3 /home/cindy/ryu-apps/traffic_generator.py
   ```
5. in another terminal, collect data (change IPs as needed):
   ```bash
   sudo python3 /home/cindy/ryu-apps/data_collector.py --controller-ip 127.0.0.1 --target-ip 10.0.0.1
   ```
6. convert PCAP to CSV:
   ```bash
   python3 /home/cindy/CICFlowMeter/main.py -r /home/cindy/captures/traffic.pcap
   ```
7. train ML model:
   ```bash
   python3 /home/cindy/ml-training/train_model.py --data /home/cindy/Downloads/dataset_100k_batch.csv
   ```
8. visualize results:
   ```bash
   python3 /home/cindy/ml-training/visualize_results.py --input /home/cindy/Downloads/results.csv
   ```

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
```