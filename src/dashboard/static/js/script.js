// src/dashboard/static/js/script.js
document.addEventListener('DOMContentLoaded', function() {
    const socket = io();
    
    // Update stats periodically
    setInterval(updateStats, 2000);
    
    function updateStats() {
        fetch('/api/stats')
            .then(response => response.json())
            .then(data => {
                document.getElementById('fps').textContent = data.fps.toFixed(1);
                document.getElementById('tracked-objects').textContent = data.tracked_objects;
                document.getElementById('alerts-count').textContent = data.alerts_count;
            });
    }
    
    // Initial update
    updateStats();
});