// Enhanced ChatGPT-style Chatbot with Backend Connection
class ChatGPT {
    constructor() {
        this.messagesContainer = document.getElementById('messagesContainer');
        this.messageInput = document.getElementById('messageInput');
        this.sendBtn = document.getElementById('sendBtn');
        this.themeToggle = document.getElementById('themeToggle');
        this.newChatBtn = document.getElementById('newChatBtn');
        this.welcomeScreen = document.getElementById('welcomeScreen');
        this.sidebar = document.getElementById('sidebar');
        this.sidebarToggle = document.getElementById('sidebarToggle');
        this.sidebarOverlay = document.getElementById('sidebarOverlay');
        this.userProfileBtn = document.getElementById('userProfileBtn');
        this.profileDropdown = document.getElementById('profileDropdown');
        this.chatHistory = document.getElementById('chatHistory');
        this.chatgptTitle = document.getElementById('chatgptTitle');
        this.mainContent = document.querySelector('.flex-1');
        
        this.currentChatId = null;
        this.chats = new Map();
        this.sidebarVisible = true;
        
        this.initializeEventListeners();
        this.initializeTheme();
        this.setupTextareaAutoResize();
        this.loadChatHistory();
    }

    initializeEventListeners() {
        // Send message
        this.sendBtn.addEventListener('click', () => this.sendMessage());
        this.messageInput.addEventListener('keydown', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });

        // Input changes
        this.messageInput.addEventListener('input', () => {
            this.updateSendButton();
        });

        // Theme toggle
        this.themeToggle.addEventListener('click', () => this.toggleTheme());

        // New chat
        this.newChatBtn.addEventListener('click', () => this.newChat());

        // Sidebar toggle (mobile)
        this.sidebarToggle.addEventListener('click', () => this.toggleSidebar());
        this.sidebarOverlay.addEventListener('click', () => this.closeSidebar());
        
        // ChatGPT title click to toggle sidebar
        this.chatgptTitle.addEventListener('click', () => this.toggleSidebarDesktop());

        // User profile dropdown
        this.userProfileBtn.addEventListener('click', (e) => {
            e.stopPropagation();
            this.toggleProfileDropdown();
        });

        // Close dropdown when clicking outside
        document.addEventListener('click', (e) => {
            if (!this.profileDropdown.contains(e.target) && !this.userProfileBtn.contains(e.target)) {
                this.closeProfileDropdown();
            }
        });

        // Example prompts
        document.querySelectorAll('.example-prompt').forEach(prompt => {
            prompt.addEventListener('click', (e) => {
                const text = e.currentTarget.querySelector('.font-semibold').textContent;
                this.messageInput.value = text;
                this.updateSendButton();
                this.messageInput.focus();
            });
        });

        // Responsive sidebar handling
        window.addEventListener('resize', () => {
            if (window.innerWidth >= 1024 && this.sidebarVisible) {
                this.sidebar.classList.remove('hidden');
                this.sidebar.classList.add('visible');
                this.sidebarOverlay.classList.add('hidden');
            } else if (window.innerWidth < 1024) {
                this.sidebar.classList.add('hidden');
                this.sidebar.classList.remove('visible');
            }
        });
    }

    initializeTheme() {
        const savedTheme = localStorage.getItem('theme') || 'light';
        if (savedTheme === 'dark') {
            document.documentElement.classList.add('dark');
        }
    }

    toggleTheme() {
        document.documentElement.classList.toggle('dark');
        const isDark = document.documentElement.classList.contains('dark');
        localStorage.setItem('theme', isDark ? 'dark' : 'light');
    }

    toggleSidebar() {
        this.sidebar.classList.toggle('hidden');
        this.sidebar.classList.toggle('visible');
        this.sidebarOverlay.classList.toggle('hidden');
    }

    closeSidebar() {
        this.sidebar.classList.add('hidden');
        this.sidebar.classList.remove('visible');
        this.sidebarOverlay.classList.add('hidden');
    }
    
    toggleSidebarDesktop() {
        this.sidebarVisible = !this.sidebarVisible;
        
        if (window.innerWidth >= 1024) {
            // Desktop behavior
            if (this.sidebarVisible) {
                this.sidebar.classList.remove('hidden');
                this.sidebar.classList.add('visible');
                this.mainContent.classList.remove('sidebar-hidden');
            } else {
                this.sidebar.classList.add('hidden');
                this.sidebar.classList.remove('visible');
                this.mainContent.classList.add('sidebar-hidden');
            }
        } else {
            // Mobile behavior
            this.toggleSidebar();
        }
    }

    toggleProfileDropdown() {
        this.profileDropdown.classList.toggle('show');
        this.profileDropdown.classList.toggle('hidden');
    }

    closeProfileDropdown() {
        this.profileDropdown.classList.add('hidden');
        this.profileDropdown.classList.remove('show');
    }

    setupTextareaAutoResize() {
        this.messageInput.addEventListener('input', () => {
            this.messageInput.style.height = 'auto';
            this.messageInput.style.height = Math.min(this.messageInput.scrollHeight, 128) + 'px';
        });
    }

    updateSendButton() {
        const hasText = this.messageInput.value.trim().length > 0;
        this.sendBtn.disabled = !hasText;
        
        if (hasText) {
            this.sendBtn.classList.remove('bg-gray-200', 'dark:bg-gray-600');
            this.sendBtn.classList.add('bg-gradient-to-r', 'from-green-500', 'to-green-600');
            this.sendBtn.querySelector('i').classList.remove('text-gray-600', 'dark:text-gray-300');
            this.sendBtn.querySelector('i').classList.add('text-white');
        } else {
            this.sendBtn.classList.remove('bg-gradient-to-r', 'from-green-500', 'to-green-600');
            this.sendBtn.classList.add('bg-gray-200', 'dark:bg-gray-600');
            this.sendBtn.querySelector('i').classList.remove('text-white');
            this.sendBtn.querySelector('i').classList.add('text-gray-600', 'dark:text-gray-300');
        }
    }

    sendMessage() {
        const message = this.messageInput.value.trim();
        if (!message) return;

        // Create new chat if none exists
        if (!this.currentChatId) {
            this.currentChatId = this.createNewChat(message);
        }

        // Hide welcome screen
        if (this.welcomeScreen) {
            this.welcomeScreen.style.display = 'none';
        }

        // Add user message
        this.addMessage(message, 'user');
        
        // Update chat history
        this.updateChatHistory(this.currentChatId, message);
        
        // Clear input
        this.messageInput.value = '';
        this.messageInput.style.height = 'auto';
        this.updateSendButton();

        // Show typing indicator
        this.showTypingIndicator();

        // Call backend API
        setTimeout(() => {
            this.hideTypingIndicator();
            this.generateResponse(message);
        }, 500);
    }

    createNewChat(firstMessage) {
        const chatId = Date.now().toString();
        const chatTitle = this.generateChatTitle(firstMessage);
        
        this.chats.set(chatId, {
            id: chatId,
            title: chatTitle,
            messages: [],
            timestamp: new Date()
        });

        this.addChatToHistory(chatId, chatTitle);
        return chatId;
    }

    generateChatTitle(message) {
        // Generate a short title from the first message
        const words = message.split(' ').slice(0, 4);
        return words.join(' ') + (message.split(' ').length > 4 ? '...' : '');
    }

    addChatToHistory(chatId, title) {
        const chatItem = document.createElement('div');
        chatItem.className = 'chat-history-item px-3 py-2 rounded-lg text-sm text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700 cursor-pointer transition-colors duration-200';
        chatItem.dataset.chatId = chatId;
        
        chatItem.innerHTML = `
            <div class="flex items-center justify-between group">
                <div class="truncate flex-1">${title}</div>
                <div class="opacity-0 group-hover:opacity-100 transition-opacity">
                    <button class="p-1 hover:bg-gray-200 dark:hover:bg-gray-600 rounded text-xs">
                        <i class="fas fa-trash"></i>
                    </button>
                </div>
            </div>
        `;

        chatItem.addEventListener('click', () => this.loadChat(chatId));
        
        // Add to the beginning of today's section
        this.chatHistory.insertBefore(chatItem, this.chatHistory.firstChild);
    }

    updateChatHistory(chatId, message) {
        const chat = this.chats.get(chatId);
        if (chat) {
            chat.messages.push({ content: message, sender: 'user', timestamp: new Date() });
        }
    }

    loadChat(chatId) {
        // This would load a specific chat - for now just highlight the selected item
        document.querySelectorAll('.chat-history-item').forEach(item => {
            item.classList.remove('active');
        });
        
        const selectedItem = document.querySelector(`[data-chat-id="${chatId}"]`);
        if (selectedItem) {
            selectedItem.classList.add('active');
        }
        
        this.currentChatId = chatId;
        
        // Close sidebar on mobile after selection
        if (window.innerWidth < 1024) {
            this.closeSidebar();
        }
    }

    loadChatHistory() {
        // Load existing chats from localStorage
        const savedChats = localStorage.getItem('chatHistory');
        if (savedChats) {
            try {
                const chats = JSON.parse(savedChats);
                chats.forEach(chat => {
                    this.chats.set(chat.id, chat);
                    this.addChatToHistory(chat.id, chat.title);
                });
            } catch (e) {
                console.error('Error loading chat history:', e);
            }
        }
    }

    saveChatHistory() {
        const chatsArray = Array.from(this.chats.values());
        localStorage.setItem('chatHistory', JSON.stringify(chatsArray));
    }

    addMessage(content, sender, isHtml = false) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message-enter`;

        const timestamp = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        
        if (sender === 'user') {
            messageDiv.innerHTML = `
                <div class="px-4 py-6">
                    <div class="max-w-4xl mx-auto flex gap-4 justify-end">
                        <div class="flex-1 message-content text-right max-w-2xl">
                            <div class="inline-block bg-blue-500 text-white rounded-2xl px-4 py-2 max-w-full break-words">
                                ${this.escapeHtml(content)}
                            </div>
                            <div class="text-xs text-gray-500 dark:text-gray-400 mt-2">${timestamp}</div>
                        </div>
                        <div class="avatar user-avatar flex items-center justify-center">
                            <i class="fas fa-user text-white text-sm"></i>
                        </div>
                    </div>
                </div>
            `;
        } else {
            messageDiv.innerHTML = `
                <div class="px-4 py-6">
                    <div class="max-w-4xl mx-auto flex gap-4">
                        <div class="avatar assistant-avatar flex items-center justify-center">
                            <i class="fas fa-robot text-white text-sm"></i>
                        </div>
                        <div class="flex-1 message-content max-w-2xl">
                            <div class="inline-block bg-gray-100 dark:bg-gray-700 text-gray-900 dark:text-gray-100 rounded-2xl px-4 py-2 max-w-full break-words">
                                ${isHtml ? content : this.formatMessage(content)}
                            </div>
                            <div class="text-xs text-gray-500 dark:text-gray-400 mt-2">${timestamp}</div>
                        </div>
                    </div>
                </div>
            `;
        }

        this.messagesContainer.appendChild(messageDiv);
        this.scrollToBottom();
    }

    showTypingIndicator() {
        const typingDiv = document.createElement('div');
        typingDiv.id = 'typingIndicator';
        typingDiv.innerHTML = `
            <div class="px-4 py-6">
                <div class="max-w-4xl mx-auto flex gap-4">
                    <div class="avatar assistant-avatar flex items-center justify-center">
                        <i class="fas fa-robot text-white text-sm"></i>
                    </div>
                    <div class="flex-1">
                        <div class="typing-indicator">
                            <div class="typing-dot"></div>
                            <div class="typing-dot"></div>
                            <div class="typing-dot"></div>
                        </div>
                    </div>
                </div>
            </div>
        `;
        this.messagesContainer.appendChild(typingDiv);
        this.scrollToBottom();
    }

    hideTypingIndicator() {
        const typingIndicator = document.getElementById('typingIndicator');
        if (typingIndicator) {
            typingIndicator.remove();
        }
    }

    async generateResponse(userMessage) {
        try {
            // Make API call to the backend
            const response = await fetch('/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    message: userMessage,
                    language: 'en'
                })
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const data = await response.json();
            
            if (data.status === 'success') {
                this.addMessage(data.response, 'assistant', true);
            } else {
                this.addMessage('Sorry, I encountered an error processing your request. Please try again.', 'assistant');
            }
        } catch (error) {
            console.error('Error calling chat API:', error);
            
            // Fallback to default responses if API fails
            const fallbackResponses = [
                "I'm sorry, I'm having trouble connecting to my services right now. Please try again in a moment.",
                "I understand you're looking for information about government schemes. I'm currently experiencing connectivity issues, but I'm here to help you find the right schemes for your needs.",
                "I apologize for the technical difficulty. I'm designed to help you discover government schemes and benefits you may be eligible for."
            ];
            
            const fallbackResponse = fallbackResponses[Math.floor(Math.random() * fallbackResponses.length)];
            this.addMessage(fallbackResponse, 'assistant');
        }
        
        // Update chat with assistant response  
        if (this.currentChatId) {
            const chat = this.chats.get(this.currentChatId);
            if (chat) {
                this.saveChatHistory();
            }
        }
    }

    formatMessage(text) {
        // Convert markdown-style formatting to HTML
        let formatted = text
            .replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>')
            .replace(/\*(.*?)\*/g, '<em>$1</em>')
            .replace(/`(.*?)`/g, '<code>$1</code>')
            .replace(/```([\s\S]*?)```/g, '<pre><code>$1</code></pre>')
            .replace(/^• (.*$)/gim, '<li>$1</li>')
            .replace(/^- (.*$)/gim, '<li>$1</li>')
            .replace(/\n\n/g, '</p><p>')
            .replace(/\n/g, '<br>');

        // Wrap in paragraphs if there are any
        if (formatted.includes('</p><p>')) {
            formatted = '<p>' + formatted + '</p>';
        }

        // Wrap list items in ul
        if (formatted.includes('<li>')) {
            formatted = formatted.replace(/(<li>.*<\/li>)/gs, '<ul>$1</ul>');
        }

        return formatted;
    }

    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    scrollToBottom() {
        setTimeout(() => {
            this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;
        }, 100);
    }

    newChat() {
        // Clear current conversation
        this.messagesContainer.innerHTML = '';
        this.currentChatId = null;
        
        // Show welcome screen
        if (this.welcomeScreen) {
            this.welcomeScreen.style.display = 'flex';
        }
        
        // Clear active chat highlighting
        document.querySelectorAll('.chat-history-item').forEach(item => {
            item.classList.remove('active');
        });
        
        // Focus on input
        this.messageInput.focus();
    }
}

// Additional Eligibility Check Functions
class EligibilityChecker {
    constructor(chatGPT) {
        this.chatGPT = chatGPT;
    }

    async checkEligibility(age, income, occupation) {
        try {
            const response = await fetch('/check-eligibility', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    age: age,
                    income: income,
                    occupation: occupation
                })
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const data = await response.json();
            
            if (data.status === 'success') {
                return {
                    success: true,
                    response: data.response,
                    schemes: data.schemes,
                    eligibleCount: data.eligible_count
                };
            } else {
                return {
                    success: false,
                    error: data.error || 'Unknown error occurred'
                };
            }
        } catch (error) {
            console.error('Error checking eligibility:', error);
            return {
                success: false,
                error: 'Unable to connect to eligibility service. Please try again later.'
            };
        }
    }

    async getSchemes(category = '') {
        try {
            const url = category ? `/get-schemes?category=${encodeURIComponent(category)}` : '/get-schemes';
            const response = await fetch(url);

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const data = await response.json();
            
            if (data.status === 'success') {
                return {
                    success: true,
                    schemes: data.schemes,
                    count: data.count
                };
            } else {
                return {
                    success: false,
                    error: 'Unable to fetch schemes'
                };
            }
        } catch (error) {
            console.error('Error fetching schemes:', error);
            return {
                success: false,
                error: 'Unable to connect to schemes service. Please try again later.'
            };
        }
    }
}

// Initialize the chatbot when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.chatGPT = new ChatGPT();
    window.eligibilityChecker = new EligibilityChecker(window.chatGPT);
    
    // Add any additional initialization here
    console.log('Scheme Chatbot initialized successfully');
});
