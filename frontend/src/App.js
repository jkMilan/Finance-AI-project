import { useState } from "react";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid,
  LineChart, Line
} from "recharts";

function App() {
  const [file, setFile] = useState(null);
  const [result, setResult] = useState(null);

  const uploadFile = async () => {
    const formData = new FormData();
    formData.append("file", file);

    const res = await fetch("http://127.0.0.1:5000/upload", {
      method: "POST",
      body: formData,
    });

    const data = await res.json();
    setResult(data);
  };

  const categoryData =
  result && result.categories
    ? Object.entries(result.categories).map(([name, value]) => ({
        name,
        value,
      }))
    : [];

const trendData =
  result && result.preview && result.preview.amount
    ? Object.values(result.preview.amount).map((amt, i) => ({
        index: i + 1,
        amount: amt,
      }))
    : [];

  return (
    <div style={{ padding: 40 }}>
      <h1>Finance AI Dashboard</h1>

      <input type="file" accept=".csv" onChange={(e) => setFile(e.target.files[0])} />
      <br /><br />
      <button onClick={uploadFile}>Upload</button>

      {result && (
        <>
          <h2>Next Spending Prediction: {result.next_spending_prediction}</h2>

          <h3>{result.alert}</h3>

          <h3>Category Distribution</h3>
          <BarChart width={400} height={300} data={categoryData}>
            <XAxis dataKey="name" />
            <YAxis />
            <Tooltip />
            <CartesianGrid />
            <Bar dataKey="value" />
          </BarChart>

          <h3>Spending Trend</h3>
          <LineChart width={400} height={300} data={trendData}>
            <XAxis dataKey="index" />
            <YAxis />
            <Tooltip />
            <CartesianGrid />
            <Line dataKey="amount" />
          </LineChart>
        </>
      )}
    </div>
  );
}

export default App;
