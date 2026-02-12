// OR LLM Agent Web Interface - Frontend JavaScript

// DOM Elements
const questionInput = document.getElementById('question-input');
const submitBtn = document.getElementById('submit-btn');
const clearBtn = document.getElementById('clear-btn');
const clearHistoryBtn = document.getElementById('clear-history-btn');
const modelSelect = document.getElementById('model-select');
const enableReasoning = document.getElementById('enable-reasoning');
const temperatureSlider = document.getElementById('temperature');
const tempValue = document.getElementById('temp-value');
const maxTokensInput = document.getElementById('max-tokens');
const loadingDiv = document.getElementById('loading');
const responseContainer = document.getElementById('response-container');
const thinkingContainer = document.getElementById('thinking-container');
const historyContainer = document.getElementById('history-container');
const statusSpan = document.getElementById('status');

// Temperature slider value display
temperatureSlider.addEventListener('input', (e) => {
    tempValue.textContent = e.target.value;
});

// Load available models on startup
async function loadModels() {
    try {
        const response = await fetch('/api/models');
        const data = await response.json();
        
        // Update model select options
        modelSelect.innerHTML = '';
        data.models.forEach(model => {
            const option = document.createElement('option');
            option.value = model;
            option.textContent = formatModelName(model);
            modelSelect.appendChild(option);
        });
    } catch (error) {
        console.error('Error loading models:', error);
    }
}

// Format model name for display
function formatModelName(model) {
    const names = {
        'deepseek-free': 'DeepSeek Free (Reasoning)',
        'claude-sonnet': 'Claude Sonnet',
        'gpt-4': 'GPT-4',
        'o3-mini': 'O3 Mini',
        'pony-alpha': 'Pony Alpha'
    };
    return names[model] || model;
}

// Submit query
submitBtn.addEventListener('click', async () => {
    const question = questionInput.value.trim();
    
    if (!question) {
        alert('Please enter a question');
        return;
    }
    
    // Disable submit button and show loading
    submitBtn.disabled = true;
    loadingDiv.style.display = 'block';
    responseContainer.innerHTML = '<p class="placeholder">Processing...</p>';
    thinkingContainer.innerHTML = '<p class="placeholder">Analyzing...</p>';
    
    try {
        const requestData = {
            question: question,
            model: modelSelect.value,
            enable_reasoning: enableReasoning.checked,
            temperature: parseFloat(temperatureSlider.value),
            max_tokens: parseInt(maxTokensInput.value)
        };
        
        const response = await fetch('/api/query', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(requestData)
        });
        
        const data = await response.json();
        
        // Display response
        displayResponse(data);
        
        // Load updated history
        await loadHistory();
        
    } catch (error) {
        console.error('Error:', error);
        responseContainer.innerHTML = `
            <div class="error-message">
                <strong>Error:</strong> ${error.message || 'Failed to process query'}
            </div>
        `;
    } finally {
        loadingDiv.style.display = 'none';
        submitBtn.disabled = false;
    }
});

// Display response
function displayResponse(data) {
    // Display main answer
    if (data.answer) {
        responseContainer.innerHTML = `
            <div class="response-content">
                ${formatResponse(data.answer)}
            </div>
            <div class="history-meta">
                <span>Model: ${formatModelName(data.model_used)}</span>
                <span>Time: ${new Date(data.timestamp).toLocaleString()}</span>
                ${data.tokens_used ? `<span>Tokens: ${data.tokens_used}</span>` : ''}
            </div>
        `;
    }
    
    // Display thinking process
    if (data.thinking_process) {
        thinkingContainer.innerHTML = `
            <div class="thinking-content">
                ${escapeHtml(data.thinking_process)}
            </div>
        `;
    } else {
        thinkingContainer.innerHTML = '<p class="placeholder">No thinking process available for this model</p>';
    }
    
    // Display error if any
    if (data.error) {
        responseContainer.innerHTML += `
            <div class="error-message">
                <strong>Error Details:</strong> ${escapeHtml(data.error)}
            </div>
        `;
    }
}

// Format response with basic markdown support
function formatResponse(text) {
    // Escape HTML first
    let formatted = escapeHtml(text);
    
    // Convert code blocks
    formatted = formatted.replace(/```(\w+)?\n([\s\S]*?)```/g, (match, lang, code) => {
        return `<pre><code class="language-${lang || 'text'}">${code.trim()}</code></pre>`;
    });
    
    // Convert inline code
    formatted = formatted.replace(/`([^`]+)`/g, '<code>$1</code>');
    
    // Convert bold
    formatted = formatted.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>');
    
    // Convert line breaks
    formatted = formatted.replace(/\n/g, '<br>');
    
    return formatted;
}

// Escape HTML
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Load conversation history
async function loadHistory() {
    try {
        const response = await fetch('/api/history');
        const data = await response.json();
        
        if (!data.history || data.history.length === 0) {
            historyContainer.innerHTML = '<p class="placeholder">No history yet</p>';
            return;
        }
        
        historyContainer.innerHTML = '';
        data.history.reverse().forEach((item, index) => {
            const historyItem = document.createElement('div');
            historyItem.className = 'history-item';
            historyItem.innerHTML = `
                <div class="history-question">Q: ${escapeHtml(item.question.substring(0, 100))}${item.question.length > 100 ? '...' : ''}</div>
                <div class="history-answer">A: ${escapeHtml(item.response.answer.substring(0, 150))}${item.response.answer.length > 150 ? '...' : ''}</div>
                <div class="history-meta">
                    <span>${formatModelName(item.response.model_used)}</span>
                    <span>${new Date(item.timestamp).toLocaleString()}</span>
                </div>
            `;
            historyContainer.appendChild(historyItem);
        });
    } catch (error) {
        console.error('Error loading history:', error);
    }
}

// Clear input
clearBtn.addEventListener('click', () => {
    questionInput.value = '';
    questionInput.focus();
});

// Clear history
clearHistoryBtn.addEventListener('click', async () => {
    if (!confirm('Are you sure you want to clear conversation history?')) {
        return;
    }
    
    try {
        await fetch('/api/history', { method: 'DELETE' });
        historyContainer.innerHTML = '<p class="placeholder">No history yet</p>';
    } catch (error) {
        console.error('Error clearing history:', error);
        alert('Failed to clear history');
    }
});

// Health check
async function checkHealth() {
    try {
        const response = await fetch('/health');
        const data = await response.json();
        
        if (data.status === 'healthy') {
            statusSpan.textContent = 'Connected';
            statusSpan.style.color = 'var(--success-color)';
        } else {
            statusSpan.textContent = 'Degraded';
            statusSpan.style.color = 'var(--danger-color)';
        }
    } catch (error) {
        statusSpan.textContent = 'Disconnected';
        statusSpan.style.color = 'var(--danger-color)';
    }
}

// Keyboard shortcuts
questionInput.addEventListener('keydown', (e) => {
    // Ctrl/Cmd + Enter to submit
    if ((e.ctrlKey || e.metaKey) && e.key === 'Enter') {
        submitBtn.click();
    }
});

// Initialize on load
document.addEventListener('DOMContentLoaded', () => {
    loadModels();
    loadHistory();
    checkHealth();
    
    // Check health every 30 seconds
    setInterval(checkHealth, 30000);
    
    // Focus on question input
    questionInput.focus();
});

// WebSocket for real-time updates (optional enhancement)
function connectWebSocket() {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const ws = new WebSocket(`${protocol}//${window.location.host}/ws`);
    
    ws.onopen = () => {
        console.log('WebSocket connected');
    };
    
    ws.onmessage = (event) => {
        const data = JSON.parse(event.data);
        console.log('WebSocket message:', data);
        
        // Handle different message types
        if (data.type === 'thinking') {
            thinkingContainer.innerHTML = `
                <div class="thinking-content">
                    ${escapeHtml(data.content)}
                </div>
            `;
        } else if (data.type === 'response') {
            // Handle streaming response
        }
    };
    
    ws.onerror = (error) => {
        console.error('WebSocket error:', error);
    };
    
    ws.onclose = () => {
        console.log('WebSocket closed');
        // Attempt to reconnect after 5 seconds
        setTimeout(connectWebSocket, 5000);
    };
    
    return ws;
}

// Uncomment to enable WebSocket
// connectWebSocket();
