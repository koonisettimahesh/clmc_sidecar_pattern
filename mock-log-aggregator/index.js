const express = require('express');
const app = express();
const port = process.env.PORT || 8080;

app.use(express.json());

const logs = [];

app.post('/logs', (req, res) => {
    const logEntry = req.body;
    console.log('Received log:', logEntry);
    logs.push(logEntry);
    if (logs.length > 10) {
        logs.shift(); // Keep only last 10 logs
    }
    res.status(202).send('Accepted');
});

app.get('/logs', (req, res) => {
    res.json(logs);
});

app.get('/health', (req, res) => {
    res.status(200).send('OK');
});

app.listen(port, () => {
    console.log(`Mock log aggregator listening on port ${port}`);
});
