"""
Data Collection Method (Batch Save Version)
Target: 100,000 Flows
Optimization: Saves to CSV every 5,000 records to prevent memory overflow.
"""
from ryu.base import app_manager
from ryu.controller import ofp_event
from ryu.controller.handler import CONFIG_DISPATCHER, MAIN_DISPATCHER
from ryu.controller.handler import set_ev_cls
from ryu.ofproto import ofproto_v1_3
from ryu.lib.packet import packet, ethernet, ipv4, tcp, udp, ether_types
from ryu.lib import hub
import csv
import os
import sys

class FlowDataCollector(app_manager.RyuApp):
    OFP_VERSIONS = [ofproto_v1_3.OFP_VERSION]
    _FLOW_LIMIT = 100000  # Target: 100,000 records
    _BATCH_SIZE = 5000    # Save every 5,000 records to release memory

    def __init__(self, *args, **kwargs):
        super(FlowDataCollector, self).__init__(*args, **kwargs)
        self.datapaths = {}
        self.mac_to_port = {}
        self.flow_counter = 0
        self.conflict_percentage = 10
        
        # Temporary buffer (stores only 5,000 records)
        self.batch_buffer = []
        
        self.csv_header = [
            'cookie', 'priority', 'src_mac', 'dst_mac',
            'src_ip', 'dst_ip', 'protocol', 'src_port', 'dst_port',
            'action', 'byte_count', 'packet_count',
            'hard_timeout', 'idle_timeout', 'duration_sec',
            'is_conflict', 'conflict_type'
        ]
        
        self.out_dir = "/home/cindy/Downloads"
        self.filename = os.path.join(self.out_dir, "dataset_100k_batch.csv")
        self.is_collection_finished = False
        
        # Initialize the CSV file (write the header and clear old data)
        self._init_csv_file()

    def _init_csv_file(self):
        try:
            with open(self.filename, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=self.csv_header)
                writer.writeheader()
            self.logger.info(f"Initialized CSV file at: {self.filename}")
        except Exception as e:
            self.logger.error(f"Failed to initialize CSV: {e}")

    @set_ev_cls(ofp_event.EventOFPSwitchFeatures, CONFIG_DISPATCHER)
    def switch_features_handler(self, ev):
        datapath = ev.msg.datapath
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser
        match = parser.OFPMatch()
        actions = [parser.OFPActionOutput(ofproto.OFPP_CONTROLLER,
                                          ofproto.OFPCML_NO_BUFFER)]
        self.add_flow(datapath, 0, match, actions)
        self.datapaths[datapath.id] = datapath
        self.logger.info("Switch %s connected. Batch Mode Ready.", datapath.id)

    def add_flow(self, datapath, priority, match, actions, buffer_id=None,
                 cookie=0, hard_timeout=0, idle_timeout=0):
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser
        inst = [parser.OFPInstructionActions(ofproto.OFPIT_APPLY_ACTIONS, actions)]
        if buffer_id is not None:
            mod = parser.OFPFlowMod(datapath=datapath, buffer_id=buffer_id,
                                    priority=priority, match=match,
                                    instructions=inst, cookie=cookie,
                                    hard_timeout=hard_timeout,
                                    idle_timeout=idle_timeout)
        else:
            mod = parser.OFPFlowMod(datapath=datapath,
                                    priority=priority, match=match,
                                    instructions=inst, cookie=cookie,
                                    hard_timeout=hard_timeout,
                                    idle_timeout=idle_timeout)
        datapath.send_msg(mod)

    @set_ev_cls(ofp_event.EventOFPPacketIn, MAIN_DISPATCHER)
    def packet_in_handler(self, ev):
        if self.is_collection_finished:
            return

        msg = ev.msg
        datapath = msg.datapath
        ofproto = datapath.ofproto
        parser = datapath.ofproto_parser
        in_port = msg.match.get('in_port', None)

        try:
            pkt = packet.Packet(msg.data)
            eth_protocols = pkt.get_protocols(ethernet.ethernet)
            if not eth_protocols: return
            eth = eth_protocols[0]
        except Exception:
            return

        dpid = datapath.id
        self.mac_to_port.setdefault(dpid, {})
        self.mac_to_port[dpid][eth.src] = in_port

        if eth.dst in self.mac_to_port[dpid]:
            out_port = self.mac_to_port[dpid][eth.dst]
        else:
            out_port = ofproto.OFPP_FLOOD

        if eth.ethertype == ether_types.ETH_TYPE_ARP:
            actions = [parser.OFPActionOutput(out_port)]
            data = None
            if msg.buffer_id == ofproto.OFP_NO_BUFFER:
                data = msg.data
            out = parser.OFPPacketOut(datapath=datapath, buffer_id=msg.buffer_id,
                                      in_port=in_port, actions=actions, data=data)
            datapath.send_msg(out)
            return

        ipv4_pkt = pkt.get_protocols(ipv4.ipv4)
        if not ipv4_pkt: return

        ipv4_pkt = ipv4_pkt[0]
        src_ip = ipv4_pkt.src; dst_ip = ipv4_pkt.dst; protocol = ipv4_pkt.proto
        src_port = dst_port = 0

        match_kwargs = {
            'in_port': in_port, 'eth_dst': eth.dst, 'eth_type': 0x0800,
            'ipv4_src': src_ip, 'ipv4_dst': dst_ip, 'ip_proto': protocol
        }

        if protocol == 6:  # TCP
            t = pkt.get_protocols(tcp.tcp)
            if t: src_port, dst_port = t[0].src_port, t[0].dst_port
            match_kwargs['tcp_src'] = src_port
            match_kwargs['tcp_dst'] = dst_port
        elif protocol == 17:  # UDP
            u = pkt.get_protocols(udp.udp)
            if u: src_port, dst_port = u[0].src_port, u[0].dst_port
            match_kwargs['udp_src'] = src_port
            match_kwargs['udp_dst'] = dst_port

        match = parser.OFPMatch(**match_kwargs)

        is_conflict_flag = (self.flow_counter % (100 // self.conflict_percentage)) == 0
        
        if is_conflict_flag and self.flow_counter < self._FLOW_LIMIT:
             flow_priority = 100
             flow_action_str = 'DROP'
             actions = [] 
             val_is_conflict = 1
             val_conflict_type = 'Simulated_Conflict' 
        else:
             flow_priority = 1
             flow_action_str = 'OUTPUT'
             actions = [parser.OFPActionOutput(out_port)]
             val_is_conflict = 0
             val_conflict_type = 'None'

        self.add_flow(datapath, priority=flow_priority, match=match, actions=actions,
                      cookie=self.flow_counter, hard_timeout=30, idle_timeout=10)
        
        # Record data to the temporary buffer
        flow_record = {
            'cookie': self.flow_counter, 'priority': flow_priority,
            'src_mac': eth.src, 'dst_mac': eth.dst,
            'src_ip': src_ip, 'dst_ip': dst_ip,
            'protocol': protocol, 'src_port': src_port, 'dst_port': dst_port,
            'action': flow_action_str, 'byte_count': 0, 'packet_count': 1,
            'hard_timeout': 30, 'idle_timeout': 10, 'duration_sec': 0,
            'is_conflict': val_is_conflict, 'conflict_type': val_conflict_type
        }
        self.batch_buffer.append(flow_record)
        self.flow_counter += 1
        
        # --- Key Modification: Save to file every 5,000 records and clear memory ---
        if len(self.batch_buffer) >= self._BATCH_SIZE:
            self.flush_batch()
        # ---------------------------------------------------------------------------

        if actions:
            data = None if msg.buffer_id == ofproto.OFP_NO_BUFFER else msg.data
            out = parser.OFPPacketOut(datapath=datapath, buffer_id=msg.buffer_id,
                                      in_port=in_port, actions=actions, data=data)
            datapath.send_msg(out)

        if self.flow_counter >= self._FLOW_LIMIT and not self.is_collection_finished:
            self.is_collection_finished = True
            # If there is remaining data, save it one last time
            if self.batch_buffer:
                self.flush_batch()
            self.logger.info("Limit reached (100k). All data saved. Shutting down.")
            sys.exit(0)

    def flush_batch(self):
        """Write the temporary buffer data to the CSV file and clear the buffer."""
        try:
            # Use 'a' (append) mode to write data
            with open(self.filename, 'a', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=self.csv_header)
                for flow in self.batch_buffer:
                    writer.writerow(flow)
            
            self.logger.info(f"Progress: Saved batch. Total Collected: {self.flow_counter} / {self._FLOW_LIMIT}")
            # Important: Clear the list to release memory
            self.batch_buffer = []
        except Exception as e:
            self.logger.error(f"Failed to write batch: {e}")