#!/usr/bin/env python3
"""Live checks via SSH forwarded ports or local Compose; exits nonzero on failure."""
import base64, json, os, time, urllib.parse, urllib.request
PROM=os.getenv('PROMETHEUS_URL','http://127.0.0.1:9090')
GRAF=os.getenv('GRAFANA_URL','http://127.0.0.1:3000')
AM=os.getenv('ALERTMANAGER_URL','http://127.0.0.1:9093')
EXPECTED=int(os.getenv('EXPECTED_NODE_COUNT','1'))

def get(base,path,auth=False):
    headers={}
    if auth:
        password=os.environ['GRAFANA_ADMIN_PASSWORD']
        headers['Authorization']='Basic '+base64.b64encode(f'admin:{password}'.encode()).decode()
    with urllib.request.urlopen(urllib.request.Request(base+path,headers=headers),timeout=10) as r:
        return json.load(r)
def query(expr):
    data=get(PROM,'/api/v1/query?'+urllib.parse.urlencode({'query':expr}))
    if data['status']!='success': raise RuntimeError(data)
    return data['data']['result']
def retry(fn,description,timeout=180):
    end=time.monotonic()+timeout
    while True:
        try:
            if fn(): print('PASS:',description,flush=True); return
        except Exception as exc:
            # Do not print auth headers or credentials.
            if time.monotonic()>=end: raise RuntimeError(description) from exc
        if time.monotonic()>=end: raise RuntimeError(description)
        time.sleep(5)
if __name__=='__main__':
    retry(lambda: len(query('up{job="node"} == 1'))==EXPECTED,'expected healthy Linux exporters')
    retry(lambda: len(query('probe_success{job="tcp_probe"} == 1'))==EXPECTED,'expected successful TCP probes')
    for metric in ('node_cpu_seconds_total','node_memory_MemAvailable_bytes','node_filesystem_size_bytes','node_network_receive_bytes_total','node_boot_time_seconds'):
        retry(lambda: bool(query(metric+'{job="node"}')),'real data: '+metric)
    retry(lambda: bool(query('rate(node_cpu_seconds_total{job="node",mode="idle"}[5m])')),'CPU counter rate has sufficient samples')
    retry(lambda: get(GRAF,'/api/health')['database']=='ok','Grafana database')
    retry(lambda: get(GRAF,'/api/datasources/uid/prometheus/health',True)['status'].lower()=='ok','Grafana data source health')
    for uid in ('infra-overview','linux-server','prometheus-health'):
        retry(lambda: get(GRAF,'/api/dashboards/uid/'+uid,True)['dashboard']['uid']==uid,'provisioned dashboard '+uid)
    retry(lambda: bool(get(AM,'/api/v2/status').get('versionInfo')),'Alertmanager API')
