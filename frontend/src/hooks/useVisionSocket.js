import { useEffect, useRef, useState } from "react";

export function useVisionSocket() {
  const socketRef = useRef(null);
  const [connection, setConnection] = useState("connecting");
  const [snapshot, setSnapshot] = useState(null);
  const [commandResult, setCommandResult] = useState(null);

  useEffect(() => {
    let disposed = false;
    let reconnectTimer;
    let connectTimer;
    let retryDelay = 1000;
    let socket;

    const connect = () => {
      if (disposed) return;
      setConnection("connecting");
      const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
      socket = new WebSocket(`${protocol}//${window.location.host}/ws`);
      socketRef.current = socket;

      socket.onopen = () => {
        retryDelay = 1000;
        setConnection("connected");
      };
      socket.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data);
          if (message.type === "state") setSnapshot(message);
          if (message.type === "command_result") setCommandResult(message);
        } catch {
          setCommandResult({ ok: false, message: "The backend returned an unreadable response." });
        }
      };
      socket.onerror = () => socket.close();
      socket.onclose = () => {
        if (socketRef.current === socket) socketRef.current = null;
        setConnection("offline");
        if (!disposed) {
          reconnectTimer = window.setTimeout(connect, retryDelay);
          retryDelay = Math.min(retryDelay * 2, 8000);
        }
      };
    };

    connectTimer = window.setTimeout(connect, 0);
    return () => {
      disposed = true;
      window.clearTimeout(reconnectTimer);
      window.clearTimeout(connectTimer);
      socket?.close();
    };
  }, []);

  const sendCommand = (action, details = {}) => {
    const socket = socketRef.current;
    if (!socket || socket.readyState !== WebSocket.OPEN) {
      setCommandResult({ ok: false, message: "The VisionFit backend is not connected." });
      return false;
    }
    setCommandResult(null);
    socket.send(JSON.stringify({ action, ...details }));
    return true;
  };

  return { connection, snapshot, commandResult, sendCommand, clearCommandResult: () => setCommandResult(null) };
}