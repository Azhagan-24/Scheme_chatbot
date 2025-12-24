// Enhanced SchemifyBot with Modal Functionality and Image Upload
class EnhancedChatGPT {
    constructor() {
        this.messagesContainer = document.getElementById('messagesContainer');
        this.messageInput = document.getElementById('messageInput');
        this.sendBtn = document.getElementById('sendBtn');
        this.themeToggle = document.getElementById('themeToggle');
        this.newChatBtn = document.getElementById('newChatBtn');
        this.welcomeScreen = document.getElementById('welcomeScreen');
        this.userProfileBtn = document.getElementById('userProfileBtn');
        this.profileDropdown = document.getElementById('profileDropdown');
        this.mainContent = document.querySelector('.flex-1');
        
        // File upload elements
        this.fileInput = document.getElementById('fileInput');
        this.attachBtn = document.getElementById('attachBtn');
        this.imagePreviewContainer = document.getElementById('imagePreviewContainer');
        this.imagePreview = document.getElementById('imagePreview');
        this.removeImageBtn = document.getElementById('removeImage');
        this.uploadProgress = document.getElementById('uploadProgress');
        this.progressBar = document.getElementById('progressBar');
        
        // Debug: Check if elements are found
        console.log('Image upload elements found:', {
            fileInput: !!this.fileInput,
            attachBtn: !!this.attachBtn,
            imagePreviewContainer: !!this.imagePreviewContainer,
            imagePreview: !!this.imagePreview,
            removeImageBtn: !!this.removeImageBtn
        });
        
        // Modal elements
        this.chatbotModal = document.getElementById('chatbotModal');
        this.eligibilityModal = document.getElementById('eligibilityModal');
        this.resourcesModal = document.getElementById('resourcesModal');
        
        this.currentChatId = null;
        this.chats = new Map();
        this.uploadedImage = null;
        
        this.initializeEventListeners();
        this.initializeTheme();
        this.setupTextareaAutoResize();
    }

    initializeEventListeners() {
        // Basic chat functionality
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

        // File upload functionality
        if (this.attachBtn && this.fileInput) {
            this.attachBtn.addEventListener('click', () => {
                console.log('Attach button clicked, opening file dialog...');
                this.fileInput.click();
            });
            this.fileInput.addEventListener('change', (e) => this.handleFileSelection(e));
        } else {
            console.error('File upload elements not found:', {
                attachBtn: !!this.attachBtn,
                fileInput: !!this.fileInput
            });
        }
        
        if (this.removeImageBtn) {
            this.removeImageBtn.addEventListener('click', () => this.removeImage());
        }

        // Modal functionality
        this.initializeModalListeners();

        // Container click handlers
        this.initializeContainerListeners();

        // User profile dropdown
        if (this.userProfileBtn) {
            this.userProfileBtn.addEventListener('click', (e) => {
                e.stopPropagation();
                this.toggleProfileDropdown();
            });
        }

        // Close dropdown when clicking outside
        document.addEventListener('click', (e) => {
            if (this.profileDropdown && !this.profileDropdown.contains(e.target) && !this.userProfileBtn?.contains(e.target)) {
                this.closeProfileDropdown();
            }
        });
    }

    initializeContainerListeners() {
        // Container 1: Chatbot
        const chatbotBtn = document.getElementById('chatbotBtn');
        if (chatbotBtn) {
            chatbotBtn.addEventListener('click', () => this.openChatbotModal());
        }

        // Container 2: Eligibility Checker
        const eligibilityBtn = document.getElementById('eligibilityBtn');
        if (eligibilityBtn) {
            eligibilityBtn.addEventListener('click', () => this.openEligibilityModal());
        }

        // Container 3: Resources/Help
        const resourcesBtn = document.getElementById('resourcesBtn');
        if (resourcesBtn) {
            resourcesBtn.addEventListener('click', () => this.openResourcesModal());
        }
    }

    initializeModalListeners() {
        // Chatbot Modal
        const closeChatbotModal = document.getElementById('closeChatbotModal');
        const startChatting = document.getElementById('startChatting');
        
        if (closeChatbotModal) {
            closeChatbotModal.addEventListener('click', () => this.closeChatbotModal());
        }
        if (startChatting) {
            startChatting.addEventListener('click', () => {
                this.closeChatbotModal();
                if (this.messageInput) {
                    this.messageInput.focus();
                }
            });
        }

        // Eligibility Modal
        const closeEligibilityModal = document.getElementById('closeEligibilityModal');
        const cancelEligibility = document.getElementById('cancelEligibility');
        const eligibilityForm = document.getElementById('eligibilityForm');
        
        if (closeEligibilityModal) {
            closeEligibilityModal.addEventListener('click', () => this.closeEligibilityModal());
        }
        if (cancelEligibility) {
            cancelEligibility.addEventListener('click', () => this.closeEligibilityModal());
        }
        if (eligibilityForm) {
            eligibilityForm.addEventListener('submit', (e) => this.handleEligibilityCheck(e));
        }

        // Resources Modal
        const closeResourcesModal = document.getElementById('closeResourcesModal');
        if (closeResourcesModal) {
            closeResourcesModal.addEventListener('click', () => this.closeResourcesModal());
        }

        // Close modals when clicking outside
        [this.chatbotModal, this.eligibilityModal, this.resourcesModal].forEach(modal => {
            if (modal) {
                modal.addEventListener('click', (e) => {
                    if (e.target === modal) {
                        this.closeAllModals();
                    }
                });
            }
        });
    }

    // Modal Management
    openChatbotModal() {
        if (this.chatbotModal) {
            this.chatbotModal.classList.remove('hidden');
        }
    }

    closeChatbotModal() {
        if (this.chatbotModal) {
            this.chatbotModal.classList.add('hidden');
        }
    }

    openEligibilityModal() {
        if (this.eligibilityModal) {
            this.eligibilityModal.classList.remove('hidden');
        }
    }

    closeEligibilityModal() {
        if (this.eligibilityModal) {
            this.eligibilityModal.classList.add('hidden');
            // Reset form
            const form = document.getElementById('eligibilityForm');
            const results = document.getElementById('eligibilityResults');
            if (form) form.reset();
            if (results) results.classList.add('hidden');
        }
    }

    openResourcesModal() {
        if (this.resourcesModal) {
            this.resourcesModal.classList.remove('hidden');
        }
    }

    closeResourcesModal() {
        if (this.resourcesModal) {
            this.resourcesModal.classList.add('hidden');
        }
    }

    closeAllModals() {
        [this.chatbotModal, this.eligibilityModal, this.languageModal, this.resourcesModal].forEach(modal => {
            if (modal) {
                modal.classList.add('hidden');
            }
        });
    }

    // File Upload Functionality
    handleFileSelection(event) {
        const file = event.target.files[0];
        console.log('File selected:', file);
        if (!file) return;

        // Validate file type
        if (!file.type.startsWith('image/')) {
            alert('Please select an image file.');
            return;
        }

        // Validate file size (max 5MB)
        if (file.size > 5 * 1024 * 1024) {
            alert('Please select an image smaller than 5MB.');
            return;
        }

        console.log('File validation passed, showing preview...');
        this.displayImagePreview(file);
        this.uploadedImage = file;
        this.updateSendButton(); // Update send button state
    }

    displayImagePreview(file) {
        const reader = new FileReader();
        reader.onload = (e) => {
            if (this.imagePreview) {
                this.imagePreview.src = e.target.result;
            }
            if (this.imagePreviewContainer) {
                this.imagePreviewContainer.classList.remove('hidden');
            }
        };
        reader.readAsDataURL(file);
    }

    removeImage() {
        this.uploadedImage = null;
        if (this.imagePreviewContainer) {
            this.imagePreviewContainer.classList.add('hidden');
        }
        if (this.imagePreview) {
            this.imagePreview.src = '';
        }
        if (this.fileInput) {
            this.fileInput.value = '';
        }
    }

    async uploadImage(file) {
        if (!file) return null;

        const formData = new FormData();
        formData.append('file', file);

        try {
            // Show progress
            if (this.uploadProgress) {
                this.uploadProgress.classList.remove('hidden');
            }

            const response = await fetch('/upload', {
                method: 'POST',
                body: formData,
                onUploadProgress: (progressEvent) => {
                    const percentCompleted = Math.round((progressEvent.loaded * 100) / progressEvent.total);
                    if (this.progressBar) {
                        this.progressBar.style.width = percentCompleted + '%';
                    }
                }
            });

            const data = await response.json();

            // Hide progress
            if (this.uploadProgress) {
                this.uploadProgress.classList.add('hidden');
            }

            if (data.success) {
                return data.filename;
            } else {
                throw new Error(data.error || 'Upload failed');
            }
        } catch (error) {
            console.error('Upload error:', error);
            alert('Failed to upload image. Please try again.');
            return null;
        }
    }

    // Eligibility Check
    async handleEligibilityCheck(event) {
        event.preventDefault();
        
        const formData = new FormData(event.target);
        const age = formData.get('age');
        const income = formData.get('income');
        const occupation = formData.get('occupation');

        const resultsContainer = document.getElementById('eligibilityResults');
        const resultsContent = document.getElementById('eligibilityContent');
        
        if (!resultsContainer || !resultsContent) return;

        resultsContent.innerHTML = '<div class="flex items-center space-x-2"><i class="fas fa-spinner fa-spin"></i><span>Checking eligibility...</span></div>';
        resultsContainer.classList.remove('hidden');

        try {
            const response = await fetch('/check-eligibility', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    age: parseInt(age),
                    income: parseInt(income),
                    occupation: occupation
                })
            });

            const data = await response.json();

            if (data.status === 'success') {
                resultsContent.innerHTML = `
                    <div class="text-green-600 dark:text-green-400 font-medium mb-2">
                        <i class="fas fa-check-circle mr-2"></i>Found ${data.eligible_count || 0} eligible schemes
                    </div>
                    <div class="text-gray-700 dark:text-gray-300">${data.response}</div>
                `;
                
                // Also add to chat
                this.addMessage(`Eligibility check results: ${data.response}`, 'assistant');
            } else {
                resultsContent.innerHTML = `
                    <div class="text-red-600 dark:text-red-400">
                        <i class="fas fa-exclamation-triangle mr-2"></i>Error: ${data.error || 'Failed to check eligibility'}
                    </div>
                `;
            }
        } catch (error) {
            console.error('Eligibility check error:', error);
            resultsContent.innerHTML = `
                <div class="text-red-600 dark:text-red-400">
                    <i class="fas fa-exclamation-triangle mr-2"></i>Unable to check eligibility. Please try again.
                </div>
            `;
        }
    }

    // Enhanced Message Sending with Image Support
    async sendMessage() {
        const message = this.messageInput.value.trim();
        if (!message && !this.uploadedImage) return;

        // Disable input during processing
        this.setInputDisabled(true);

        let uploadedFileName = null;
        
        // Upload image if present
        if (this.uploadedImage) {
            uploadedFileName = await this.uploadImage(this.uploadedImage);
            if (!uploadedFileName) {
                this.setInputDisabled(false);
                return;
            }
        }

        // Create new chat if none exists
        if (!this.currentChatId) {
            this.currentChatId = this.createNewChat(message || 'Image upload');
        }

        // Hide welcome screen
        if (this.welcomeScreen) {
            this.welcomeScreen.style.display = 'none';
        }

        // Add user message with image if present
        this.addMessage(message, 'user', uploadedFileName);
        
        // Clear input and image
        if (this.messageInput) {
            this.messageInput.value = '';
            this.messageInput.style.height = 'auto';
        }
        this.removeImage();
        this.updateSendButton();

        // Show typing indicator
        this.showEnhancedTypingIndicator();

        // Generate response
        this.generateResponse(message, uploadedFileName);
    }

    async generateResponse(userMessage, imageFileName = null) {
        try {
            this.updateTypingIndicator("Processing your request...");
            
            const requestBody = {
                message: userMessage
            };

            if (imageFileName) {
                requestBody.image = imageFileName;
            }

            const response = await fetch('/chat', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify(requestBody)
            });

            if (!response.ok) {
                throw new Error(`HTTP error! status: ${response.status}`);
            }

            const data = await response.json();
            
            this.hideTypingIndicator();
            this.setInputDisabled(false);
            
            if (data.status === 'success') {
                this.typeResponse(data.response);
            } else {
                this.typeResponse('Sorry, I encountered an error. Please try again.');
            }
        } catch (error) {
            console.error('Error:', error);
            this.hideTypingIndicator();
            this.setInputDisabled(false);
            
            let fallbackResponse = "I'm having some technical difficulties, but I'm here to help! ";
            fallbackResponse += "I can assist you with finding government schemes. What state are you from and what kind of assistance do you need?";
            
            this.typeResponse(fallbackResponse);
        }
    }

    // Enhanced message display with image support
    addMessage(content, sender, imageFileName = null) {
        const messageDiv = document.createElement('div');
        messageDiv.className = 'message-enter';

        const timestamp = new Date().toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' });
        
        let imageHtml = '';
        if (imageFileName && sender === 'user') {
            imageHtml = `
                <div class="mt-2">
                    <img src="/uploads/${imageFileName}" alt="Uploaded image" class="max-w-xs rounded-lg border border-gray-200">
                </div>
            `;
        }
        
        if (sender === 'user') {
            messageDiv.innerHTML = `
                <div class="px-4 py-6">
                    <div class="max-w-4xl mx-auto flex gap-4 justify-end">
                        <div class="flex-1 message-content text-right max-w-2xl">
                            <div class="inline-block bg-blue-500 text-white rounded-2xl px-4 py-2 max-w-full break-words">
                                ${this.escapeHtml(content)}
                                ${imageHtml}
                            </div>
                            <div class="text-xs text-gray-500 dark:text-gray-400 mt-2">${timestamp}</div>
                        </div>
                        <div class="avatar user-avatar flex items-center justify-center">
                            <i class="fas fa-user text-white text-sm"></i>
                        </div>
                    </div>
                </div>
            `;
        } else if (sender === 'system') {
            messageDiv.innerHTML = `
                <div class="px-4 py-6">
                    <div class="max-w-4xl mx-auto">
                        <div class="bg-yellow-50 dark:bg-yellow-900 border border-yellow-200 dark:border-yellow-700 rounded-lg p-4">
                            <div class="flex items-center space-x-2">
                                <i class="fas fa-info-circle text-yellow-600 dark:text-yellow-400"></i>
                                <span class="text-yellow-800 dark:text-yellow-200">${this.escapeHtml(content)}</span>
                            </div>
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

    // Inherit other methods from the original ChatGPT class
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
        const hasImage = this.uploadedImage !== null;
        const canSend = hasText || hasImage;
        
        this.sendBtn.disabled = !canSend;
        
        const iconElement = this.sendBtn.querySelector('i');
        if (!iconElement) return;
        
        if (canSend) {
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

    createNewChat(firstMessage) {
        const chatId = Date.now().toString();
        const chatTitle = this.generateChatTitle(firstMessage);
        
        this.chats.set(chatId, {
            id: chatId,
            title: chatTitle,
            messages: [],
            timestamp: new Date()
        });

        return chatId;
    }

    generateChatTitle(message) {
        const words = message.split(' ').slice(0, 4);
        return words.join(' ') + (message.split(' ').length > 4 ? '...' : '');
    }

    typeResponse(responseText) {
        const messageDiv = document.createElement('div');
        messageDiv.className = 'message-enter';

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
        
        const responseContainer = messageDiv.querySelector('#response-text');
        this.typeText(responseContainer, responseText);
        
        this.scrollToBottom();
    }

    typeText(element, text) {
        let i = 0;
        element.innerHTML = '';
        
        const typeChar = () => {
            if (i < text.length) {
                const char = text.charAt(i);
                if (char === '\n') {
                    element.innerHTML += '<br>';
                } else {
                    element.innerHTML += char;
                }
                i++;
                this.scrollToBottom();
                setTimeout(typeChar, 20);
            } else {
                this.applyFinalFormatting(element);
            }
        };
        
        typeChar();
    }
    
    applyFinalFormatting(element) {
        let content = element.innerHTML;
        content = content.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
        element.innerHTML = content;
    }

    showEnhancedTypingIndicator() {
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
    }

    updateTypingIndicator(message) {
        const typingText = document.getElementById('typingText');
        if (typingText) {
            typingText.textContent = message;
        }
    }

    hideTypingIndicator() {
        const typingIndicator = document.getElementById('typingIndicator');
        if (typingIndicator) {
            typingIndicator.remove();
        }
    }

    setInputDisabled(disabled) {
        if (this.messageInput) {
            this.messageInput.disabled = disabled;
        }
        if (this.sendBtn) {
            this.sendBtn.disabled = disabled;
        }
        if (this.attachBtn) {
            this.attachBtn.disabled = disabled;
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

    newChat() {
        this.messagesContainer.innerHTML = '';
        this.currentChatId = null;
        this.removeImage();

        if (this.welcomeScreen) {
            if (!this.messagesContainer.contains(this.welcomeScreen)) {
                this.messagesContainer.appendChild(this.welcomeScreen);
            }
            this.welcomeScreen.style.display = 'flex';
        }

        if (this.messageInput) {
            this.messageInput.focus();
        }
    }

    escapeHtml(text) {
        const div = document.createElement('div');
        div.textContent = text;
        return div.innerHTML;
    }

    scrollToBottom() {
        if (this.messagesContainer) {
            setTimeout(() => {
                this.messagesContainer.scrollTop = this.messagesContainer.scrollHeight;
            }, 100);
        }
    }
}

// Initialize when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    window.enhancedChatGPT = new EnhancedChatGPT();
    console.log('Enhanced SchemifyBot initialized successfully');
});
