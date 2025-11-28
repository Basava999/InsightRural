const API_BASE_URL = 'http://localhost:5000/api';

// Helper to get profile from local storage
function getProfile() {
    const profile = localStorage.getItem('studentProfile');
    return profile ? JSON.parse(profile) : {};
}

// Save profile to local storage
function saveProfile(event) {
    event.preventDefault();
    const formData = new FormData(event.target);
    const profile = Object.fromEntries(formData.entries());
    
    localStorage.setItem('studentProfile', JSON.stringify(profile));
    alert('Profile saved successfully! You can now use the counselor.');
    window.location.href = 'index.html';
}

// Chat functionality
async function sendMessage() {
    const input = document.getElementById('user-input');
    const message = input.value.trim();
    const chatHistory = document.getElementById('chat-history');

    if (!message) return;

    // Display User Message
    appendMessage('You', message, 'user-message');
    input.value = '';

    // Show Loading
    const loadingId = 'loading-' + Date.now();
    appendMessage('InsightRural', 'Thinking...', 'ai-message', loadingId);

    try {
        const profile = getProfile();
        const response = await fetch(`${API_BASE_URL}/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                query: message,
                profile: profile
            })
        });

        const data = await response.json();
        
        // Remove Loading
        const loadingElement = document.getElementById(loadingId);
        if (loadingElement) loadingElement.remove();

        if (response.ok) {
            appendMessage('InsightRural', data.response, 'ai-message');
        } else {
            appendMessage('Error', data.error || 'Something went wrong.', 'ai-message');
        }

    } catch (error) {
        console.error('Error:', error);
        const loadingElement = document.getElementById(loadingId);
        if (loadingElement) loadingElement.remove();
        appendMessage('Error', 'Failed to connect to the counselor. Is the backend running?', 'ai-message');
    }
}

function appendMessage(sender, text, className, id = null) {
    const chatHistory = document.getElementById('chat-history');
    const div = document.createElement('div');
    div.className = `message ${className}`;
    if (id) div.id = id;
    
    const senderElem = document.createElement('strong');
    senderElem.textContent = sender + ': ';
    
    const textElem = document.createElement('span');
    textElem.textContent = text;
    
    div.appendChild(senderElem);
    div.appendChild(document.createElement('br'));
    div.appendChild(textElem);
    
    chatHistory.appendChild(div);
    chatHistory.scrollTop = chatHistory.scrollHeight;
}

// Event Listeners
document.addEventListener('DOMContentLoaded', () => {
    const profileForm = document.getElementById('profile-form');
    if (profileForm) {
        // Pre-fill form if data exists
        const savedProfile = getProfile();
        for (const [key, value] of Object.entries(savedProfile)) {
            const field = profileForm.elements[key];
            if (field) field.value = value;
        }
        profileForm.addEventListener('submit', saveProfile);
    }

    const sendBtn = document.getElementById('send-btn');
    if (sendBtn) {
        sendBtn.addEventListener('click', sendMessage);
        document.getElementById('user-input').addEventListener('keypress', (e) => {
            if (e.key === 'Enter') sendMessage();
        });
    }
});
