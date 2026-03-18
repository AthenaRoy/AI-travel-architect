"use client";

import { useState } from "react";
import axios, { AxiosError } from "axios";

type Activity = {
  time: string;
  activity: string;
};

type Itinerary = {
  day1: Activity[];
  day2: Activity[];
  day3: Activity[];
};



export default function Home() {
  const [destination, setDestination] = useState("");
  const [style, setStyle] = useState("");
  const [loading, setLoading] = useState(false);
  const [data, setData] = useState<Itinerary | null>(null);
  const [error, setError] = useState<string | null>(null);

  const generatePlan = async () => {
    setLoading(true);
    setError(null);  // reset previous errors
    setData(null);

    try {
      const res = await axios.post(
        "http://localhost:8000/generate", // use localhost
        { destination, style },
        { timeout: 10000 } // 10 seconds timeout
      );

      setData(res.data);
    } catch (err) {
      if (axios.isAxiosError(err)) {
        if (err.response) {
          // Server responded with a status outside 2xx
          setError(`Server Error: ${err.response.status} - ${JSON.stringify(err.response.data)}`);
        } else if (err.request) {
          // Request was made but no response received
          setError("Network Error: Cannot reach the backend. Make sure FastAPI is running on http://localhost:8000");
        } else {
          // Something happened in setting up the request
          setError(`Error: ${err.message}`);
        }
      } else {
        setError(`Unexpected Error: ${(err as Error).message}`);
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ padding: 20 }}>
      <h1>AI Travel Planner</h1>

      <input
        placeholder="Destination"
        onChange={(e) => setDestination(e.target.value)}
      />

      <br /><br />

      <input
        placeholder="Style (Adventure, Foodie)"
        onChange={(e) => setStyle(e.target.value)}
      />

      <br /><br />

      <button onClick={generatePlan}>Generate</button>

      {loading && <p>Generating itinerary...</p>}

      {error && (
        <div style={{ color: "red", marginTop: 20 }}>
          <strong>Error:</strong> {error}
        </div>
      )}

      {data && (
        <div style={{ marginTop: 20 }}>
          {["day1", "day2", "day3"].map((day, index) => (
            <div key={day}>
              <h2>Day {index + 1}</h2>
              {data[day as keyof Itinerary]?.map((item: Activity, i: number) => (
                <p key={i}>{item.time} - {item.activity}</p>
              ))}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}