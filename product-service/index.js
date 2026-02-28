const express = require('express');
const fs = require('fs');
const path = require('path');

const app = express();
const port = process.env.PORT || 3000;
const logFile = '/var/log/app/app.log';

function logInfo(message) {
    const logEntry = {
        level: 'info',
        message: message,
        timestamp: new Date().toISOString()
    };
    try {
        console.log(JSON.stringify(logEntry));
        fs.appendFileSync(logFile, JSON.stringify(logEntry) + '\n');
    } catch (err) {
        console.error('Failed to write to log file', err);
    }
}

// Ensure log directory exists
const logDir = path.dirname(logFile);
if (!fs.existsSync(logDir)) {
    fs.mkdirSync(logDir, { recursive: true });
}

let requestsCount = 0;

app.get('/health', (req, res) => {
    requestsCount++;
    logInfo('Health check requested');
    res.status(200).send('OK');
});

app.get('/', (req, res) => {
    requestsCount++;
    logInfo('Root endpoint requested');
    res.send(`Hello from ${process.env.SERVICE_NAME || 'app'}`);
});

app.get('/metrics', (req, res) => {
    requestsCount++;
    const metrics = [
        '# HELP http_requests_total The total number of HTTP requests.',
        '# TYPE http_requests_total counter',
        `http_requests_total{method="GET",path="/health"} ${requestsCount}`
    ].join('\n');

    res.set('Content-Type', 'text/plain');
    res.send(metrics + '\n');
});

app.listen(port, () => {
    logInfo(`Server listening on port ${port}`);
});
