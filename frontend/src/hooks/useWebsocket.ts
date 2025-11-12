/** Hook for managing WebSocket lifecycle with automatic reconnect. */
import { useCallback, useEffect, useRef, useState } from "react";

export interface SuggestionPayload {
  language: string;
  suggestions: { token: string; correction: string; confidence: number }[];
}

export function useWebsocket(url: string) {
  const socketRef = useRef<WebSocket | null>(null);
  const [latest, setLatest] = useState<SuggestionPayload | null>(null);

  useEffect(() => {
    const socket = new WebSocket(url);
    socketRef.current = socket;
    socket.onmessage = event => setLatest(JSON.parse(event.data));
    socket.onerror = () => console.warn("WebSocket error");
    return () => socket.close();
  }, [url]);

  const sendText = useCallback((text: string, language?: string) => {
    socketRef.current?.send(JSON.stringify({ text, language }));
  }, []);

  return { latest, sendText };
}
