import React, { useState, useRef, useEffect } from 'react';
import { Send, Bot, User, Loader } from 'lucide-react';

interface Message {
  id: string;
  type: 'user' | 'ai';
  content: string;
  timestamp: Date;
  recommendations?: Array<{
    id: string;
    title: string;
    description: string;
    confidence: number;
    yaml_patch?: string;
    kubectl_command?: string;
  }>;
}

export const AIChat: React.FC = () => {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      type: 'ai',
      content: 'Hello! I\'m your AI assistant for Kubernetes network debugging. I can help you analyze network issues, explain problems, and suggest fixes. What would you like to know?',
      timestamp: new Date()
    }
  ]);
  const [input, setInput] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const handleSend = async () => {
    if (!input.trim() || isLoading) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      type: 'user',
      content: input,
      timestamp: new Date()
    };

    setMessages(prev => [...prev, userMessage]);
    setInput('');
    setIsLoading(true);

    try {
      // TODO: Implement actual AI API call
      const response = await fetch('/api/v1/ai/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message: input,
          context: {
            namespace: 'default',
            timestamp: new Date().toISOString()
          }
        })
      });

      const data = await response.json();
      
      const aiMessage: Message = {
        id: (Date.now() + 1).toString(),
        type: 'ai',
        content: data.response || 'I understand your question. Let me analyze the network configuration...',
        timestamp: new Date(),
        recommendations: data.recommendations || []
      };

      setMessages(prev => [...prev, aiMessage]);
    } catch (error) {
      console.error('Error sending message:', error);
      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        type: 'ai',
        content: 'Sorry, I encountered an error. Please try again.',
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const applyRecommendation = async (recommendation: any) => {
    try {
      // TODO: Implement recommendation application
      console.log('Applying recommendation:', recommendation);
      
      if (recommendation.kubectl_command) {
        // Execute kubectl command
        console.log('Executing:', recommendation.kubectl_command);
      }
      
      if (recommendation.yaml_patch) {
        // Apply YAML patch
        console.log('Applying YAML patch:', recommendation.yaml_patch);
      }
    } catch (error) {
      console.error('Error applying recommendation:', error);
    }
  };

  return (
    <div className="max-w-4xl mx-auto">
      <div className="bg-white rounded-lg shadow-lg">
        <div className="border-b border-gray-200 p-6">
          <h1 className="text-2xl font-bold text-gray-900">AI Network Assistant</h1>
          <p className="text-gray-600 mt-2">
            Ask me anything about your Kubernetes network configuration
          </p>
        </div>

        <div className="h-96 overflow-y-auto p-6 space-y-4">
          {messages.map((message) => (
            <div
              key={message.id}
              className={`flex ${message.type === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`max-w-xs lg:max-w-md px-4 py-2 rounded-lg ${
                  message.type === 'user'
                    ? 'bg-blue-500 text-white'
                    : 'bg-gray-100 text-gray-900'
                }`}
              >
                <div className="flex items-center space-x-2 mb-2">
                  {message.type === 'ai' ? (
                    <Bot className="w-4 h-4" />
                  ) : (
                    <User className="w-4 h-4" />
                  )}
                  <span className="text-xs opacity-75">
                    {message.timestamp.toLocaleTimeString()}
                  </span>
                </div>
                <p className="text-sm">{message.content}</p>
                
                {message.recommendations && message.recommendations.length > 0 && (
                  <div className="mt-3 space-y-2">
                    {message.recommendations.map((rec) => (
                      <div
                        key={rec.id}
                        className="bg-white bg-opacity-20 rounded p-3"
                      >
                        <h4 className="font-semibold text-sm">{rec.title}</h4>
                        <p className="text-xs mt-1">{rec.description}</p>
                        <div className="flex items-center justify-between mt-2">
                          <span className="text-xs">
                            Confidence: {Math.round(rec.confidence * 100)}%
                          </span>
                          <button
                            onClick={() => applyRecommendation(rec)}
                            className="text-xs bg-blue-600 hover:bg-blue-700 px-2 py-1 rounded"
                          >
                            Apply Fix
                          </button>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            </div>
          ))}
          
          {isLoading && (
            <div className="flex justify-start">
              <div className="bg-gray-100 text-gray-900 max-w-xs lg:max-w-md px-4 py-2 rounded-lg">
                <div className="flex items-center space-x-2">
                  <Bot className="w-4 h-4" />
                  <Loader className="w-4 h-4 animate-spin" />
                  <span className="text-sm">AI is thinking...</span>
                </div>
              </div>
            </div>
          )}
          
          <div ref={messagesEndRef} />
        </div>

        <div className="border-t border-gray-200 p-6">
          <div className="flex space-x-4">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Ask about network issues, policies, or connectivity..."
              className="flex-1 px-4 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              disabled={isLoading}
            />
            <button
              onClick={handleSend}
              disabled={!input.trim() || isLoading}
              className="px-6 py-2 bg-blue-500 text-white rounded-md hover:bg-blue-600 focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50 disabled:cursor-not-allowed flex items-center space-x-2"
            >
              <Send className="w-4 h-4" />
              <span>Send</span>
            </button>
          </div>
        </div>
      </div>

      <div className="mt-6 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
        <div className="bg-white rounded-lg shadow p-4">
          <h3 className="font-semibold text-gray-900 mb-2">Quick Questions</h3>
          <div className="space-y-2">
            <button
              onClick={() => setInput('Why can\'t my pods communicate?')}
              className="w-full text-left text-sm text-blue-600 hover:text-blue-800"
            >
              Why can't my pods communicate?
            </button>
            <button
              onClick={() => setInput('Check DNS resolution issues')}
              className="w-full text-left text-sm text-blue-600 hover:text-blue-800"
            >
              Check DNS resolution issues
            </button>
            <button
              onClick={() => setInput('Analyze NetworkPolicy rules')}
              className="w-full text-left text-sm text-blue-600 hover:text-blue-800"
            >
              Analyze NetworkPolicy rules
            </button>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-4">
          <h3 className="font-semibold text-gray-900 mb-2">Recent Analysis</h3>
          <div className="space-y-2">
            <div className="text-sm text-gray-600">
              <div className="font-medium">Namespace: production</div>
              <div className="text-xs">2 issues found</div>
            </div>
            <div className="text-sm text-gray-600">
              <div className="font-medium">Namespace: staging</div>
              <div className="text-xs">All systems healthy</div>
            </div>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-4">
          <h3 className="font-semibold text-gray-900 mb-2">AI Capabilities</h3>
          <div className="space-y-1 text-xs text-gray-600">
            <div>• Network connectivity analysis</div>
            <div>• DNS resolution debugging</div>
            <div>• Policy rule explanation</div>
            <div>• Automatic fix generation</div>
            <div>• Performance optimization</div>
          </div>
        </div>
      </div>
    </div>
  );
};
