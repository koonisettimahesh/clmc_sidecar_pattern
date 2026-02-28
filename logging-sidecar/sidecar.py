import time
import os
import json
import requests

log_file = '/var/log/app/app.log'
aggregator_url = os.environ.get('LOG_AGGREGATOR_URL', 'http://log-aggregator:8080/logs')
service_name = os.environ.get('SERVICE_NAME', 'unknown-service')
environment = os.environ.get('ENVIRONMENT', 'development')

def tail(file_path):
    # Wait for the file to be created
    print(f"Waiting for log file: {file_path}", flush=True)
    while not os.path.exists(file_path):
        time.sleep(1)
        
    print(f"Log file found. Tailing...", flush=True)
    with open(file_path, 'r') as f:
        # Read from the beginning since the container might start shortly after the app
        while True:
            line = f.readline()
            if not line:
                time.sleep(0.5)
                continue
            yield line

if __name__ == "__main__":
    print(f"Starting logging sidecar for {service_name}...", flush=True)
    for line in tail(log_file):
        line = line.strip()
        if not line:
            continue
            
        try:
            log_entry = json.loads(line)
            log_entry['service_name'] = service_name
            log_entry['environment'] = environment
            
            resp = requests.post(aggregator_url, json=log_entry)
            if resp.status_code == 202:
                print(f"Forwarded log: {log_entry['message'][:30]}...", flush=True)
            else:
                print(f"Failed to forward log. Status: {resp.status_code}", flush=True)
        except Exception as e:
            print(f"Error processing log line '{line}': {e}", flush=True)
