#!/usr/bin/env python3
"""Deterministically generate version-controlled Grafana dashboards."""
import json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
DS = {'type':'prometheus','uid':'prometheus'}
NODE='job="node"'
FS='fstype!~"tmpfs|devtmpfs|squashfs|ramfs",mountpoint!~"/run.*"'

def panels(specs):
    result=[]; y=0
    for i,(title,unit,kind,queries,desc) in enumerate(specs):
        # 2 equally sized panels per row; units use Grafana standard identifiers.
        p={'id':i+1,'title':title,'type':kind,'description':desc,'datasource':DS,
           'gridPos':{'x':(i%2)*12,'y':(i//2)*8,'w':12,'h':8},
           'fieldConfig':{'defaults':{'unit':unit},'overrides':[]},
           'targets':[{'refId':chr(65+j),'expr':expr,'legendFormat':legend,'datasource':DS,'range':kind!='stat','instant':kind=='stat'} for j,(expr,legend) in enumerate(queries)],
           'options':{'reduceOptions':{'calcs':['lastNotNull'],'fields':'','values':False},'colorMode':'value','graphMode':'none','textMode':'auto'} if kind=='stat' else {'legend':{'showLegend':True,'displayMode':'list','placement':'bottom'},'tooltip':{'mode':'multi'}}}
        if unit=='percent':
            p['fieldConfig']['defaults'].update({'min':0,'max':100})
        if title == 'Linux target availability':
            p['fieldConfig']['defaults'].update({'color': {'mode': 'thresholds'}, 'thresholds': {'mode': 'absolute', 'steps': [{'color': 'red', 'value': None}, {'color': 'yellow', 'value': 80}, {'color': 'green', 'value': 100}]}})
        result.append(p)
    return result

def s(title,unit,expr,desc,legend='{{instance}}'):
    return (title,unit,'timeseries',[(expr,legend)],desc)
def stat(title,unit,expr,desc):
    return (title,unit,'stat',[(expr,'')],desc)
def multi(title,unit,qs,desc):
    return (title,unit,'timeseries',qs,desc)
def dashboard(uid,title,specs,variable=False):
    templ=[]
    if variable:
        templ=[{'name':'instance','label':'Linux server','type':'query','datasource':DS,'query':{'query':'label_values(up{job="node"}, instance)','refId':'VariableQuery'},'definition':'label_values(up{job="node"}, instance)','refresh':1,'multi':True,'includeAll':True,'allValue':'.*','current':{'text':'All','value':'$__all'},'options':[]}]
    return {'id':None,'uid':uid,'title':title,'tags':['observability','infrastructure'],'schemaVersion':39,'version':1,'editable':False,'refresh':'15s','timezone':'browser','time':{'from':'now-1h','to':'now'},'templating':{'list':templ},'panels':panels(specs)}

def cpu(n): return f'100 * (1 - avg by(instance) (rate(node_cpu_seconds_total{{{n},mode="idle"}}[5m])))'
def mem(n): return f'100 * (1 - node_memory_MemAvailable_bytes{{{n}}} / node_memory_MemTotal_bytes{{{n}}})'
def disk(n): return f'100 * (1 - node_filesystem_avail_bytes{{{n},{FS}}} / node_filesystem_size_bytes{{{n},{FS}}})'
def network(n): return [(f'sum by(instance) (rate(node_network_receive_bytes_total{{{n},device!="lo"}}[5m]))','{{instance}} RX'),(f'sum by(instance) (rate(node_network_transmit_bytes_total{{{n},device!="lo"}}[5m]))','{{instance}} TX')]
node=NODE+',instance=~"$instance"'
configs=[dashboard('infra-overview','Infrastructure Overview',[
    stat('Configured Linux scrape targets','short','count(up{job="node"}) or vector(0)','Number of configured scrape targets, including unreachable targets.'),
    stat('Healthy Linux targets','short','sum(up{job="node"}) or vector(0)','Successful last scrapes; not proof every service is healthy.'),
    stat('Linux target availability','percent','100 * avg(up{job="node"})','Percentage of current targets that scraped successfully.'),
    stat('Successful TCP probes','short','sum(probe_success{job="tcp_probe"}) or vector(0)','Cloud probes TCP/22; local probes exporter port.'),
    s('CPU utilisation','percent',cpu(NODE),'Non-idle CPU fraction over five minutes.'),
    s('Memory utilisation','percent',mem(NODE),'Available memory includes reclaimable memory.'),
    s('Disk utilisation by filesystem','percent',disk(NODE),'Percent not available to non-root users.','{{instance}} {{mountpoint}}'),
    multi('Network throughput','Bps',network(NODE),'Receive/transmit rates across non-loopback interfaces.')]),
 dashboard('linux-server','Linux Server Monitoring',[
    s('CPU utilisation','percent',cpu(node),'Non-idle CPU.'),
    s('CPU idle','percent',f'100 * avg by(instance) (rate(node_cpu_seconds_total{{{node},mode="idle"}}[5m]))','Idle CPU time.'),
    multi('System load','short',[(f'node_load{x}{{{node}}}',f'{{{{instance}}}} {x}m') for x in [1,5,15]],'Runnable and uninterruptible tasks; compare with CPU count.'),
    s('Memory utilisation','percent',mem(node),'Percent of memory unavailable.'),
    multi('Memory total and available','bytes',[(f'node_memory_MemTotal_bytes{{{node}}}','{{instance}} total'),(f'node_memory_MemAvailable_bytes{{{node}}}','{{instance}} available')],'Memory capacity.'),
    s('Swap used','bytes',f'node_memory_SwapTotal_bytes{{{node}}} - node_memory_SwapFree_bytes{{{node}}}','Zero if no swap is configured.'),
    s('Disk utilisation','percent',disk(node),'Per filesystem usage.','{{instance}} {{mountpoint}}'),
    multi('Disk capacity and available','bytes',[(f'node_filesystem_size_bytes{{{node},{FS}}}','{{instance}} {{mountpoint}} total'),(f'node_filesystem_avail_bytes{{{node},{FS}}}','{{instance}} {{mountpoint}} available')],'Filesystem capacity.'),
    multi('Disk I/O throughput','Bps',[(f'rate(node_disk_read_bytes_total{{{node}}}[5m])','{{instance}} {{device}} read'),(f'rate(node_disk_written_bytes_total{{{node}}}[5m])','{{instance}} {{device}} write')],'Per-device I/O; stacked devices can overlap.'),
    multi('Network traffic per interface','Bps',[(f'rate(node_network_receive_bytes_total{{{node},device!="lo"}}[5m])','{{instance}} {{device}} RX'),(f'rate(node_network_transmit_bytes_total{{{node},device!="lo"}}[5m])','{{instance}} {{device}} TX')],'Bytes per second.'),
    multi('Network errors','ops',[(f'rate(node_network_receive_errs_total{{{node},device!="lo"}}[5m])','{{instance}} {{device}} RX'),(f'rate(node_network_transmit_errs_total{{{node},device!="lo"}}[5m])','{{instance}} {{device}} TX')],'Errors per second.'),
    s('Server uptime','s',f'node_time_seconds{{{node}}} - node_boot_time_seconds{{{node}}}','Seconds since kernel boot.'),
    s('Exporter availability','short',f'up{{{node}}}','1 means the last scrape succeeded.')],True),
 dashboard('prometheus-health','Prometheus Health',[
    s('Scrape duration','s','scrape_duration_seconds','Time spent scraping each target.','{{job}} {{instance}}'),
    s('Failed scrapes in last five minutes','short','count_over_time(up[5m]) - sum_over_time(up[5m])','Count of observed failed scrape samples.','{{job}} {{instance}}'),
    s('Target availability','short','up','1 = successful scrape, 0 = failure.','{{job}} {{instance}}'),
    s('Samples ingested per second','ops','rate(prometheus_tsdb_head_samples_appended_total[5m])','Ingestion rate.'),
    s('Head time series','short','prometheus_tsdb_head_series','Active series in TSDB head.'),
    s('On-disk block storage','bytes','prometheus_tsdb_storage_blocks_bytes','Block bytes only, excludes WAL/head and volume overhead.'),
    s('Rule evaluation failures','ops','rate(prometheus_rule_evaluation_failures_total[5m])','Rule failures per second.'),
    s('Notification errors','ops','rate(prometheus_notifications_errors_total[5m])','Prometheus notification errors per second.')])]
if __name__=='__main__':
    for d in configs:
        (ROOT/'monitoring/grafana/dashboards'/f"{d['uid']}.json").write_text(json.dumps(d,indent=2)+'\n')
