/** Hook for managing WebSocket lifecycle with automatic reconnect. */
import { useCallback, useEffect, useRef, useState } from "react";

export interface SuggestionPayload {
  language: string;
  suggestions: { token: string; correction: string; confidence: number }[];
}

export function useWebsocket(url: string) {
  const socketRef = useRef<WebSocket | null>(null);
  const [latest, setLatest] = useState<SuggestionPayload | null>(null);
  const backoffRef = useRef<number>(500); // start 0.5s
  const timerRef = useRef<number | null>(null);

  const connect = useCallback(() => {
    try {
      const socket = new WebSocket(url);
      socketRef.current = socket;
      socket.onopen = () => {
        backoffRef.current = 500; // reset on success
      };
      socket.onmessage = event => setLatest(JSON.parse(event.data));
      socket.onerror = () => {
        // error will lead to close; reconnect handled there
        console.warn("WebSocket error");
      };
      socket.onclose = () => {
        // exponential backoff up to 10s
        const delay = Math.min(backoffRef.current, 10_000);
        backoffRef.current = Math.min(backoffRef.current * 2, 10_000);
        if (timerRef.current) window.clearTimeout(timerRef.current);
        timerRef.current = window.setTimeout(connect, delay);
      };
    } catch (e) {
      // schedule retry if constructor throws
      const delay = Math.min(backoffRef.current, 10_000);
      backoffRef.current = Math.min(backoffRef.current * 2, 10_000);
      if (timerRef.current) window.clearTimeout(timerRef.current);
      timerRef.current = window.setTimeout(connect, delay);
    }
  }, [url]);

  useEffect(() => {
    connect();
    return () => {
      if (timerRef.current) window.clearTimeout(timerRef.current);
      socketRef.current?.close();
    };
  }, [connect]);

  const sendText = useCallback((text: string, language?: string, targetLang?: string) => {
    try {
      socketRef.current?.send(JSON.stringify({ text, language, target_lang: targetLang }));
    } catch {
      // ignore send errors when socket is reconnecting
    }
  }, []);

  return { latest, sendText };
}
