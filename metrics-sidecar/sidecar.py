import time
import os
import requests
from http.server import BaseHTTPRequestHandler, HTTPServer
import threading

app_metrics_url = os.environ.get('APP_METRICS_URL', 'http://localhost:3000/metrics')
service_name = os.environ.get('SERVICE_NAME', 'unknown-service')
environment = os.environ.get('ENVIRONMENT', 'development')
port = int(os.environ.get('PORT', 9100))

cached_metrics = ""

def fetch_and_enrich_metrics():
    try:
        resp = requests.get(app_metrics_url)
        resp.raise_for_status()
        metrics_text = resp.text
        
        enriched_lines = []
        for line in metrics_text.splitlines():
            line = line.strip()
            if not line:
                continue
            if line.startswith('#'):
                enriched_lines.append(line)
                continue
            
            if '{' in line:
                metric_part, value_part = line.split('}')
                new_labels = f',service_name="{service_name}",environment="{environment}"'
                enriched_line = f"{metric_part}{new_labels}}}{value_part}"
                enriched_lines.append(enriched_line)
            else:
                parts = line.split(' ')
                metric_name = parts[0]
                value = ' '.join(parts[1:])
                enriched_line = f"{metric_name}{{service_name=\"{service_name}\",environment=\"{environment}\"}} {value}"
                enriched_lines.append(enriched_line)
                
        return '\n'.join(enriched_lines) + '\n'
    except Exception as e:
        print(f"Error fetching metrics from {app_metrics_url}: {e}", flush=True)
        return ""

def update_metrics_loop():
    global cached_metrics
    while True:
        metrics = fetch_and_enrich_metrics()
        if metrics:
            cached_metrics = metrics
        time.sleep(15)

class MetricsHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/metrics':
            self.send_response(200)
            self.send_header('Content-type', 'text/plain')
            self.end_headers()
            
            metrics_data = fetch_and_enrich_metrics()
            if not metrics_data:
                metrics_data = cached_metrics
                
            self.wfile.write(metrics_data.encode('utf-8'))
        elif self.path == '/health':
            self.send_response(200)
            self.send_header('Content-type', 'text/plain')
            self.end_headers()
            self.wfile.write(b"OK")
        else:
            self.send_response(404)
            self.end_headers()

def run_server():
    t = threading.Thread(target=update_metrics_loop, daemon=True)
    t.start()
    
    server_address = ('', port)
    httpd = HTTPServer(server_address, MetricsHandler)
    print(f'Starting metrics sidecar on port {port}...', flush=True)
    httpd.serve_forever()

if __name__ == '__main__':
    run_server()
