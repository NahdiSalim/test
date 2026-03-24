"""
Synthetic Telecom Network KPI Data Generator
Generates realistic network performance data covering 7 problem scenarios
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

np.random.seed(42)
random.seed(42)

class TelecomDataGenerator:
    def __init__(self, num_samples=10000):
        self.num_samples = num_samples
        self.cell_ids = [f"Cell_{i:03d}" for i in range(1, 51)]
        self.start_date = datetime(2026, 1, 1)
        
    def generate_timestamp(self, idx):
        """Generate timestamps with 15-minute intervals, ending at current time"""
        # End at current time for recent data visibility
        end_date = datetime.now()
        total_duration = timedelta(minutes=idx * 15)
        start_date = end_date - timedelta(minutes=(self.num_samples - 1) * 15)
        return start_date + timedelta(minutes=idx * 15)
    
    def get_hour_of_day(self, timestamp):
        """Extract hour for busy hour detection"""
        return timestamp.hour
    
    def generate_normal_record(self, timestamp, cell_id):
        """Generate normal network performance"""
        hour = self.get_hour_of_day(timestamp)
        
        # Normal baseline with some variation
        rsrp = np.random.uniform(-90, -70)
        sinr = np.random.uniform(15, 25)
        prb_ul = np.random.uniform(25, 45)
        prb_dl = np.random.uniform(30, 50)
        throughput_dl = np.random.uniform(50, 150)
        throughput_ul = np.random.uniform(10, 30)
        latency = np.random.uniform(10, 30)
        call_drop_rate = np.random.uniform(0, 0.8)
        ho_success_rate = np.random.uniform(95, 99.5)
        mos = np.random.uniform(3.8, 4.5)
        bler_ul = np.random.uniform(0.5, 2)
        bler_dl = np.random.uniform(0.5, 2)
        cqi = np.random.uniform(12, 15)
        rlc_retrans = np.random.uniform(0.5, 2)
        
        return {
            'timestamp': timestamp,
            'cell_id': cell_id,
            'RSRP': rsrp,
            'SINR': sinr,
            'PRB_UL': prb_ul,
            'PRB_DL': prb_dl,
            'throughput_DL': throughput_dl,
            'throughput_UL': throughput_ul,
            'latency_ms': latency,
            'call_drop_rate': call_drop_rate,
            'handover_success_rate': ho_success_rate,
            'MOS': mos,
            'BLER_UL': bler_ul,
            'BLER_DL': bler_dl,
            'CQI': cqi,
            'RLC_retransmissions': rlc_retrans,
            'hour': hour,
            'issue_type': 'Normal',
            'severity': 'NONE'
        }
    
    def generate_call_drop(self, timestamp, cell_id):
        """Scenario 1: Call Drop / Call Fail"""
        hour = self.get_hour_of_day(timestamp)
        
        rsrp = np.random.uniform(-120, -110)
        sinr = np.random.uniform(0, 5)
        prb_ul = np.random.uniform(40, 70)
        prb_dl = np.random.uniform(45, 75)
        throughput_dl = np.random.uniform(5, 20)
        throughput_ul = np.random.uniform(1, 5)
        latency = np.random.uniform(50, 150)
        call_drop_rate = np.random.uniform(5, 15)
        ho_success_rate = np.random.uniform(70, 84)
        mos = np.random.uniform(1.5, 2.5)
        bler_ul = np.random.uniform(5, 15)
        bler_dl = np.random.uniform(5, 15)
        cqi = np.random.uniform(3, 7)
        rlc_retrans = np.random.uniform(5, 15)
        
        return {
            'timestamp': timestamp,
            'cell_id': cell_id,
            'RSRP': rsrp,
            'SINR': sinr,
            'PRB_UL': prb_ul,
            'PRB_DL': prb_dl,
            'throughput_DL': throughput_dl,
            'throughput_UL': throughput_ul,
            'latency_ms': latency,
            'call_drop_rate': call_drop_rate,
            'handover_success_rate': ho_success_rate,
            'MOS': mos,
            'BLER_UL': bler_ul,
            'BLER_DL': bler_dl,
            'CQI': cqi,
            'RLC_retransmissions': rlc_retrans,
            'hour': hour,
            'issue_type': 'Call Drop',
            'severity': 'HIGH'
        }
    
    def generate_low_mos(self, timestamp, cell_id):
        """Scenario 2: Low Voice Quality (MOS faible)"""
        hour = self.get_hour_of_day(timestamp)
        
        rsrp = np.random.uniform(-105, -95)
        sinr = np.random.uniform(5, 10)
        prb_ul = np.random.uniform(75, 95)
        prb_dl = np.random.uniform(80, 95)
        throughput_dl = np.random.uniform(15, 40)
        throughput_ul = np.random.uniform(3, 10)
        latency = np.random.uniform(40, 80)
        call_drop_rate = np.random.uniform(2, 5)
        ho_success_rate = np.random.uniform(85, 92)
        mos = np.random.uniform(1.8, 2.8)
        bler_ul = np.random.uniform(8, 20)
        bler_dl = np.random.uniform(8, 20)
        cqi = np.random.uniform(5, 9)
        rlc_retrans = np.random.uniform(3, 8)
        
        return {
            'timestamp': timestamp,
            'cell_id': cell_id,
            'RSRP': rsrp,
            'SINR': sinr,
            'PRB_UL': prb_ul,
            'PRB_DL': prb_dl,
            'throughput_DL': throughput_dl,
            'throughput_UL': throughput_ul,
            'latency_ms': latency,
            'call_drop_rate': call_drop_rate,
            'handover_success_rate': ho_success_rate,
            'MOS': mos,
            'BLER_UL': bler_ul,
            'BLER_DL': bler_dl,
            'CQI': cqi,
            'RLC_retransmissions': rlc_retrans,
            'hour': hour,
            'issue_type': 'Low MOS',
            'severity': 'MEDIUM'
        }
    
    def generate_low_throughput(self, timestamp, cell_id):
        """Scenario 3: Low Throughput"""
        hour = self.get_hour_of_day(timestamp)
        
        rsrp = np.random.uniform(-100, -85)
        sinr = np.random.uniform(3, 9)
        prb_ul = np.random.uniform(70, 85)
        prb_dl = np.random.uniform(75, 90)
        throughput_dl = np.random.uniform(5, 25)
        throughput_ul = np.random.uniform(1, 8)
        latency = np.random.uniform(35, 70)
        call_drop_rate = np.random.uniform(1, 3)
        ho_success_rate = np.random.uniform(88, 95)
        mos = np.random.uniform(2.5, 3.5)
        bler_ul = np.random.uniform(3, 8)
        bler_dl = np.random.uniform(3, 8)
        cqi = np.random.uniform(4, 8)
        rlc_retrans = np.random.uniform(2, 6)
        
        return {
            'timestamp': timestamp,
            'cell_id': cell_id,
            'RSRP': rsrp,
            'SINR': sinr,
            'PRB_UL': prb_ul,
            'PRB_DL': prb_dl,
            'throughput_DL': throughput_dl,
            'throughput_UL': throughput_ul,
            'latency_ms': latency,
            'call_drop_rate': call_drop_rate,
            'handover_success_rate': ho_success_rate,
            'MOS': mos,
            'BLER_UL': bler_ul,
            'BLER_DL': bler_dl,
            'CQI': cqi,
            'RLC_retransmissions': rlc_retrans,
            'hour': hour,
            'issue_type': 'Low Throughput',
            'severity': 'MEDIUM'
        }
    
    def generate_high_latency(self, timestamp, cell_id):
        """Scenario 4: High Latency"""
        hour = self.get_hour_of_day(timestamp)
        
        rsrp = np.random.uniform(-95, -75)
        sinr = np.random.uniform(10, 18)
        prb_ul = np.random.uniform(50, 75)
        prb_dl = np.random.uniform(55, 80)
        throughput_dl = np.random.uniform(30, 60)
        throughput_ul = np.random.uniform(5, 15)
        latency = np.random.uniform(80, 200)
        call_drop_rate = np.random.uniform(0.5, 2)
        ho_success_rate = np.random.uniform(90, 96)
        mos = np.random.uniform(2.8, 3.5)
        bler_ul = np.random.uniform(2, 5)
        bler_dl = np.random.uniform(2, 5)
        cqi = np.random.uniform(8, 12)
        rlc_retrans = np.random.uniform(10, 25)
        
        return {
            'timestamp': timestamp,
            'cell_id': cell_id,
            'RSRP': rsrp,
            'SINR': sinr,
            'PRB_UL': prb_ul,
            'PRB_DL': prb_dl,
            'throughput_DL': throughput_dl,
            'throughput_UL': throughput_ul,
            'latency_ms': latency,
            'call_drop_rate': call_drop_rate,
            'handover_success_rate': ho_success_rate,
            'MOS': mos,
            'BLER_UL': bler_ul,
            'BLER_DL': bler_dl,
            'CQI': cqi,
            'RLC_retransmissions': rlc_retrans,
            'hour': hour,
            'issue_type': 'High Latency',
            'severity': 'MEDIUM'
        }
    
    def generate_session_drop(self, timestamp, cell_id):
        """Scenario 5: Session Data Drop"""
        hour = self.get_hour_of_day(timestamp)
        
        rsrp = np.random.uniform(-118, -110)
        sinr = np.random.uniform(2, 8)
        prb_ul = np.random.uniform(45, 70)
        prb_dl = np.random.uniform(50, 75)
        throughput_dl = np.random.uniform(8, 25)
        throughput_ul = np.random.uniform(2, 8)
        latency = np.random.uniform(45, 100)
        call_drop_rate = np.random.uniform(3, 8)
        ho_success_rate = np.random.uniform(75, 87)
        mos = np.random.uniform(2.0, 3.0)
        bler_ul = np.random.uniform(4, 10)
        bler_dl = np.random.uniform(4, 10)
        cqi = np.random.uniform(4, 8)
        rlc_retrans = np.random.uniform(4, 10)
        
        return {
            'timestamp': timestamp,
            'cell_id': cell_id,
            'RSRP': rsrp,
            'SINR': sinr,
            'PRB_UL': prb_ul,
            'PRB_DL': prb_dl,
            'throughput_DL': throughput_dl,
            'throughput_UL': throughput_ul,
            'latency_ms': latency,
            'call_drop_rate': call_drop_rate,
            'handover_success_rate': ho_success_rate,
            'MOS': mos,
            'BLER_UL': bler_ul,
            'BLER_DL': bler_dl,
            'CQI': cqi,
            'RLC_retransmissions': rlc_retrans,
            'hour': hour,
            'issue_type': 'Session Drop',
            'severity': 'HIGH'
        }
    
    def generate_handover_failure(self, timestamp, cell_id):
        """Scenario 6: Handover Failure"""
        hour = self.get_hour_of_day(timestamp)
        
        rsrp = np.random.uniform(-98, -80)
        sinr = np.random.uniform(8, 15)
        prb_ul = np.random.uniform(35, 60)
        prb_dl = np.random.uniform(40, 65)
        throughput_dl = np.random.uniform(25, 55)
        throughput_ul = np.random.uniform(5, 15)
        latency = np.random.uniform(30, 60)
        call_drop_rate = np.random.uniform(2, 6)
        ho_success_rate = np.random.uniform(65, 80)
        mos = np.random.uniform(2.5, 3.5)
        bler_ul = np.random.uniform(2, 6)
        bler_dl = np.random.uniform(2, 6)
        cqi = np.random.uniform(7, 11)
        rlc_retrans = np.random.uniform(3, 7)
        
        return {
            'timestamp': timestamp,
            'cell_id': cell_id,
            'RSRP': rsrp,
            'SINR': sinr,
            'PRB_UL': prb_ul,
            'PRB_DL': prb_dl,
            'throughput_DL': throughput_dl,
            'throughput_UL': throughput_ul,
            'latency_ms': latency,
            'call_drop_rate': call_drop_rate,
            'handover_success_rate': ho_success_rate,
            'MOS': mos,
            'BLER_UL': bler_ul,
            'BLER_DL': bler_dl,
            'CQI': cqi,
            'RLC_retransmissions': rlc_retrans,
            'hour': hour,
            'issue_type': 'Handover Failure',
            'severity': 'HIGH'
        }
    
    def generate_capacity_issue(self, timestamp, cell_id):
        """Scenario 7: Capacity Problem (busy hour)"""
        hour = self.get_hour_of_day(timestamp)
        
        # Capacity issues more severe during busy hours
        if hour in [17, 18, 19, 20, 21]:
            prb_severity = 1.2
        else:
            prb_severity = 1.0
        
        rsrp = np.random.uniform(-90, -75)
        sinr = np.random.uniform(10, 18)
        prb_ul = np.random.uniform(85, 98) * prb_severity
        prb_dl = np.random.uniform(87, 99) * prb_severity
        prb_ul = min(prb_ul, 100)
        prb_dl = min(prb_dl, 100)
        throughput_dl = np.random.uniform(10, 30)
        throughput_ul = np.random.uniform(2, 8)
        latency = np.random.uniform(40, 90)
        call_drop_rate = np.random.uniform(1.5, 4)
        ho_success_rate = np.random.uniform(85, 92)
        mos = np.random.uniform(2.5, 3.5)
        bler_ul = np.random.uniform(3, 8)
        bler_dl = np.random.uniform(3, 8)
        cqi = np.random.uniform(6, 10)
        rlc_retrans = np.random.uniform(3, 8)
        
        severity = 'CRITICAL' if hour in [17, 18, 19, 20, 21] else 'HIGH'
        
        return {
            'timestamp': timestamp,
            'cell_id': cell_id,
            'RSRP': rsrp,
            'SINR': sinr,
            'PRB_UL': prb_ul,
            'PRB_DL': prb_dl,
            'throughput_DL': throughput_dl,
            'throughput_UL': throughput_ul,
            'latency_ms': latency,
            'call_drop_rate': call_drop_rate,
            'handover_success_rate': ho_success_rate,
            'MOS': mos,
            'BLER_UL': bler_ul,
            'BLER_DL': bler_dl,
            'CQI': cqi,
            'RLC_retransmissions': rlc_retrans,
            'hour': hour,
            'issue_type': 'Capacity Problem',
            'severity': severity
        }
    
    def generate_dataset(self):
        """Generate complete dataset with all scenarios"""
        
        # Distribution of scenarios (40% normal, 60% issues - for demo visibility)
        scenario_weights = {
            'normal': 0.40,
            'call_drop': 0.12,
            'low_mos': 0.10,
            'low_throughput': 0.10,
            'high_latency': 0.12,
            'session_drop': 0.08,
            'handover_failure': 0.06,
            'capacity': 0.02
        }
        
        scenarios = list(scenario_weights.keys())
        weights = list(scenario_weights.values())
        
        data = []
        
        for idx in range(self.num_samples):
            timestamp = self.generate_timestamp(idx)
            cell_id = random.choice(self.cell_ids)
            scenario = random.choices(scenarios, weights=weights)[0]
            
            if scenario == 'normal':
                record = self.generate_normal_record(timestamp, cell_id)
            elif scenario == 'call_drop':
                record = self.generate_call_drop(timestamp, cell_id)
            elif scenario == 'low_mos':
                record = self.generate_low_mos(timestamp, cell_id)
            elif scenario == 'low_throughput':
                record = self.generate_low_throughput(timestamp, cell_id)
            elif scenario == 'high_latency':
                record = self.generate_high_latency(timestamp, cell_id)
            elif scenario == 'session_drop':
                record = self.generate_session_drop(timestamp, cell_id)
            elif scenario == 'handover_failure':
                record = self.generate_handover_failure(timestamp, cell_id)
            elif scenario == 'capacity':
                record = self.generate_capacity_issue(timestamp, cell_id)
            
            data.append(record)
        
        df = pd.DataFrame(data)
        df = df.sort_values('timestamp').reset_index(drop=True)
        
        return df
    
    def generate_summary_stats(self, df):
        """Generate summary statistics"""
        print("\n" + "="*60)
        print("SYNTHETIC TELECOM DATASET GENERATION COMPLETE")
        print("="*60)
        print(f"\nTotal Records: {len(df):,}")
        print(f"Date Range: {df['timestamp'].min()} to {df['timestamp'].max()}")
        print(f"Number of Cells: {df['cell_id'].nunique()}")
        print(f"\nIssue Type Distribution:")
        print(df['issue_type'].value_counts())
        print(f"\nSeverity Distribution:")
        print(df['severity'].value_counts())
        
        print(f"\nKPI Ranges:")
        print(f"  RSRP: {df['RSRP'].min():.1f} to {df['RSRP'].max():.1f} dBm")
        print(f"  SINR: {df['SINR'].min():.1f} to {df['SINR'].max():.1f} dB")
        print(f"  PRB_DL: {df['PRB_DL'].min():.1f}% to {df['PRB_DL'].max():.1f}%")
        print(f"  Throughput DL: {df['throughput_DL'].min():.1f} to {df['throughput_DL'].max():.1f} Mbps")
        print(f"  MOS: {df['MOS'].min():.1f} to {df['MOS'].max():.1f}")
        print(f"  Latency: {df['latency_ms'].min():.1f} to {df['latency_ms'].max():.1f} ms")
        print("="*60 + "\n")


if __name__ == "__main__":
    print("Starting Synthetic Telecom KPI Data Generation...")
    
    generator = TelecomDataGenerator(num_samples=20000)
    df = generator.generate_dataset()
    
    # Save to CSV
    output_path = '../data/synthetic/network_kpis_synthetic.csv'
    df.to_csv(output_path, index=False)
    print(f"Dataset saved to: {output_path}")
    
    # Generate summary
    generator.generate_summary_stats(df)
    
    # Save sample for inspection
    sample_path = '../data/synthetic/sample_records.csv'
    df.sample(100).to_csv(sample_path, index=False)
    print(f"Sample (100 records) saved to: {sample_path}")
