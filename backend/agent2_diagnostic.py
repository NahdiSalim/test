"""
Agent 2: Autonomous Diagnostic Worker
Real-time KPI monitoring, anomaly detection, and alert generation
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import List, Dict, Optional
import joblib
import os
import json


class DiagnosticAgent:
    """
    Agent 2: Diagnostic Worker
    Monitors KPIs, detects issues, generates alerts automatically
    """
    
    def __init__(self, data_path='../data/processed/network_kpis_full.csv'):
        self.data_path = data_path
        self.alerts = []
        self.models = {}
        
        self.thresholds = {
            'RSRP': {'critical': -110, 'poor': -100, 'fair': -90, 'good': -80},
            'SINR': {'critical': 5, 'poor': 10, 'fair': 15, 'good': 20},
            'PRB': {'normal': 70, 'moderate': 85, 'high': 95},
            'MOS': {'bad': 2.5, 'poor': 3.0, 'fair': 3.5, 'good': 4.0},
            'throughput_DL': {'critical': 10, 'poor': 25, 'fair': 50},
            'latency_ms': {'good': 40, 'fair': 80, 'poor': 150},
            'call_drop_rate': {'normal': 1, 'moderate': 3, 'high': 5},
            'handover_success_rate': {'critical': 85, 'poor': 90, 'fair': 95, 'good': 98},
            'BLER': {'normal': 2, 'moderate': 5, 'high': 10}
        }
        
        self.load_models()
    
    def load_models(self):
        """Load trained ML models if available"""
        model_dir = '../models/'
        model_files = {
            'anomaly_detector': 'anomaly_detector.pkl',
            'sla_predictor': 'sla_predictor.pkl',
            'zone_scorer': 'zone_scorer.pkl'
        }
        
        for model_name, filename in model_files.items():
            model_path = os.path.join(model_dir, filename)
            if os.path.exists(model_path):
                try:
                    self.models[model_name] = joblib.load(model_path)
                    print(f"✓ Loaded model: {model_name}")
                except Exception as e:
                    print(f"⚠ Error loading {model_name}: {e}")
    
    def load_data(self) -> Optional[pd.DataFrame]:
        """Load KPI data for analysis"""
        try:
            df = pd.read_csv(self.data_path)
            df['timestamp'] = pd.to_datetime(df['timestamp'])
            return df
        except FileNotFoundError:
            print(f"⚠ Data file not found: {self.data_path}")
            return None
    
    def detect_call_drop(self, row: pd.Series) -> Optional[Dict]:
        """Detect call drop issues"""
        if (row['RSRP'] < self.thresholds['RSRP']['critical'] and 
            row['handover_success_rate'] < self.thresholds['handover_success_rate']['critical']):
            
            return {
                'issue_type': 'Call Drop',
                'severity': 'HIGH',
                'cell_id': row['cell_id'],
                'timestamp': row['timestamp'],
                'kpis': {
                    'RSRP': row['RSRP'],
                    'SINR': row['SINR'],
                    'HO_success_rate': row['handover_success_rate']
                },
                'causes': [
                    'Mauvais niveau signal (RSRP < -110 dBm)',
                    'Taux de succès handover faible (< 85%)',
                    'Possible overshooting ou mauvais voisinage'
                ],
                'recommendations': [
                    'Optimiser tilt mécanique/électrique',
                    'Ajuster puissance cellule',
                    'Vérifier et optimiser liste voisins',
                    'Analyser paramètres handover'
                ],
                'priority': 1
            }
        return None
    
    def detect_low_mos(self, row: pd.Series) -> Optional[Dict]:
        """Detect low voice quality"""
        if (row['MOS'] < self.thresholds['MOS']['poor'] and 
            row['BLER_UL'] > self.thresholds['BLER']['moderate']):
            
            return {
                'issue_type': 'Low MOS (Voice Quality)',
                'severity': 'MEDIUM',
                'cell_id': row['cell_id'],
                'timestamp': row['timestamp'],
                'kpis': {
                    'MOS': row['MOS'],
                    'BLER_UL': row['BLER_UL'],
                    'BLER_DL': row['BLER_DL'],
                    'PRB_DL': row['PRB_DL']
                },
                'causes': [
                    f'MOS faible ({row["MOS"]:.2f} < 3.0)',
                    f'BLER élevé ({row["BLER_UL"]:.1f}% uplink)',
                    'Possibles interférences ou congestion PRB'
                ],
                'recommendations': [
                    'Activer AMR adaptatif',
                    'Optimiser puissance UL',
                    'Ajuster scheduler priorité VoLTE',
                    'Vérifier couverture indoor'
                ],
                'priority': 2
            }
        return None
    
    def detect_low_throughput(self, row: pd.Series) -> Optional[Dict]:
        """Detect low throughput issues"""
        if (row['throughput_DL'] < self.thresholds['throughput_DL']['poor'] and 
            row['SINR'] < self.thresholds['SINR']['poor']):
            
            return {
                'issue_type': 'Low Throughput',
                'severity': 'MEDIUM',
                'cell_id': row['cell_id'],
                'timestamp': row['timestamp'],
                'kpis': {
                    'throughput_DL': row['throughput_DL'],
                    'SINR': row['SINR'],
                    'CQI': row['CQI'],
                    'PRB_DL': row['PRB_DL']
                },
                'causes': [
                    f'Débit DL faible ({row["throughput_DL"]:.1f} Mbps)',
                    f'SINR faible ({row["SINR"]:.1f} dB)',
                    'Possibles interférences ou congestion'
                ],
                'recommendations': [
                    'Optimiser tilt antenne',
                    'Activer Carrier Aggregation (CA)',
                    'Vérifier configuration MIMO',
                    'Optimiser paramètres CQI'
                ],
                'priority': 2
            }
        return None
    
    def detect_high_latency(self, row: pd.Series) -> Optional[Dict]:
        """Detect high latency issues"""
        if (row['latency_ms'] > self.thresholds['latency_ms']['poor'] and 
            row['RLC_retransmissions'] > 10):
            
            return {
                'issue_type': 'High Latency',
                'severity': 'MEDIUM',
                'cell_id': row['cell_id'],
                'timestamp': row['timestamp'],
                'kpis': {
                    'latency_ms': row['latency_ms'],
                    'RLC_retransmissions': row['RLC_retransmissions']
                },
                'causes': [
                    f'Latence élevée ({row["latency_ms"]:.0f} ms)',
                    'Retransmissions RLC excessives',
                    'Possible congestion transport ou bufferbloat'
                ],
                'recommendations': [
                    'Optimiser buffers réseau',
                    'Vérifier routage IP',
                    'Vérifier configuration MTU',
                    'Optimiser scheduling',
                    'Considérer local breakout'
                ],
                'priority': 2
            }
        return None
    
    def detect_session_drop(self, row: pd.Series) -> Optional[Dict]:
        """Detect session drop issues"""
        if row['RSRP'] < -115 and row['handover_success_rate'] < 90:
            
            return {
                'issue_type': 'Session Drop',
                'severity': 'HIGH',
                'cell_id': row['cell_id'],
                'timestamp': row['timestamp'],
                'kpis': {
                    'RSRP': row['RSRP'],
                    'handover_success_rate': row['handover_success_rate']
                },
                'causes': [
                    'Coverage hole détecté (RSRP < -115 dBm)',
                    'Handover inter-fréquence problématique',
                    'Possible ERAB drop'
                ],
                'recommendations': [
                    'Optimiser seuils handover',
                    'Ajuster timer T310',
                    'Considérer ajout cellule 800 MHz',
                    'Analyser drive test logs (événements L3)'
                ],
                'priority': 1
            }
        return None
    
    def detect_handover_failure(self, row: pd.Series) -> Optional[Dict]:
        """Detect handover failure issues"""
        if row['handover_success_rate'] < self.thresholds['handover_success_rate']['critical']:
            
            return {
                'issue_type': 'Handover Failure',
                'severity': 'HIGH',
                'cell_id': row['cell_id'],
                'timestamp': row['timestamp'],
                'kpis': {
                    'handover_success_rate': row['handover_success_rate'],
                    'RSRP': row['RSRP']
                },
                'causes': [
                    f'Taux succès HO très faible ({row["handover_success_rate"]:.1f}%)',
                    'Possible mauvaise définition voisins',
                    'Possible overshooting cell ou confusion PCI'
                ],
                'recommendations': [
                    'Vérifier et nettoyer plan PCI',
                    'Optimiser A3 offset',
                    'Ajuster TTT (Time-To-Trigger)',
                    'Auditer relations de voisinage'
                ],
                'priority': 1
            }
        return None
    
    def detect_capacity_issue(self, row: pd.Series) -> Optional[Dict]:
        """Detect capacity issues"""
        prb_max = max(row['PRB_UL'], row['PRB_DL'])
        is_busy_hour = row['hour'] in [17, 18, 19, 20, 21]
        
        if prb_max > self.thresholds['PRB']['moderate']:
            severity = 'CRITICAL' if (is_busy_hour and prb_max > 90) else 'HIGH'
            
            return {
                'issue_type': 'Capacity Problem',
                'severity': severity,
                'cell_id': row['cell_id'],
                'timestamp': row['timestamp'],
                'kpis': {
                    'PRB_UL': row['PRB_UL'],
                    'PRB_DL': row['PRB_DL'],
                    'throughput_DL': row['throughput_DL'],
                    'hour': row['hour']
                },
                'causes': [
                    f'PRB congestion sévère (DL: {row["PRB_DL"]:.1f}%, UL: {row["PRB_UL"]:.1f}%)',
                    'Capacité insuffisante' + (' pendant busy hour' if is_busy_hour else ''),
                    'Dégradation débit probable'
                ],
                'recommendations': [
                    'URGENT: Ajouter carrier',
                    'Activer Carrier Aggregation (CA)',
                    'Considérer sectorisation 3 → 6',
                    'Activer Massive MIMO',
                    'Implémenter load balancing inter-cellule'
                ],
                'priority': 0 if severity == 'CRITICAL' else 1
            }
        return None
    
    def analyze_record(self, row: pd.Series) -> List[Dict]:
        """Analyze a single record for all potential issues"""
        alerts = []
        
        detectors = [
            self.detect_call_drop,
            self.detect_low_mos,
            self.detect_low_throughput,
            self.detect_high_latency,
            self.detect_session_drop,
            self.detect_handover_failure,
            self.detect_capacity_issue
        ]
        
        for detector in detectors:
            alert = detector(row)
            if alert:
                alerts.append(alert)
        
        return alerts
    
    def analyze_batch(self, df: pd.DataFrame, time_window_hours: int = 1) -> List[Dict]:
        """Analyze recent records within time window"""
        if 'timestamp' not in df.columns:
            print("⚠ No timestamp column found")
            return []
        
        latest_time = df['timestamp'].max()
        cutoff_time = latest_time - timedelta(hours=time_window_hours)
        
        recent_df = df[df['timestamp'] >= cutoff_time]
        
        print(f"\nAnalyzing {len(recent_df)} records from last {time_window_hours} hour(s)...")
        
        all_alerts = []
        for idx, row in recent_df.iterrows():
            alerts = self.analyze_record(row)
            all_alerts.extend(alerts)
        
        all_alerts.sort(key=lambda x: x['priority'])
        
        return all_alerts
    
    def get_latest_alerts(self, n: int = 20) -> List[Dict]:
        """Get most recent alerts"""
        df = self.load_data()
        if df is None:
            return []
        
        alerts = self.analyze_batch(df, time_window_hours=1)
        return alerts[:n]
    
    def get_cell_status(self, cell_id: str) -> Dict:
        """Get current status of a specific cell"""
        df = self.load_data()
        if df is None:
            return {'error': 'Data not available'}
        
        cell_data = df[df['cell_id'] == cell_id]
        if cell_data.empty:
            return {'error': f'Cell {cell_id} not found'}
        
        latest_record = cell_data.iloc[-1]
        
        alerts = self.analyze_record(latest_record)
        
        status = 'NORMAL' if not alerts else alerts[0]['severity']
        
        return {
            'cell_id': cell_id,
            'status': status,
            'last_update': str(latest_record['timestamp']),
            'kpis': {
                'RSRP': float(latest_record['RSRP']),
                'SINR': float(latest_record['SINR']),
                'PRB_DL': float(latest_record['PRB_DL']),
                'PRB_UL': float(latest_record['PRB_UL']),
                'throughput_DL': float(latest_record['throughput_DL']),
                'MOS': float(latest_record['MOS']),
                'latency_ms': float(latest_record['latency_ms']),
                'handover_success_rate': float(latest_record['handover_success_rate'])
            },
            'alerts': alerts
        }
    
    def get_realtime_kpis(self, limit: int = 100) -> List[Dict]:
        """Get recent KPI measurements for dashboard"""
        df = self.load_data()
        if df is None:
            return []
        
        recent = df.tail(limit)
        
        kpis = []
        for _, row in recent.iterrows():
            kpis.append({
                'timestamp': str(row['timestamp']),
                'cell_id': row['cell_id'],
                'RSRP': float(row['RSRP']),
                'SINR': float(row['SINR']),
                'PRB_DL': float(row['PRB_DL']),
                'throughput_DL': float(row['throughput_DL']),
                'MOS': float(row['MOS']),
                'latency_ms': float(row['latency_ms'])
            })
        
        return kpis
    
    def generate_summary_report(self) -> Dict:
        """Generate summary diagnostic report"""
        df = self.load_data()
        if df is None:
            return {'error': 'Data not available'}
        
        alerts = self.analyze_batch(df, time_window_hours=24)
        
        critical_alerts = [a for a in alerts if a['severity'] == 'CRITICAL']
        high_alerts = [a for a in alerts if a['severity'] == 'HIGH']
        medium_alerts = [a for a in alerts if a['severity'] == 'MEDIUM']
        
        issue_counts = {}
        for alert in alerts:
            issue_type = alert['issue_type']
            issue_counts[issue_type] = issue_counts.get(issue_type, 0) + 1
        
        cells_with_issues = set([a['cell_id'] for a in alerts])
        
        return {
            'timestamp': str(datetime.now()),
            'total_alerts': len(alerts),
            'critical': len(critical_alerts),
            'high': len(high_alerts),
            'medium': len(medium_alerts),
            'cells_monitored': int(df['cell_id'].nunique()),
            'cells_with_issues': len(cells_with_issues),
            'issue_breakdown': issue_counts,
            'top_alerts': alerts[:10]
        }
    
    def run_diagnostics(self):
        """Main diagnostic routine - run periodically"""
        print("="*70)
        print("AGENT 2: AUTONOMOUS DIAGNOSTIC SCAN")
        print("="*70)
        print(f"Scan time: {datetime.now()}")
        
        df = self.load_data()
        if df is None:
            print("✗ Cannot run diagnostics without data")
            return
        
        alerts = self.analyze_batch(df, time_window_hours=1)
        
        if not alerts:
            print("\n✓ No issues detected - All systems nominal")
            return
        
        print(f"\n⚠ Detected {len(alerts)} alerts:\n")
        
        severity_counts = {}
        for alert in alerts:
            severity_counts[alert['severity']] = severity_counts.get(alert['severity'], 0) + 1
        
        for severity, count in sorted(severity_counts.items()):
            print(f"  {severity}: {count} alerts")
        
        print("\nTop Priority Alerts:")
        print("-" * 70)
        
        for i, alert in enumerate(alerts[:5], 1):
            print(f"\n{i}. [{alert['severity']}] {alert['issue_type']}")
            print(f"   Cell: {alert['cell_id']} | Time: {alert['timestamp']}")
            print(f"   Causes: {', '.join(alert['causes'][:2])}")
            print(f"   Primary action: {alert['recommendations'][0]}")
        
        self.alerts = alerts
        
        return alerts


def test_agent():
    """Test the diagnostic agent"""
    print("="*70)
    print("TESTING AGENT 2: DIAGNOSTIC WORKER")
    print("="*70)
    
    agent = DiagnosticAgent()
    
    alerts = agent.run_diagnostics()
    
    print("\n" + "="*70)
    print("SUMMARY REPORT")
    print("="*70)
    
    summary = agent.generate_summary_report()
    print(json.dumps(summary, indent=2, default=str))


if __name__ == "__main__":
    test_agent()
