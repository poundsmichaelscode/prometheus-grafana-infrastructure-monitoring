#!/usr/bin/env python3
"""Offline structural tests. Not a replacement for native service validators."""
from pathlib import Path
import json, subprocess, sys, unittest
import yaml
from jinja2 import Environment, StrictUndefined
ROOT=Path(__file__).resolve().parents[1]
def load(p): return yaml.safe_load((ROOT/p).read_text())
class ConfigTests(unittest.TestCase):
    def test_yaml_and_json_parse(self):
        for glob, parser in [('*.yml',yaml.safe_load),('*.yaml',yaml.safe_load),('*.json',json.loads)]:
            for file in ROOT.rglob(glob):
                if '.git' not in file.parts:
                    with self.subTest(file=file.relative_to(ROOT)):
                        self.assertIsNotNone(parser(file.read_text()))
    def test_scrape_jobs(self):
        cfg=load('monitoring/prometheus/prometheus.yml')
        self.assertEqual({j['job_name'] for j in cfg['scrape_configs']},{'node','prometheus','tcp_probe'})
        self.assertEqual(cfg['global']['scrape_interval'],'15s')
        self.assertEqual(cfg['alerting']['alertmanagers'][0]['static_configs'][0]['targets'],['alertmanager:9093'])
    def test_cloud_inventory_templates(self):
        env=Environment(undefined=StrictUndefined)
        context={'groups':{'nodes':['app-01','app-02']},'hostvars':{'app-01':{'private_ip':'10.42.1.10'},'app-02':{'private_ip':'10.42.2.10'}}}
        for file,port in [('targets.json.j2',9100),('probes.json.j2',22)]:
            p=ROOT/'ansible/roles/monitoring_stack/templates'/file
            targets=json.loads(env.from_string(p.read_text()).render(**context))
            self.assertEqual([t['labels']['instance'] for t in targets],['app-01','app-02'])
            self.assertEqual([t['targets'][0] for t in targets],[f'10.42.1.10:{port}',f'10.42.2.10:{port}'])
    def test_dashboard_contract(self):
        files=list((ROOT/'monitoring/grafana/dashboards').glob('*.json'))
        self.assertEqual(len(files),3)
        source=load('monitoring/grafana/provisioning/datasources/prometheus.yml')['datasources'][0]
        self.assertEqual(source['url'],'http://prometheus:9090')
        self.assertEqual(source['uid'],'prometheus')
        uids=set(); count=0
        for f in files:
            d=json.loads(f.read_text()); self.assertNotIn(d['uid'],uids); uids.add(d['uid'])
            ids=set(); occupied=set()
            for panel in d['panels']:
                count+=1; self.assertNotIn(panel['id'],ids); ids.add(panel['id'])
                self.assertEqual(panel['datasource']['uid'],source['uid'])
                self.assertTrue(panel['fieldConfig']['defaults']['unit'])
                grid=panel['gridPos']; self.assertLessEqual(grid['x']+grid['w'],24)
                for x in range(grid['x'],grid['x']+grid['w']):
                    for y in range(grid['y'],grid['y']+grid['h']):
                        self.assertNotIn((x,y),occupied); occupied.add((x,y))
                for q in panel['targets']:
                    self.assertTrue(q['expr']); self.assertEqual(q['datasource']['uid'],'prometheus')
        self.assertEqual(count,29)
    def test_alert_rules(self):
        rules=load('monitoring/prometheus/alert_rules.yml')['groups'][0]['rules']
        pairs={(r['alert'],r['labels']['severity']) for r in rules}
        for alert in ('HighCPU','HighMemory','LowDiskSpace'):
            for severity in ('warning','critical'): self.assertIn((alert,severity),pairs)
        for alert in ('ServerUnreachable','NodeExporterUnavailable','PrometheusTargetDown','NoNodeTargets'):
            self.assertTrue(any(r['alert']==alert for r in rules))
        self.assertEqual(len(pairs),len(rules))
        cfg=load('monitoring/alertmanager/alertmanager.yml')
        self.assertEqual(cfg['route']['receiver'],cfg['receivers'][0]['name'])
        self.assertEqual(cfg['receivers'][0]['webhook_configs'][0]['url'],'http://webhook:8080/alerts')
    def test_no_public_monitoring_ports(self):
        cfg=load('docker/docker-compose.yml')
        self.assertEqual(set(cfg['volumes']),{'prometheus_data','grafana_data','alertmanager_data'})
        for service in cfg['services'].values():
            for port in service.get('ports',[]): self.assertTrue(port.startswith('127.0.0.1:'))
        self.assertIn('${GRAFANA_ADMIN_PASSWORD:',cfg['services']['grafana']['environment']['GF_SECURITY_ADMIN_PASSWORD'])
    def test_dashboard_generation_reproducible(self):
        paths=list((ROOT/'monitoring/grafana/dashboards').glob('*.json'))
        before={p:p.read_bytes() for p in paths}
        subprocess.run([sys.executable,str(ROOT/'scripts/generate_dashboards.py')],check=True)
        self.assertEqual(before,{p:p.read_bytes() for p in paths})
if __name__=='__main__': unittest.main(verbosity=2)
