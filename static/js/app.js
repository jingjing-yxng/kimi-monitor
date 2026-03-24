// Kimi Monitor Dashboard JavaScript

const API_BASE = '';

// State
let currentAlerts = [];
let stats = {};

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    initTabs();
    checkHealth();
    loadAlerts();
    loadStats();
    
    // Auto-refresh every 60 seconds
    setInterval(() => {
        checkHealth();
        loadAlerts();
        loadStats();
    }, 60000);
});

// Tab Navigation
function initTabs() {
    const tabBtns = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');
    
    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const tabId = btn.dataset.tab;
            
            // Update active states
            tabBtns.forEach(b => b.classList.remove('active'));
            tabContents.forEach(c => c.classList.remove('active'));
            
            btn.classList.add('active');
            document.getElementById(`${tabId}-tab`).classList.add('active');
            
            // Refresh data when switching tabs
            if (tabId === 'alerts') loadAlerts();
            if (tabId === 'stats') loadStats();
        });
    });
    
    // Refresh button
    document.getElementById('refresh-btn').addEventListener('click', () => {
        loadAlerts();
        loadStats();
    });
    
    // Trigger button
    document.getElementById('trigger-btn').addEventListener('click', triggerMonitor);
}

// Health Check
async function checkHealth() {
    try {
        const response = await fetch(`${API_BASE}/api/health`);
        const data = await response.json();
        
        const indicator = document.getElementById('status-indicator');
        const statusText = document.getElementById('status-text');
        
        if (data.scheduler_running) {
            indicator.className = 'status-dot online';
            statusText.textContent = 'Online';
        } else {
            indicator.className = 'status-dot offline';
            statusText.textContent = 'Scheduler Offline';
        }
    } catch (error) {
        const indicator = document.getElementById('status-indicator');
        const statusText = document.getElementById('status-text');
        indicator.className = 'status-dot offline';
        statusText.textContent = 'Disconnected';
    }
}

// Load Alerts
async function loadAlerts() {
    try {
        const response = await fetch(`${API_BASE}/api/alerts?limit=50`);
        const data = await response.json();
        
        currentAlerts = data.alerts;
        renderAlerts(data.alerts);
    } catch (error) {
        console.error('Failed to load alerts:', error);
        document.getElementById('alerts-list').innerHTML = 
            '<div class="empty-state"><h3>Error loading alerts</h3><p>Please try refreshing</p></div>';
    }
}

// Render Alerts
function renderAlerts(alerts) {
    const container = document.getElementById('alerts-list');
    
    if (alerts.length === 0) {
        container.innerHTML = `
            <div class="empty-state">
                <h3>No alerts yet</h3>
                <p>The monitor is running. Alerts will appear when important news is found.</p>
            </div>
        `;
        return;
    }
    
    container.innerHTML = alerts.map(alert => `
        <div class="alert-card ${alert.processed ? 'processed' : 'unprocessed'}" 
             onclick="showAlertDetail(${alert.id})">
            <div class="alert-header">
                <div class="alert-title">${escapeHtml(alert.title)}</div>
                <div class="alert-score">${alert.importance_score}/100</div>
            </div>
            <div class="alert-meta">
                <span>📰 ${escapeHtml(alert.source)}</span>
                <span>🕐 ${formatDate(alert.created_at)}</span>
                <span>${alert.processed ? '✅ Processed' : '🆕 New'}</span>
            </div>
            <div class="alert-reason">${escapeHtml(alert.importance_reason)}</div>
        </div>
    `).join('');
}

// Show Alert Detail
async function showAlertDetail(alertId) {
    try {
        const response = await fetch(`${API_BASE}/api/alerts/${alertId}`);
        const alert = await response.json();
        
        const modal = document.getElementById('alert-modal');
        const title = document.getElementById('modal-title');
        const body = document.getElementById('modal-body');
        
        title.textContent = `Alert #${alert.id} - Score: ${alert.importance_score}/100`;
        
        // Build campaign sections
        let campaignsHtml = '';
        const platforms = {
            'linkedin': '📱 LinkedIn',
            'x': '🐦 X/Twitter',
            'kol': '🌟 KOL/Influencer',
            'press': '📰 Press',
            'instagram': '📸 Instagram',
            'tiktok': '🎵 TikTok'
        };
        
        for (const [platform, label] of Object.entries(platforms)) {
            if (alert.campaigns[platform]) {
                const campaign = alert.campaigns[platform];
                campaignsHtml += renderCampaignSection(label, campaign, platform);
            }
        }
        
        body.innerHTML = `
            <div class="campaign-section">
                <h3>📰 News Item</h3>
                <div class="campaign-content">
                    <h4>${escapeHtml(alert.news_item.title)}</h4>
                    <p><strong>Source:</strong> ${escapeHtml(alert.news_item.source)}</p>
                    <p><strong>Reason:</strong> ${escapeHtml(alert.importance_reason)}</p>
                    <p><a href="${alert.news_item.url}" target="_blank">View Source →</a></p>
                </div>
            </div>
            
            ${campaignsHtml}
            
            <div class="campaign-section">
                <h3>⏱️ Timeline</h3>
                <div class="campaign-content">
                    <p><strong>Created:</strong> ${formatDate(alert.created_at)}</p>
                    <p><strong>Status:</strong> ${alert.processed ? 'Processed' : 'New'}</p>
                    ${!alert.processed ? `<button class="btn btn-primary" onclick="markProcessed(${alert.id})">Mark as Processed</button>` : ''}
                </div>
            </div>
        `;
        
        modal.classList.add('active');
        
        // Mark as processed automatically when viewed
        if (!alert.processed) {
            markProcessed(alert.id);
        }
    } catch (error) {
        console.error('Failed to load alert detail:', error);
        alert('Failed to load alert detail');
    }
}

// Render Campaign Section
function renderCampaignSection(label, campaign, platform) {
    const content = campaign.content || {};
    
    let contentHtml = '';
    
    if (platform === 'linkedin' && content.example_post) {
        contentHtml = `
            <h4>Example Post</h4>
            <pre>${escapeHtml(content.example_post)}</pre>
            <button class="copy-btn" onclick="copyToClipboard('${escapeHtml(content.example_post).replace(/'/g, "\\'")}')">📋 Copy</button>
        `;
    } else if (platform === 'x' && content.thread) {
        contentHtml = `
            <h4>Thread Structure</h4>
            ${content.thread.map((tweet, i) => `
                <div style="margin-bottom: 12px;">
                    <strong>Tweet ${i + 1}:</strong>
                    <pre>${escapeHtml(tweet)}</pre>
                    <button class="copy-btn" onclick="copyToClipboard('${escapeHtml(tweet).replace(/'/g, "\\'")}')">📋 Copy</button>
                </div>
            `).join('')}
        `;
    } else if (platform === 'kol') {
        contentHtml = `
            <h4>Target Tiers</h4>
            <ul>
                ${(content.target_tiers || []).map(t => `<li>${t.tier}: ${t.qty} influencers - ${t.focus}</li>`).join('')}
            </ul>
            <h4>Content Concepts</h4>
            <ul>
                ${(content.content_concepts || []).map(c => `<li><strong>${c.format}:</strong> ${c.title}</li>`).join('')}
            </ul>
        `;
    } else if (platform === 'press') {
        contentHtml = `
            <h4>Headlines</h4>
            <ul>
                ${(content.headlines || []).map(h => `<li>${escapeHtml(h)}</li>`).join('')}
            </ul>
            <h4>Target Outlets</h4>
            <ul>
                ${(content.target_outlets || []).map(o => `<li>${o.outlet}: ${o.angle}</li>`).join('')}
            </ul>
        `;
    } else if (platform === 'instagram' || platform === 'tiktok') {
        contentHtml = `
            <h4>Content Ideas</h4>
            <ul>
                ${(content.reel_concepts || content.video_scripts || []).map(c => `<li><strong>${c.concept || c.hook}:</strong> ${c.visual || c.content}</li>`).join('')}
            </ul>
        `;
    }
    
    return `
        <div class="campaign-section">
            <h3>${label}</h3>
            <div class="campaign-content">
                <p><strong>Angle:</strong> ${escapeHtml(campaign.angle)}</p>
                <p><strong>Key Message:</strong> ${escapeHtml(campaign.key_message)}</p>
                <p><strong>Hook:</strong> ${escapeHtml(campaign.hook)}</p>
                ${contentHtml}
            </div>
        </div>
    `;
}

// Mark Alert as Processed
async function markProcessed(alertId) {
    try {
        await fetch(`${API_BASE}/api/alerts/${alertId}/process`, { method: 'POST' });
        loadAlerts();
    } catch (error) {
        console.error('Failed to mark as processed:', error);
    }
}

// Close Modal
function closeModal() {
    document.getElementById('alert-modal').classList.remove('active');
}

// Load Stats
async function loadStats() {
    try {
        const response = await fetch(`${API_BASE}/api/stats`);
        const data = await response.json();
        
        stats = data;
        
        document.getElementById('total-alerts').textContent = data.total_alerts;
        document.getElementById('unprocessed-alerts').textContent = data.unprocessed_alerts;
        document.getElementById('last-run').textContent = data.last_run 
            ? formatDate(data.last_run) 
            : 'Never';
        document.getElementById('last-run-stat').textContent = data.last_run 
            ? formatDate(data.last_run) 
            : 'Never';
        
        // Calculate uptime
        const started = new Date(data.started_at);
        const now = new Date();
        const uptimeMinutes = Math.floor((now - started) / 60000);
        document.getElementById('uptime').textContent = formatDuration(uptimeMinutes);
    } catch (error) {
        console.error('Failed to load stats:', error);
    }
}

// Trigger Monitor
async function triggerMonitor() {
    const btn = document.getElementById('trigger-btn');
    const originalText = btn.textContent;
    btn.textContent = '⏳ Running...';
    btn.disabled = true;
    
    try {
        const response = await fetch(`${API_BASE}/api/trigger`, { method: 'POST' });
        const data = await response.json();
        
        if (data.success) {
            alert(`Monitor completed!\nItems collected: ${data.result.items_collected}\nAlerts created: ${data.result.alerts_created}`);
            loadAlerts();
            loadStats();
        } else {
            alert('Monitor failed: ' + data.error);
        }
    } catch (error) {
        alert('Failed to trigger monitor: ' + error.message);
    } finally {
        btn.textContent = originalText;
        btn.disabled = false;
    }
}

// Copy to Clipboard
function copyToClipboard(text) {
    navigator.clipboard.writeText(text).then(() => {
        alert('Copied to clipboard!');
    }).catch(err => {
        console.error('Failed to copy:', err);
    });
}

// Utility Functions
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleString('en-US', {
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

function formatDuration(minutes) {
    if (minutes < 60) return `${minutes}m`;
    if (minutes < 1440) return `${Math.floor(minutes / 60)}h ${minutes % 60}m`;
    return `${Math.floor(minutes / 1440)}d ${Math.floor((minutes % 1440) / 60)}h`;
}

// Close modal on outside click
document.getElementById('alert-modal').addEventListener('click', (e) => {
    if (e.target.id === 'alert-modal') {
        closeModal();
    }
});
