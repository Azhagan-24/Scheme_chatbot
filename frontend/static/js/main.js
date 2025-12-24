// Main initialization script for Scheme Chatbot
// This file initializes the chatbot interface after the DOM loads

// Import styles if using module bundler
// import './style.css'

// Initialize chatbot when DOM is ready
document.addEventListener('DOMContentLoaded', () => {
    // Check if we're already in the chat interface (has messagesContainer)
    if (document.getElementById('messagesContainer')) {
        console.log('Chat interface detected, skipping main.js initialization');
        return;
    }
    
    // If we need to redirect to chat interface or initialize anything else
    console.log('Scheme Chatbot main.js loaded');
    
    // Add any global initialization here if needed
    // For example, service worker registration, global event listeners, etc.
});
