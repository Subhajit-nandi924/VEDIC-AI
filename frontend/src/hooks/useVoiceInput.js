import { useRef, useState } from 'react';

export function useVoiceInput() {
  const [listening, setListening] = useState(false);
  const [voiceError, setVoiceError] = useState('');
  const [speechLang, setSpeechLang] = useState('bn-BD');
  const recognitionRef = useRef(null);

  const isSupported = typeof window !== 'undefined' && ('SpeechRecognition' in window || 'webkitSpeechRecognition' in window);

  const startListening = (onTranscript) => {
    setVoiceError('');
    if (!isSupported) {
      setVoiceError('Voice input is not supported in this browser. Try Chrome or Edge.');
      return;
    }
    try {
      const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
      const rec = new SpeechRec();
      rec.lang = speechLang;
      rec.interimResults = false;
      rec.maxAlternatives = 1;
      rec.onstart = () => setListening(true);
      rec.onend = () => setListening(false);
      rec.onerror = (e) => {
        setListening(false);
        if (e.error === 'not-allowed') {
          setVoiceError('Microphone permission denied. Please allow microphone access in browser settings.');
        } else {
          setVoiceError(`Voice capture error: ${e.error}`);
        }
      };
      rec.onresult = (event) => {
        const transcript = event.results?.[0]?.[0]?.transcript || '';
        if (transcript && onTranscript) onTranscript(transcript);
      };
      recognitionRef.current = rec;
      rec.start();
    } catch {
      setListening(false);
      setVoiceError('Unable to access microphone.');
    }
  };

  const stopListening = () => {
    try {
      recognitionRef.current?.stop();
    } catch {
      // ignore
    }
    setListening(false);
  };

  const speakText = (text, langCode = 'en-US') => {
    if (typeof window === 'undefined' || !('speechSynthesis' in window)) return;
    window.speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(text.slice(0, 600));
    utter.lang = langCode;
    window.speechSynthesis.speak(utter);
  };

  return { isSupported, listening, voiceError, speechLang, setSpeechLang, startListening, stopListening, speakText };
}
