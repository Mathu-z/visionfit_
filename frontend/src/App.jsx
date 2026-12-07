import { useEffect, useState } from "react";
import AuthPage from "./components/AuthPage.jsx";
import {
  Activity,
  ArrowUpRight,
  BarChart3,
  Check,
  ChevronRight,
  CircleHelp,
  Clock3,
  Dumbbell,
  House,
  ListChecks,
  Play,
  RotateCcw,
  Settings2,
  ShieldCheck,
  Video,
  Wifi,
  WifiOff,
  X,
  Pause,
  Square,
} from "lucide-react";
import WorkoutChart from "./components/WorkoutChart.jsx";
import { useVisionSocket } from "./hooks/useVisionSocket.js";
import { formatDate, formatDuration, readSessions, writeSessions } from "./lib/history.js";

const NAV_ITEMS = [
  { id: "dashboard", label: "Dashboard", icon: House },
  { id: "live", label: "Live workout", icon: Activity },
  { id: "history", label: "Workout history", icon: ListChecks },
  { id: "analytics", label: "Analytics", icon: BarChart3 },
  { id: "settings", label: "Settings", icon: Settings2 },
];

const EXERCISES = [
  { id: "bicep_curl", name: "Bicep curl", note: "Elbow angle tracking" },
  { id: "squat", name: "Squat", note: "Knee angle tracking" },
];

function readHealth() {
  return fetch("/api/health").then((response) => {
    if (!response.ok) throw new Error("Backend health check failed");
    return response.json();
  });
}

function App() {
  const [page, setPage] = useState("dashboard");
  const [authenticated, setAuthenticated] = useState(false);
  const [sessions, setSessions] = useState(readSessions);
  const [health, setHealth] = useState(null);
  const { connection, snapshot, commandResult, sendCommand, clearCommandResult } = useVisionSocket();

  useEffect(() => {
    writeSessions(sessions);
  }, [sessions]);

  useEffect(() => {
    const summary = snapshot?.completed_session;
    if (!summary?.id) return;
    setSessions((current) => current.some((session) => session.id === summary.id)
      ? current
      : [summary, ...current]);
  }, [snapshot?.completed_session]);

  useEffect(() => {
    let cancelled = false;
    const refresh = () => readHealth()
      .then((value) => { if (!cancelled) setHealth(value); })
      .catch(() => { if (!cancelled) setHealth(null); });
    refresh();
    const timer = window.setInterval(refresh, 10000);
    return () => {
      cancelled = true;
      window.clearInterval(timer);
    };
  }, []);

  const navigate = (nextPage) => {
    clearCommandResult();
    setPage(nextPage);
  };

  const clearHistory = () => setSessions([]);

if (!authenticated) {
  return <AuthPage onAuthenticated={() => setAuthenticated(true)} />;
}

return (
    <div className="app-shell">
      <aside className="sidebar">
        <a className="brand" href="#dashboard" onClick={(event) => { event.preventDefault(); navigate("dashboard"); }}>
          <span className="brand-mark"><Dumbbell size={20} strokeWidth={2.3} /></span>
          <span className="brand-name">vision<span>fit</span><small>LOCAL AI COACH</small></span>
        </a>

        <div className="nav-label">Workspace</div>
        <nav className="primary-nav" aria-label="Main navigation">
          {NAV_ITEMS.map(({ id, label, icon: Icon }) => (
            <button key={id} className={`nav-item ${page === id ? "is-active" : ""}`} onClick={() => navigate(id)}>
              <Icon size={18} strokeWidth={1.8} />
              <span>{label}</span>
              {id === "live" && snapshot?.session_state === "active" && <span className="nav-live-dot" />}
            </button>
          ))}
        </nav>

        <div className="sidebar-spacer" />
        <div className="engine-card">
          <div className="engine-icon"><ShieldCheck size={18} /></div>
          <div>
            <strong>On-device processing</strong>
            <span>Camera stays on this machine</span>
          </div>
        </div>
        <div className="connection-line">
          <span className={`connection-dot ${connection === "connected" ? "online" : ""}`} />
          <span>{connection === "connected" ? "AI engine connected" : connection === "connecting" ? "Connecting to AI" : "AI engine offline"}</span>
        </div>
        <div className="sidebar-footer">VISIONFIT <span>·</span> LOCAL SESSION</div>
      </aside>

      <main className="main-shell">
        <header className="topbar">
          <div className="breadcrumbs"><span>VisionFit</span><ChevronRight size={14} /><strong>{NAV_ITEMS.find((item) => item.id === page)?.label}</strong></div>
          <div className="topbar-right">
            <div className={`backend-pill ${connection === "connected" ? "connected" : ""}`}>
              {connection === "connected" ? <Wifi size={14} /> : <WifiOff size={14} />}
              {connection === "connected" ? "Local engine online" : "Waiting for backend"}
            </div>
            <span className="avatar" aria-label="Local user">V</span>
          </div>
        </header>

        <div className="page-content">
          {page === "dashboard" && <DashboardPage sessions={sessions} onStart={() => navigate("live")} onNavigate={navigate} />}
          {page === "live" && (
            <LiveWorkoutPage
              connection={connection}
              snapshot={snapshot}
              commandResult={commandResult}
              sendCommand={sendCommand}
              clearCommandResult={clearCommandResult}
            />
          )}
          {page === "history" && <HistoryPage sessions={sessions} />}
          {page === "analytics" && <AnalyticsPage sessions={sessions} />}
          {page === "settings" && (
            <SettingsPage
              connection={connection}
              health={health}
              historyCount={sessions.length}
              onClearHistory={clearHistory}
            />
          )}
        </div>
      </main>
    </div>
  );
}

function PageHeading({ eyebrow, title, description, action }) {
  return (
    <div className="page-heading">
      <div>
        {eyebrow && <div className="eyebrow">{eyebrow}</div>}
        <h1>{title}</h1>
        {description && <p>{description}</p>}
      </div>
      {action}
    </div>
  );
}

function DashboardPage({ sessions, onStart, onNavigate }) {
  const totalReps = sessions.reduce((sum, session) => sum + (Number(session.repetitions) || 0), 0);
  const latest = sessions[0];
  const thisWeek = sessions.filter((session) => {
    const date = new Date(session.completed_at);
    const weekAgo = Date.now() - 7 * 24 * 60 * 60 * 1000;
    return !Number.isNaN(date.getTime()) && date.getTime() >= weekAgo;
  }).length;

  return (
    <>
      <PageHeading
        eyebrow="YOUR TRAINING SPACE"
        title="Good to see you."
        description="Your movement, measured in real time. Ready when you are."
        action={<button className="button button-primary" onClick={onStart}><Play size={16} fill="currentColor" /> Start workout</button>}
      />

      <section className="summary-grid" aria-label="Workout summary">
        <MetricCard label="Completed sessions" value={sessions.length} detail={sessions.length ? `${thisWeek} in the last 7 days` : "Your sessions will appear here"} icon={Dumbbell} accent="lime" />
        <MetricCard label="Repetitions logged" value={totalReps} detail={sessions.length ? "Across completed sessions" : "No reps logged yet"} icon={Activity} accent="blue" />
        <MetricCard label="Most recent" value={latest?.exercise_name ?? "—"} detail={latest ? formatDate(latest.completed_at) : "Complete a workout to begin"} icon={Clock3} accent="orange" valueClass={latest ? "metric-text" : ""} />
      </section>

      <section className="content-grid dashboard-grid">
        <div className="panel chart-panel">
          <div className="panel-heading">
            <div><span className="panel-kicker">ACTIVITY</span><h2>Repetitions per workout</h2></div>
            <button className="icon-button" title="Open analytics" aria-label="Open analytics" onClick={() => onNavigate("analytics")}><ArrowUpRight size={17} /></button>
          </div>
          <WorkoutChart sessions={sessions} />
        </div>

        <div className="panel recent-panel">
          <div className="panel-heading">
            <div><span className="panel-kicker">YOUR LOG</span><h2>Recent workouts</h2></div>
            <button className="text-button" onClick={() => onNavigate("history")}>View all <ChevronRight size={14} /></button>
          </div>
          {sessions.length ? (
            <div className="recent-list">
              {sessions.slice(0, 4).map((session) => <SessionRow key={session.id} session={session} compact />)}
            </div>
          ) : (
            <EmptyState icon={ListChecks} title="No workouts yet" detail="Your completed sessions will be listed here." />
          )}
        </div>
      </section>

      <section className="tip-strip">
        <span className="tip-icon"><CircleHelp size={18} /></span>
        <div><strong>Start with a clear view</strong><span>Keep the required joints visible and well lit for the live coach.</span></div>
        <button className="text-button" onClick={onStart}>Open live workout <ChevronRight size={14} /></button>
      </section>
    </>
  );
}

function MetricCard({ label, value, detail, icon: Icon, accent, valueClass = "" }) {
  return (
    <article className="metric-card">
      <div className="metric-top"><span>{label}</span><span className={`metric-icon ${accent}`}><Icon size={17} /></span></div>
      <div className={`metric-value ${valueClass}`}>{value}</div>
      <div className="metric-detail">{detail}</div>
    </article>
  );
}

function LiveWorkoutPage({ connection, snapshot, commandResult, sendCommand, clearCommandResult }) {
  const [exercise, setExercise] = useState(snapshot?.exercise ?? "bicep_curl");
  const sessionState = snapshot?.session_state ?? "offline";
  const isActive = sessionState === "active";
  const isPaused = sessionState === "paused";
  const isStarting = sessionState === "starting";
  const isStopping = sessionState === "stopping";
  const canSelect = ["idle", "stopped", "error"].includes(sessionState);
  const trackingLabel = snapshot?.tracking_status === "tracking"
    ? "Tracking"
    : snapshot?.tracking_status === "tracking_lost"
      ? "Tracking lost"
      : "Waiting";

  useEffect(() => {
    if (snapshot?.exercise) setExercise(snapshot.exercise);
  }, [snapshot?.exercise]);

  const selectExercise = (selected) => {
    setExercise(selected);
    clearCommandResult();
    sendCommand("select_exercise", { exercise: selected });
  };

  const start = () => sendCommand("start", { exercise });
  const stop = () => sendCommand("stop");
  const summary = snapshot?.completed_session;

  return (
    <>
      <PageHeading
        eyebrow="LIVE SESSION"
        title="Move with intention."
        description="Your camera feed and coaching cues stay on this device."
        action={<div className={`session-state-badge ${sessionState}`}><span />{formatState(sessionState)}</div>}
      />

      <section className="exercise-picker" aria-label="Select exercise">
        <div className="picker-label">EXERCISE</div>
        <div className="exercise-options">
          {EXERCISES.map((item) => (
            <button
              key={item.id}
              className={`exercise-option ${exercise === item.id ? "selected" : ""}`}
              disabled={!canSelect}
              onClick={() => selectExercise(item.id)}
            >
              <span className="exercise-check">{exercise === item.id && <Check size={14} />}</span>
              <span><strong>{item.name}</strong><small>{item.note}</small></span>
            </button>
          ))}
        </div>
      </section>

      <section className="live-layout">
        <div className="live-main">
          <div className={`camera-panel ${snapshot?.camera_ready ? "camera-on" : ""}`}>
            <div className="camera-topline">
              <div><Video size={15} /><span>LIVE CAMERA</span></div>
              {snapshot?.camera_ready && <span className="camera-live"><i /> LIVE</span>}
            </div>
            {snapshot?.camera_ready ? (
              <img className="camera-feed" src="/api/video_feed" alt="Live camera stream with MediaPipe pose skeleton overlay" />
            ) : (
              <div className="camera-placeholder">
                <div className="camera-placeholder-icon"><Video size={28} /></div>
                <strong>{snapshot?.error ? "Camera unavailable" : connection !== "connected" ? "Backend connection required" : "Camera preview is off"}</strong>
                <span>{snapshot?.error ?? (connection !== "connected" ? "Start the Python backend to connect the local AI engine." : "Start a workout to open the camera and begin pose tracking.")}</span>
                {snapshot?.error && <button className="button button-outline" onClick={() => { clearCommandResult(); sendCommand("start", { exercise }); }}><RotateCcw size={15} /> Try again</button>}
              </div>
            )}
            {snapshot?.camera_ready && (
              <div className="camera-footline"><span><span className="signal-dot" /> Pose overlay active</span><span>Local camera · Not recorded</span></div>
            )}
          </div>

          <div className="feedback-panel">
            <div className="feedback-icon"><Activity size={18} /></div>
            <div className="feedback-copy"><span>LIVE COACHING</span><strong>{snapshot?.feedback ?? "Connect the backend to receive live coaching."}</strong></div>
            <div className={`tracking-pill ${snapshot?.tracking_status === "tracking" ? "tracking" : snapshot?.tracking_status === "tracking_lost" ? "lost" : "waiting"}`}>
              <span /> {trackingLabel}
            </div>
          </div>
        </div>

        <aside className="live-rail">
          <div className="rep-card">
            <div className="rep-card-heading"><span>REPETITIONS</span><Activity size={17} /></div>
            <div className="rep-count">{String(snapshot?.repetitions ?? 0).padStart(2, "0")}</div>
            <div className="rep-exercise">{snapshot?.exercise_name ?? EXERCISES.find((item) => item.id === exercise)?.name}</div>
            <div className="rep-divider" />
            <div className="rep-status"><span>Form status</span><strong className={formClass(snapshot?.form_status)}>{snapshot?.form_status ?? "Ready"}</strong></div>
            <div className="rep-status"><span>Session time</span><strong>{formatDuration(snapshot?.duration_seconds ?? 0)}</strong></div>
            <div className="rep-status"><span>Movement phase</span><strong>{snapshot?.phase ?? "waiting"}</strong></div>
          </div>

          <div className="control-card">
            <span className="panel-kicker">SESSION CONTROLS</span>
            {!isActive && !isPaused ? (
              <button className="button button-primary button-full" disabled={connection !== "connected" || isStarting || isStopping} onClick={start}>
                <Play size={16} fill="currentColor" /> {isStarting ? "Opening camera…" : "Start workout"}
              </button>
            ) : (
              <div className="control-row">
                <button className="button button-outline control-grow" disabled={isStopping} onClick={() => sendCommand(isPaused ? "resume" : "pause")}>
                  {isPaused ? <Play size={15} fill="currentColor" /> : <Pause size={15} />}{isPaused ? "Resume" : "Pause"}
                </button>
                <button className="button button-danger" disabled={isStopping} onClick={stop} title="Finish workout"><Square size={15} fill="currentColor" /> Finish</button>
              </div>
            )}
            {commandResult && (
              <div className={`command-message ${commandResult.ok ? "success" : "error"}`} role="status">
                {commandResult.ok ? <Check size={14} /> : <CircleHelp size={14} />}{commandResult.message}
              </div>
            )}
            {snapshot?.error && !snapshot?.camera_ready && <div className="service-error">{snapshot.error}</div>}
          </div>

          {summary && (
            <div className="finished-card">
              <div className="finished-icon"><Check size={17} /></div>
              <span className="panel-kicker">SESSION COMPLETE</span>
              <strong>{summary.exercise_name}</strong>
              <div>{summary.repetitions} reps <span>·</span> {formatDuration(summary.duration_seconds)}</div>
              <small>Saved to this browser's workout history.</small>
            </div>
          )}
        </aside>
      </section>
      <div className="live-disclaimer"><ShieldCheck size={15} /> VisionFit provides basic movement cues, not medical or clinical advice.</div>
    </>
  );
}

function HistoryPage({ sessions }) {
  return (
    <>
      <PageHeading eyebrow="TRAINING LOG" title="Workout history" description="Completed sessions recorded in this browser." />
      <section className="panel history-panel">
        <div className="panel-heading history-heading"><div><span className="panel-kicker">SESSION ARCHIVE</span><h2>{sessions.length} {sessions.length === 1 ? "workout" : "workouts"}</h2></div></div>
        {sessions.length ? (
          <div className="history-table-wrap">
            <table className="history-table">
              <thead><tr><th>Exercise</th><th>Completed</th><th>Repetitions</th><th>Duration</th></tr></thead>
              <tbody>{sessions.map((session) => (
                <tr key={session.id}>
                  <td><span className="table-exercise-icon"><Dumbbell size={15} /></span>{session.exercise_name}</td>
                  <td>{formatDate(session.completed_at)}</td>
                  <td><strong>{session.repetitions}</strong> reps</td>
                  <td>{formatDuration(session.duration_seconds)}</td>
                </tr>
              ))}</tbody>
            </table>
          </div>
        ) : <EmptyState icon={ListChecks} title="No completed workouts" detail="Finish a live workout and it will be recorded here on this device." />}
      </section>
      <p className="privacy-note"><ShieldCheck size={15} /> Session summaries stay in this browser. Video is not saved.</p>
    </>
  );
}

function AnalyticsPage({ sessions }) {
  const reps = sessions.reduce((sum, session) => sum + (Number(session.repetitions) || 0), 0);
  const curlSessions = sessions.filter((session) => session.exercise === "bicep_curl").length;
  const squatSessions = sessions.filter((session) => session.exercise === "squat").length;
  return (
    <>
      <PageHeading eyebrow="YOUR NUMBERS" title="Analytics" description="A view of completed sessions only. No estimates or projected targets." />
      <section className="summary-grid analytics-summary">
        <MetricCard label="Completed sessions" value={sessions.length} detail="Recorded on this device" icon={Dumbbell} accent="lime" />
        <MetricCard label="Repetitions logged" value={reps} detail="Across all completed workouts" icon={Activity} accent="blue" />
        <MetricCard label="Exercise mix" value={sessions.length ? `${curlSessions} / ${squatSessions}` : "—"} detail="Curls / squats" icon={BarChart3} accent="orange" valueClass="metric-text" />
      </section>
      <section className="panel chart-panel analytics-chart">
        <div className="panel-heading"><div><span className="panel-kicker">SESSION-BY-SESSION</span><h2>Repetitions completed</h2></div></div>
        <WorkoutChart sessions={sessions} />
      </section>
      <p className="privacy-note"><CircleHelp size={15} /> VisionFit does not calculate form scores, range of motion, tempo, or accuracy.</p>
    </>
  );
}

function SettingsPage({ connection, health, historyCount, onClearHistory }) {
  const [confirmClear, setConfirmClear] = useState(false);
  return (
    <>
      <PageHeading eyebrow="PREFERENCES" title="Settings" description="Local service status and data controls." />
      <section className="settings-grid">
        <div className="panel settings-panel">
          <div className="panel-heading"><div><span className="panel-kicker">CONNECTION</span><h2>VisionFit engine</h2></div><span className={`connection-dot large ${connection === "connected" ? "online" : ""}`} /></div>
          <SettingRow label="WebSocket" value={connection === "connected" ? "Connected" : connection === "connecting" ? "Connecting" : "Offline"} good={connection === "connected"} />
          <SettingRow label="API service" value={health?.status === "ok" ? "Available" : "Unavailable"} good={health?.status === "ok"} />
          <SettingRow label="Camera device" value={health?.camera_index ?? "Not reported"} />
          <SettingRow label="Processing" value="Local machine" />
        </div>
        <div className="panel settings-panel">
          <div className="panel-heading"><div><span className="panel-kicker">YOUR DATA</span><h2>Browser storage</h2></div><ShieldCheck size={18} className="settings-shield" /></div>
          <p className="settings-copy">Completed workout summaries are stored in this browser only. Camera frames are streamed live and never written to workout history.</p>
          <div className="storage-count"><strong>{historyCount}</strong><span>saved {historyCount === 1 ? "session" : "sessions"}</span></div>
          {confirmClear ? (
            <div className="confirm-row"><span>Clear all saved summaries?</span><button className="button button-danger" onClick={() => { onClearHistory(); setConfirmClear(false); }}>Clear history</button><button className="icon-button" aria-label="Cancel" onClick={() => setConfirmClear(false)}><X size={16} /></button></div>
          ) : (
            <button className="button button-outline" disabled={!historyCount} onClick={() => setConfirmClear(true)}><RotateCcw size={15} /> Clear workout history</button>
          )}
        </div>
      </section>
      <div className="settings-footnote"><ShieldCheck size={16} /> VisionFit is a local prototype. It does not use accounts or cloud storage.</div>
    </>
  );
}

function SettingRow({ label, value, good = false }) {
  return <div className="setting-row"><span>{label}</span><strong className={good ? "setting-good" : ""}>{value}</strong></div>;
}

function SessionRow({ session, compact = false }) {
  return (
    <div className={`session-row ${compact ? "compact" : ""}`}>
      <span className="session-symbol"><Dumbbell size={16} /></span>
      <span className="session-info"><strong>{session.exercise_name}</strong><small>{formatDate(session.completed_at)}</small></span>
      <span className="session-reps"><strong>{session.repetitions}</strong><small>reps</small></span>
      <span className="session-duration"><Clock3 size={14} />{formatDuration(session.duration_seconds)}</span>
    </div>
  );
}

function EmptyState({ icon: Icon, title, detail }) {
  return <div className="empty-state"><span className="empty-icon"><Icon size={19} /></span><strong>{title}</strong><span>{detail}</span></div>;
}

function formatState(state) {
  return ({ idle: "Ready", starting: "Opening camera", active: "Workout active", paused: "Paused", stopping: "Finishing", stopped: "Session finished", error: "Service error", offline: "Backend offline" })[state] ?? state;
}

function formClass(status) {
  if (status === "Good Form") return "form-good";
  if (status === "Needs Correction") return "form-correction";
  if (status === "Tracking Lost") return "form-lost";
  return "";
}

export default App;