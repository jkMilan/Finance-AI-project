from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import LSTM, Dense
from sklearn.preprocessing import MinMaxScaler
from flask import Flask, request, jsonify
from models import Session, Upload
from flask_cors import CORS
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression
from flask_cors import CORS
app = Flask(__name__)
CORS(app)


def lstm_forecast(amounts):
    if len(amounts) < 5:
        return float(np.mean(amounts))  # fallback for small data

    scaler = MinMaxScaler()
    data = scaler.fit_transform(np.array(amounts).reshape(-1,1))

    X, y = [], []
    for i in range(len(data) - 3):
        X.append(data[i:i+3])
        y.append(data[i+3])

    X, y = np.array(X), np.array(y)

    model = Sequential()
    model.add(LSTM(50, activation="relu", input_shape=(X.shape[1], 1)))
    model.add(Dense(1))
    model.compile(optimizer="adam", loss="mse")

    model.fit(X, y, epochs=50, verbose=0)

    last_seq = data[-3:].reshape(1, 3, 1)
    pred = model.predict(last_seq, verbose=0)

    return float(scaler.inverse_transform(pred)[0][0])

def forecast_next_amount(amounts):
    X = np.arange(len(amounts)).reshape(-1,1)
    y = np.array(amounts)

    model = LinearRegression()
    model.fit(X, y)

    next_index = [[len(amounts)]]
    return float(model.predict(next_index)[0])

app = Flask(__name__)
CORS(app)

@app.route("/")
def home():
    return {"message": "Finance AI API Running"}

def simple_category(text):
    text = text.lower()
    if "amazon" in text:
        return "Shopping"
    if "uber" in text:
        return "Transport"
    if "kfc" in text:
        return "Food"
    return "Other"

@app.route("/upload", methods=["POST"])
def upload():
    print("Files received:", request.files)

    # Take the first file, no matter the key
    if len(request.files) == 0:
        return {"error": "No file uploaded"}, 400

    file = list(request.files.values())[0]

    try:
        df = pd.read_csv(file)
        df["category"] = df["description"].apply(simple_category)
        forecast = lstm_forecast(df["amount"].values)
        avg = df["amount"].mean()
        if forecast > avg:
                alert = "⚠️ Your next spending may be higher than your usual average!"
        else:
                alert = "✅ Your spending is under control."
    except Exception as e:
        return {"error": "Invalid CSV", "details": str(e)}, 400
    
    session = Session()
    new_row = Upload(
    filename=file.filename,
    prediction=round(forecast, 2),
    alert=alert
    )
    session.add(new_row)
    session.commit()
    session.close()


    return jsonify({
        "message": "File received",
        "rows": len(df),
        "columns": list(df.columns),
        "preview": df.head(3).to_dict(),
        "categories": df["category"].value_counts().to_dict(),
        "next_spending_prediction": round(forecast, 2),
        "alert": alert
    })

@app.route("/history", methods=["GET"])
def history():
    session = Session()
    data = session.query(Upload).all()
    session.close()

    return jsonify([
        {"id": x.id, "filename": x.filename, "prediction": x.prediction, "alert": x.alert}
        for x in data
    ])



if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

