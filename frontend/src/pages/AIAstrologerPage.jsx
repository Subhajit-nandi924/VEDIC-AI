import React from 'react';
import { useSearchParams } from 'react-router-dom';
import ChatInterface from '../chatbot/ChatInterface';

export default function AIAstrologerPage() {
  const [params] = useSearchParams();
  const convId = params.get('conv');
  const prompt = params.get('prompt') || '';

  return (
    <div className="space-y-4">
      <div>
        <h1 className="font-display text-xl sm:text-2xl font-bold text-white">AI Vedic Astrologer</h1>
        <p className="text-xs text-slate-400">
          Conversational chart-grounded Vedic astrology in Banglish, বাংলা, हिंदी, Hinglish & English.
        </p>
      </div>
      <ChatInterface initialConversationId={convId} initialPrompt={prompt} />
    </div>
  );
}
