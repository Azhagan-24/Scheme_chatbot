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
        this.chatgptTitle = document.getElementById('chatgptTitle'); // May not exist
        this.mainContent = document.querySelector('.flex-1');
        
        this.currentChatId = null;
        this.chats = new Map();
        this.sidebarVisible = true;
        this.sidebarHidden = true; // Start hidden
        
        this.initializeEventListeners();
        this.initializeTheme();
        this.setupTextareaAutoResize();
        this.loadChatHistory();
    }

    initializeEventListeners() {
        // Send message
        if (this.sendBtn) {
            this.sendBtn.addEventListener('click', () => this.sendMessage());
        }
        
        if (this.messageInput) {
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
        }

        // Theme toggle
        if (this.themeToggle) {
            this.themeToggle.addEventListener('click', () => this.toggleTheme());
        }

        // New chat
        if (this.newChatBtn) {
            this.newChatBtn.addEventListener('click', () => this.newChat());
        }

        // Sidebar toggle (mobile)
        if (this.sidebarToggle) {
            this.sidebarToggle.addEventListener('click', () => this.toggleSidebar());
        }
        if (this.sidebarOverlay) {
            this.sidebarOverlay.addEventListener('click', () => this.closeSidebar());
        }
        
        // Header logo toggle (slide animation)
        const headerLogoToggle = document.getElementById('headerLogoToggle');
        
        if (headerLogoToggle) {
            // Remove the click handler since sidebar is removed
            // headerLogoToggle.addEventListener('click', () => this.toggleSidebarSlide());
        }
        
        // ChatGPT title click to toggle sidebar (only if exists)
        if (this.chatgptTitle) {
            this.chatgptTitle.addEventListener('click', () => this.toggleSidebarDesktop());
        }

        // User profile dropdown
        if (this.userProfileBtn) {
            this.userProfileBtn.addEventListener('click', (e) => {
                e.stopPropagation();
                this.toggleProfileDropdown();
            });
        }

        // Close dropdown when clicking outside
        if (this.profileDropdown && this.userProfileBtn) {
            document.addEventListener('click', (e) => {
                if (!this.profileDropdown.contains(e.target) && !this.userProfileBtn.contains(e.target)) {
                    this.closeProfileDropdown();
                }
            });
        }

        // Example prompts
        document.querySelectorAll('.example-prompt').forEach(prompt => {
            prompt.addEventListener('click', (e) => {
                const textElement = e.currentTarget.querySelector('.font-semibold');
                if (textElement && this.messageInput) {
                    this.messageInput.value = textElement.textContent;
                    this.updateSendButton();
                    this.messageInput.focus();
                }
            });
        });

        // Responsive sidebar handling
        window.addEventListener('resize', () => {
            if (this.sidebar && this.sidebarOverlay) {
                if (window.innerWidth >= 1024 && this.sidebarVisible) {
                    this.sidebar.classList.remove('hidden');
                    this.sidebar.classList.add('visible');
                    this.sidebarOverlay.classList.add('hidden');
                } else if (window.innerWidth < 1024) {
                    this.sidebar.classList.add('hidden');
                    this.sidebar.classList.remove('visible');
                }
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
        if (!this.sidebar || !this.sidebarOverlay) return;
        
        this.sidebar.classList.toggle('hidden');
        this.sidebar.classList.toggle('visible');
        this.sidebarOverlay.classList.toggle('hidden');
    }

    closeSidebar() {
        if (!this.sidebar || !this.sidebarOverlay) return;
        
        this.sidebar.classList.add('hidden');
        this.sidebar.classList.remove('visible');
        this.sidebarOverlay.classList.add('hidden');
    }
    
    toggleSidebarDesktop() {
        if (!this.sidebar) return;
        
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

    toggleSidebarSlide() {
        const sidebar = document.getElementById('sidebar');
        
        if (!sidebar) return;
        
        if (this.sidebarHidden) {
            // Show sidebar (slide in from left)
            sidebar.classList.remove('-translate-x-full');
            sidebar.classList.add('translate-x-0');
            this.sidebarHidden = false;
        } else {
            // Hide sidebar (slide out to left)
            sidebar.classList.remove('translate-x-0');
            sidebar.classList.add('-translate-x-full');
            this.sidebarHidden = true;
        }
    }

    toggleProfileDropdown() {
        if (!this.profileDropdown) return;
        
        this.profileDropdown.classList.toggle('show');
        this.profileDropdown.classList.toggle('hidden');
    }

    closeProfileDropdown() {
        if (!this.profileDropdown) return;
        
        this.profileDropdown.classList.add('hidden');
        this.profileDropdown.classList.remove('show');
    }

    setupTextareaAutoResize() {
        if (this.messageInput) {
            this.messageInput.addEventListener('input', () => {
                this.messageInput.style.height = 'auto';
                this.messageInput.style.height = Math.min(this.messageInput.scrollHeight, 128) + 'px';
            });
        }
    }

    updateSendButton() {
        if (!this.sendBtn || !this.messageInput) return;
        
        const hasText = this.messageInput.value.trim().length > 0;
        this.sendBtn.disabled = !hasText;
        
        const iconElement = this.sendBtn.querySelector('i');
        if (!iconElement) return;
        
        if (hasText) {
            this.sendBtn.classList.remove('bg-gray-200', 'dark:bg-gray-600');
            this.sendBtn.classList.add('bg-gradient-to-r', 'from-green-500', 'to-green-600');
            iconElement.classList.remove('text-gray-600', 'dark:text-gray-300');
            iconElement.classList.add('text-white');
        } else {
            this.sendBtn.classList.remove('bg-gradient-to-r', 'from-green-500', 'to-green-600');
            this.sendBtn.classList.add('bg-gray-200', 'dark:bg-gray-600');
            iconElement.classList.remove('text-white');
            iconElement.classList.add('text-gray-600', 'dark:text-gray-300');
        }
    }

    sendMessage() {
        const message = this.messageInput.value.trim();
        if (!message) return;

        // Disable input during processing to prevent spam
        this.setInputDisabled(true);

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

        // Show enhanced typing indicator immediately
        this.showEnhancedTypingIndicator();

        // Call backend API with no artificial delay
        this.generateResponse(message);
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
        // Skip if no chat history element exists (sidebar may be removed or disabled)
        if (!this.chatHistory) {
            // Silently skip - this is normal if sidebar is not present in the UI
            return;
        }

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
        
        // Close sidebar on mobile after selection (only if sidebar exists)
        if (window.innerWidth < 1024 && this.sidebar) {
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
            // Simple assistant message without complex formatting
            messageDiv.innerHTML = `
                <div class="px-4 py-6">
                    <div class="max-w-4xl mx-auto flex gap-4">
                        <div class="avatar assistant-avatar flex items-center justify-center">
                            <i class="fas fa-robot text-white text-sm"></i>
                        </div>
                        <div class="flex-1 message-content max-w-2xl">
                            <div class="inline-block bg-gray-100 dark:bg-gray-700 text-gray-900 dark:text-gray-100 rounded-2xl px-4 py-2 max-w-full break-words">
                                ${this.escapeHtml(content)}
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

    typeResponse(responseText) {
        // Create assistant message container
        const messageDiv = document.createElement('div');
        messageDiv.className = `message-enter`;

        const timestamp = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        
        messageDiv.innerHTML = `
            <div class="px-4 py-6">
                <div class="max-w-4xl mx-auto flex gap-4">
                    <div class="avatar assistant-avatar flex items-center justify-center">
                        <i class="fas fa-robot text-white text-sm"></i>
                    </div>
                    <div class="flex-1 message-content max-w-2xl">
                        <div id="response-text" class="inline-block bg-gray-100 dark:bg-gray-700 text-gray-900 dark:text-gray-100 rounded-2xl px-4 py-2 max-w-full break-words">
                            <!-- Text will be typed here -->
                        </div>
                        <div class="text-xs text-gray-500 dark:text-gray-400 mt-2">${timestamp}</div>
                    </div>
                </div>
            </div>
        `;
        
        this.messagesContainer.appendChild(messageDiv);
        
        // Get the response container and start typing
        const responseContainer = messageDiv.querySelector('#response-text');
        this.typeText(responseContainer, responseText);
        
        this.scrollToBottom();
    }

    typeText(element, text) {
        let i = 0;
        element.innerHTML = ''; // Clear existing content
        
        // Convert text to preserve formatting while typing character by character
        const lines = text.split('\n');
        let formattedText = '';
        
        // Process each line to maintain formatting
        lines.forEach((line, index) => {
            if (line.trim() === '') {
                formattedText += '\n';
            } else if (line.includes('**') && line.includes('**')) {
                // Handle bold text
                formattedText += line.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>') + '\n';
            } else {
                formattedText += line + '\n';
            }
        });
        
        // Convert newlines to proper HTML breaks
        formattedText = formattedText.replace(/\n/g, '<br>');
        
        const typeChar = () => {
            if (i < text.length) {
                // Get current character
                const char = text.charAt(i);
                
                // Handle special formatting while typing
                if (char === '\n') {
                    element.innerHTML += '<br>';
                } else {
                    element.innerHTML += char;
                }
                
                i++;
                this.scrollToBottom();
                
                // Slightly faster typing for better UX (20ms instead of 30ms)
                setTimeout(typeChar, 20);
            } else {
                // After typing is complete, apply proper formatting
                this.applyFinalFormatting(element);
            }
        };
        
        typeChar();
    }
    
    applyFinalFormatting(element) {
        // Apply final formatting to the typed text
        let content = element.innerHTML;
        
        // Convert **text** to bold after typing is complete
        content = content.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
        
        // Ensure proper line breaks are maintained
        element.innerHTML = content;
    }

    showTypingIndicator() {
        try {
            if (!this.messagesContainer) return;
            
            const typingDiv = document.createElement('div');
            typingDiv.id = 'typingIndicator';
            typingDiv.innerHTML = `
                <div class="px-4 py-6">
                    <div class="max-w-4xl mx-auto flex gap-4">
                        <div class="avatar assistant-avatar flex items-center justify-center">
                            <i class="fas fa-robot text-white text-sm"></i>
                        </div>
                        <div class="flex-1">
                            <div class="inline-block bg-gray-100 dark:bg-gray-700 text-gray-900 dark:text-gray-100 rounded-2xl px-4 py-2">
                                <div class="typing-indicator">
                                    <span class="typing-text">SchemifyBot is thinking</span>
                                    <div class="typing-dots">
                                        <div class="typing-dot"></div>
                                        <div class="typing-dot"></div>
                                        <div class="typing-dot"></div>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            `;
            this.messagesContainer.appendChild(typingDiv);
            this.scrollToBottom();
        } catch (error) {
            // Silently handle typing indicator errors
        }
    }

    hideTypingIndicator() {
        try {
            const typingIndicator = document.getElementById('typingIndicator');
            if (typingIndicator) {
                typingIndicator.remove();
            }
        } catch (error) {
            // Silently handle typing indicator errors
        }
    }

    showEnhancedTypingIndicator() {
        try {
            if (!this.messagesContainer) return;
            
            const typingDiv = document.createElement('div');
            typingDiv.id = 'typingIndicator';
            typingDiv.innerHTML = `
                <div class="px-4 py-6">
                    <div class="max-w-4xl mx-auto flex gap-4">
                        <div class="avatar assistant-avatar flex items-center justify-center">
                            <i class="fas fa-robot text-white text-sm"></i>
                        </div>
                        <div class="flex-1">
                            <div class="inline-block bg-gray-100 dark:bg-gray-700 text-gray-900 dark:text-gray-100 rounded-2xl px-4 py-2">
                                <div class="typing-indicator">
                                    <span class="typing-text" id="typingText">SchemifyBot is thinking</span>
                                    <div class="typing-dots">
                                        <div class="typing-dot"></div>
                                        <div class="typing-dot"></div>
                                        <div class="typing-dot"></div>
                                    </div>
                                </div>
                            </div>
                        </div>
                    </div>
                </div>
            `;
            this.messagesContainer.appendChild(typingDiv);
            this.scrollToBottom();
        } catch (error) {
            // Silently handle typing indicator errors
        }
    }

    updateTypingIndicator(message) {
        try {
            const typingText = document.getElementById('typingText');
            if (typingText) {
                typingText.textContent = message;
            }
        } catch (error) {
            // Silently handle typing indicator errors
        }
    }

    setInputDisabled(disabled) {
        try {
            if (this.messageInput) {
                this.messageInput.disabled = disabled;
                this.messageInput.style.opacity = disabled ? '0.6' : '1';
                this.messageInput.style.cursor = disabled ? 'not-allowed' : 'text';
            }
            
            if (this.sendBtn) {
                this.sendBtn.disabled = disabled;
                this.sendBtn.style.opacity = disabled ? '0.6' : '1';
                this.sendBtn.style.cursor = disabled ? 'not-allowed' : 'pointer';
            }
        } catch (error) {
            // Silently handle input disable errors
        }
    }

    async generateResponse(userMessage) {
        try {
            // Update typing indicator to show processing
            this.updateTypingIndicator("Typing...");
            
            // Create abort controller for timeout
            const controller = new AbortController();
            const timeoutId = setTimeout(() => controller.abort(), 30000); // 30 second timeout
            
            // Simulate processing phases for better user feedback
            await new Promise(resolve => setTimeout(resolve, 800));
            this.updateTypingIndicator("Typing...");
            
            await new Promise(resolve => setTimeout(resolve, 600));
            this.updateTypingIndicator("Typing...");
            
            // Make API call to the backend with better error handling
            const response = await fetch('/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'Accept': 'application/json',
                },
                body: JSON.stringify({
                    message: userMessage,
                    language: 'en'
                }),
                signal: controller.signal,
                credentials: 'same-origin'
            });

            clearTimeout(timeoutId); // Clear timeout if request completes

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const data = await response.json();
            
            // Show final processing state
            this.updateTypingIndicator("Typing...");
            await new Promise(resolve => setTimeout(resolve, 400));
            
            // Hide typing indicator before showing response
            this.hideTypingIndicator();
            
            // Re-enable input
            this.setInputDisabled(false);
            
            if (data.status === 'success') {
                // Use the new conversational response with improved typing
                this.typeResponse(data.response);
                
                // Store user profile if provided
                if (data.user_profile) {
                    console.log('User profile updated:', data.user_profile);
                }
            } else {
                this.typeResponse('Sorry, I encountered an error processing your request. Please try again.');
            }
        } catch (error) {
            console.error('Error calling chat API:', error);
            
            // Hide typing indicator and re-enable input on error
            this.hideTypingIndicator();
            this.setInputDisabled(false);
            
            // Enhanced error handling for different types of failures
            let fallbackResponse;
            
            if (error.name === 'AbortError') {
                fallbackResponse = "I'm taking a bit longer than usual to respond. Let me try to help you anyway! Could you tell me what type of government scheme you're looking for?";
            } else if (error.message.includes('Failed to fetch') || error.message.includes('CONNECTION_RESET') || error.message.includes('fetch')) {
                fallbackResponse = "I'm having some connectivity issues right now, but I'm still here to help! I specialize in finding government schemes for people like you. Could you tell me your state and what kind of assistance you need?";
            } else {
                fallbackResponse = "I'm experiencing some technical difficulties, but don't worry! I'm SchemifyBot and I'm here to help you discover government schemes. What state are you from and what type of help are you looking for?";
            }
            
            this.typeResponse(fallbackResponse);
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
        try {
            if (this.messagesContainer) {
                setTimeout(() => {
                    this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;
                }, 100);
            }
        } catch (error) {
            // Silently handle scroll errors
        }
    }

    newChat() {
        // Clear current conversation
        this.messagesContainer.innerHTML = '';
        this.currentChatId = null;

        // Ensure welcome screen is present and visible with animation
        if (this.welcomeScreen) {
            if (!this.messagesContainer.contains(this.welcomeScreen)) {
                this.messagesContainer.appendChild(this.welcomeScreen);
            }
            this.welcomeScreen.style.display = 'flex';
            this.welcomeScreen.classList.remove('fade-in'); // reset if needed
            // Trigger reflow for restart animation
            void this.welcomeScreen.offsetWidth;
            this.welcomeScreen.classList.add('fade-in');
        }

        // Clear active chat highlighting
        document.querySelectorAll('.chat-history-item').forEach(item => {
            item.classList.remove('active');
        });

        // Focus on input
        if (this.messageInput) {
            this.messageInput.focus();
        }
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
    console.log('SchemifyBot initialized successfully');
});
