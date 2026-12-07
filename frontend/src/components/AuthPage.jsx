
import { useState } from "react";
import {
  Dumbbell,
  Eye,
  EyeOff,
  ArrowRight,
  Activity,
  ShieldCheck,
} from "lucide-react";

export default function AuthPage({ onAuthenticated }) {
  const [mode, setMode] = useState("login");
  const [showPassword, setShowPassword] = useState(false);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [name, setName] = useState("");
  const [message, setMessage] = useState("");

  const isRegistering = mode === "register";

  function handleSubmit(event) {
  event.preventDefault();
  setMessage(
    "Authentication is not connected yet. We'll add the backend next."
  );
}

function handleDeveloperAccess() {
  onAuthenticated();
}

  return (
    <main className="auth-page">
      <section className="auth-brand-panel">
        <a className="auth-brand" href="#visionfit">
          <span className="auth-brand-mark">
            <Dumbbell size={24} />
          </span>
          <span>
            vision<span className="auth-lime">fit</span>
          </span>
        </a>

        <div className="auth-promo">
          <span className="auth-eyebrow">
            <Activity size={15} /> YOUR PERSONAL AI COACH
          </span>

          <h1>
            Train smarter.
            <br />
            <span>Move better.</span>
          </h1>

          <p>
            Understand your movement, improve your technique,
            and keep track of every workout.
          </p>

          <div className="auth-feature">
            <ShieldCheck size={19} />
            <span>
              <strong>Movement intelligence</strong>
              <small>Real-time pose tracking and exercise feedback</small>
            </span>
          </div>
        </div>

        <span className="auth-footer">
          VISIONFIT · BUILT AROUND YOUR MOVEMENT
        </span>
      </section>

      <section className="auth-form-panel">
        <div className="auth-form-wrap">
          <div className="auth-mobile-brand">
            <Dumbbell size={21} /> vision<span>fit</span>
          </div>

          <span className="auth-eyebrow">
            {isRegistering ? "START YOUR JOURNEY" : "WELCOME BACK"}
          </span>

          <h2>
            {isRegistering ? "Create your account" : "Good to have you back."}
          </h2>

          <p className="auth-subtitle">
            {isRegistering
              ? "Set up your account to begin tracking your workouts."
              : "Sign in to continue your fitness journey."}
          </p>

          <div className="auth-tabs">
            <button
              type="button"
              className={mode === "login" ? "active" : ""}
              onClick={() => {
                setMode("login");
                setMessage("");
              }}
            >
              Sign in
            </button>

            <button
              type="button"
              className={mode === "register" ? "active" : ""}
              onClick={() => {
                setMode("register");
                setMessage("");
              }}
            >
              Create account
            </button>
          </div>

          <form className="auth-form" onSubmit={handleSubmit}>
            {isRegistering && (
              <label>
                Full name
                <input
                  type="text"
                  placeholder="Enter your name"
                  autoComplete="name"
                  value={name}
                  onChange={(event) => setName(event.target.value)}
                  required
                />
              </label>
            )}

            <label>
              Email address
              <input
                type="email"
                placeholder="you@example.com"
                autoComplete="email"
                value={email}
                onChange={(event) => setEmail(event.target.value)}
                required
              />
            </label>

            <label>
              Password
              <span className="auth-password-field">
                <input
                  type={showPassword ? "text" : "password"}
                  placeholder="Enter your password"
                  autoComplete={
                    isRegistering ? "new-password" : "current-password"
                  }
                  minLength={8}
                  value={password}
                  onChange={(event) => setPassword(event.target.value)}
                  required
                />

                <button
                  type="button"
                  className="auth-password-toggle"
                  onClick={() => setShowPassword(!showPassword)}
                  aria-label={showPassword ? "Hide password" : "Show password"}
                >
                  {showPassword ? <EyeOff size={17} /> : <Eye size={17} />}
                </button>
              </span>
            </label>

            <button className="auth-submit" type="submit">
              {isRegistering ? "Create account" : "Sign in"}
              <ArrowRight size={17} />
            </button>

            {message && (
              <p className="auth-message" role="status">
                {message}
              </p>
            )}
          </form>

          <button
            className="auth-submit"
            type="button"
            onClick={handleDeveloperAccess}
          >
            Continue as developer
            <ArrowRight size={17} />
          </button>

          <p className="auth-privacy">
            <ShieldCheck size={14} />
            Your account security matters. Authentication will be
            connected to the VisionFit backend in the next step.
          </p>
        </div>
      </section>
    </main>
  );
}
