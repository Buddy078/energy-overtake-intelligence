import { useState } from "react";
import "./index.css";

const API_URL = "http://127.0.0.1:8000";

const initialSnapshot = {
  race_id: "demo_monza_2026",
  lap: 42,
  total_laps: 53,
  race_control: {
    safety_car: true,
    virtual_safety_car: false,
    yellow_flag: false,
    red_flag: false
  },
  track: {
    name: "Monza",
    track_condition: "DRY",
    air_temp_c: 27,
    track_temp_c: 41,
    rain_probability: 0.08,
    slow_corners: 4,
    fast_corners: 7,
    overtaking_zone_ahead: true
  },
  our_car: {
    position: 7,
    ers_soc_mj: 3.4,
    tyre_compound: "MEDIUM",
    tyre_age_laps: 8,
    tyre_grip: 0.82,
    pit_stops: 1,
    engine_performance_factor: 0.985,
    gap_to_ahead_s: 0.58,
    gap_to_behind_s: 1.8,
    fuel_remaining_kg: 20.6,
    fuel_margin_kg: 0.7,
    tyre_deg_s_per_lap: 0.045,
    engine_age_km: 2450,
    reliability_risk: 0.06
  },
  car_ahead: {
    position: 6,
    gap_s: 0.58,
    ers_soc_mj: 1.4,
    tyre_compound: "SOFT",
    tyre_age_laps: 18,
    tyre_grip: 0.6,
    pit_stops: 1,
    engine_performance_factor: 0.972
  },
  car_behind: {
    position: 8,
    gap_s: 1.8,
    ers_soc_mj: 2.2,
    tyre_compound: "SOFT",
    tyre_age_laps: 9,
    tyre_grip: 0.85,
    pit_stops: 1,
    engine_performance_factor: 0.99
  }
};

function App() {
  const [snapshot, setSnapshot] = useState(initialSnapshot);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [historicalDriver, setHistoricalDriver] = useState("VER");
  const [historicalLap, setHistoricalLap] = useState(30);

  async function getRecommendation() {
    setLoading(true);
    setError("");

    try {
      const response = await fetch(
        `${API_URL}/api/v1/strategy/recommend`,
        {
          method: "POST",
          headers: {
            "Content-Type": "application/json"
          },
          body: JSON.stringify(snapshot)
        }
      );

      if (!response.ok) {
        throw new Error(`API returned status ${response.status}`);
      }

      const data = await response.json();
      setResult(data);
    } catch (err) {
      setError(
        "Could not connect to FastAPI. Check that the backend is running."
      );
    } finally {
      setLoading(false);
    }
  }

  async function loadHistoricalRecommendation() {
    setLoading(true);
    setError("");

    try {
      const response = await fetch(
        `${API_URL}/api/v1/historical/monza-2023/recommendation?driver=${historicalDriver}&lap=${historicalLap}`
      );

      if (!response.ok) {
        throw new Error(`API returned status ${response.status}`);
      }

      const data = await response.json();

      setSnapshot(data.snapshot);
      setResult(data.recommendation);
    } catch (err) {
      setError(
        "Could not load historical FastF1 data. Check the backend terminal."
      );
    } finally {
      setLoading(false);
    }
  }

  function toggleSafetyCar() {
    setSnapshot((current) => ({
      ...current,
      race_control: {
        ...current.race_control,
        safety_car: !current.race_control.safety_car
      }
    }));
  }

  return (
    <main className="app">
      <header className="header">
        <div>
          <p className="eyebrow">AI MOTORSPORT INTELLIGENCE</p>
          <h1>Energy & Overtake Intelligence</h1>
          <p className="subtitle">
            Explainable race strategy decision engine
          </p>
        </div>

        <div className="race-status">
          <span className="status-dot" />
          LIVE SIMULATION
        </div>
      </header>

      <section className="race-bar">
        <div>
          <span className="label">TRACK</span>
          <strong>{snapshot.track.name}</strong>
        </div>

        <div>
          <span className="label">LAP</span>
          <strong>
            {snapshot.lap} / {snapshot.total_laps}
          </strong>
        </div>

        <div>
          <span className="label">POSITION</span>
          <strong>P{snapshot.our_car.position}</strong>
        </div>

        <div>
          <span className="label">CONDITION</span>
          <strong>{snapshot.track.track_condition}</strong>
        </div>

        <button onClick={toggleSafetyCar}>
          Safety Car: {snapshot.race_control.safety_car ? "ON" : "OFF"}
        </button>
      </section>
      <section className="controls card">
        <div className="card-title">SIMULATION CONTROLS</div>

        <div className="control-group">
        <span>Race control</span>

        <button onClick={toggleSafetyCar}>
          Safety Car: {snapshot.race_control.safety_car ? "ON" : "OFF"}
        </button>
      </div>

      <div className="control-group">
        <span>ERS scenario</span>

        <button
          onClick={() =>
            setSnapshot((current) => ({
            ...current,
            our_car: {
            ...current.our_car,
            ers_soc_mj: 3.4
          }
        }))
      }
    >
      Strong
    </button>

    <button
      onClick={() =>
        setSnapshot((current) => ({
          ...current,
          our_car: {
            ...current.our_car,
            ers_soc_mj: 0.9
          }
        }))
      }
    >
      Low
    </button>
  </div>

  <div className="control-group">
    <span>Fuel scenario</span>

    <button
      onClick={() =>
        setSnapshot((current) => ({
          ...current,
          our_car: {
            ...current.our_car,
            fuel_margin_kg: 0.7
          }
        }))
      }
    >
      Safe
    </button>

    <button
      onClick={() =>
        setSnapshot((current) => ({
          ...current,
          our_car: {
            ...current.our_car,
            fuel_margin_kg: -0.8
          }
        }))
      }
    >
      Critical
    </button>
  </div>

  <div className="control-group">
    <span>Tyre scenario</span>

    <button
      onClick={() =>
        setSnapshot((current) => ({
          ...current,
          our_car: {
            ...current.our_car,
            tyre_age_laps: 8,
            tyre_grip: 0.82
          }
        }))
      }
    >
      Fresh
    </button>

    <button
      onClick={() =>
        setSnapshot((current) => ({
          ...current,
          our_car: {
            ...current.our_car,
            tyre_age_laps: 28,
            tyre_grip: 0.55
          }
        }))
      }
    >
      Cliff risk
    </button>
  </div>
</section>
<section className="historical-controls card">
  <div className="card-title">HISTORICAL DATA</div>

  <label>
    Driver
    <select
      value={historicalDriver}
      onChange={(event) =>
        setHistoricalDriver(event.target.value)
      }
    >
      <option value="VER">VER — Max Verstappen</option>
      <option value="SAI">SAI — Carlos Sainz</option>
      <option value="LEC">LEC — Charles Leclerc</option>
      <option value="NOR">NOR — Lando Norris</option>
      <option value="PER">PER — Sergio Perez</option>
      <option value="HAM">HAM — Lewis Hamilton</option>
    </select>
  </label>

  <label>
    Lap
    <input
      type="number"
      min="1"
      max="51"
      value={historicalLap}
      onChange={(event) =>
        setHistoricalLap(Number(event.target.value))
      }
    />
  </label>

  <button
    className="secondary-button"
    onClick={loadHistoricalRecommendation}
    disabled={loading}
  >
    {loading ? "LOADING..." : "LOAD SELECTED LAP"}
  </button>
</section>

      {error && <div className="error">{error}</div>}

      <section className="grid">
        <article className="card recommendation-card">
          <div className="card-title">CURRENT RECOMMENDATION</div>

          {result ? (
            <>
              <h2>{result.recommendation.replaceAll("_", " ")}</h2>

              <div className="confidence">
                Confidence: {Math.round(result.confidence * 100)}%
              </div>

              <div className="rule-box">
                <span>RULE STATUS</span>
                <strong>{result.rule_status}</strong>
                <p>{result.rule_check?.reason}</p>
              </div>

              <div className="reasoning">
                <h3>Reasoning</h3>

                {result.reasoning?.map((reason, index) => (
                  <p key={index}>• {reason}</p>
                ))}
              </div>
            </>
          ) : (
            <p>Run the strategy engine to receive a recommendation.</p>
          )}

          <div className="button-stack">
            <button
              className="primary-button"
              onClick={getRecommendation}
              disabled={loading}
            >
            {loading ? "ANALYSING..." : "GET RECOMMENDATION"}
          </button>

        </div>
        </article>

        <MetricCard
          title="GAP TO AHEAD"
          value={
            snapshot.car_ahead.position === null
              ? "N/A"
              : `${snapshot.our_car.gap_to_ahead_s}s`
          }
          subtitle={
            snapshot.car_ahead.position
              ? `P${snapshot.car_ahead.position} ahead`
              : "No car ahead"
          }
        />

        <MetricCard
          title="GAP TO BEHIND"
          value={
            snapshot.car_ahead.position === null
              ? "N/A"
              : `${snapshot.our_car.gap_to_behind_s}s`
          }
          subtitle={
            snapshot.car_behind.position
              ? `P${snapshot.car_behind.position} behind`
              : "No car behind"
          }
        />

        <MetricCard
          title="ERS ENERGY"
          value={`${snapshot.our_car.ers_soc_mj} MJ`}
          subtitle={result?.energy_and_fuel?.energy_state || "READY"}
        />

        <MetricCard
          title="FUEL MARGIN"
          value={`${snapshot.our_car.fuel_margin_kg} kg`}
          subtitle={result?.energy_and_fuel?.fuel_state || "UNKNOWN"}
        />

        <MetricCard
          title="TYRE"
          value={snapshot.our_car.tyre_compound}
          subtitle={`${snapshot.our_car.tyre_age_laps} laps old`}
        />

        <MetricCard
          title="OVERTAKE PROBABILITY"
          value={
            result
              ? `${Math.round(result.overtake_probability * 100)}%`
              : "--"
          }
          subtitle="Current model estimate"
        />

        <MetricCard
          title="PIT STRATEGY"
          value={
            result?.pit_strategy?.recommendation?.replaceAll("_", " ") || "--"
          }
          subtitle={
            result?.pit_strategy
              ? `${result.pit_strategy.estimated_pit_loss_s}s pit loss`
              : "Awaiting analysis"
          }
        />
      </section>
    </main>
  );
}

function MetricCard({ title, value, subtitle }) {
  return (
    <article className="card metric-card">
      <span className="card-title">{title}</span>
      <strong>{value}</strong>
      <small>{subtitle}</small>
    </article>
  );
}

export default App;