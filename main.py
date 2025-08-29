import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import IsolationForest
from sklearn.metrics import classification_report, confusion_matrix
from datetime import datetime, timedelta

# Generate synthetic credit card transaction data
def generate_transaction_data(n_samples=1000, contamination=0.05):
    """Generates synthetic credit card transaction data with anomalies."""
    np.random.seed(42)
    normal_transactions = pd.DataFrame({
        'amount': np.random.normal(50, 20, int(n_samples * (1 - contamination))),
        'transaction_time': [datetime.now() - timedelta(minutes=i) for i in range(int(n_samples * (1 - contamination)))]
    })
    normal_transactions['is_fraud'] = 0

    fraudulent_transactions = pd.DataFrame({
        'amount': np.random.normal(200, 50, int(n_samples * contamination)),
        'transaction_time': [datetime.now() - timedelta(minutes=i) for i in range(int(n_samples * contamination))]
    })
    fraudulent_transactions['is_fraud'] = 1

    transactions = pd.concat([normal_transactions, fraudulent_transactions]).sample(frac=1).reset_index(drop=True)
    transactions = transactions.sort_values(by='transaction_time', ascending=False).reset_index(drop=True) # Simulate stream
    return transactions

# Create the dataset
data = generate_transaction_data()

# Feature Engineering (example: time since last transaction)
data['time_diff'] = data['transaction_time'].diff().dt.total_seconds().fillna(0)

# Prepare the data for the model
X = data[['amount', 'time_diff']]
y = data['is_fraud']

# Split the data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, shuffle=False)  # Preserve temporal order

# Train the Isolation Forest model
model = IsolationForest(n_estimators=100, contamination='auto', random_state=42)
model.fit(X_train)

# Make predictions on the test set
y_pred = model.predict(X_test)

# Convert predictions to binary labels (1 for normal, -1 for anomaly)
y_pred_binary = [1 if x == 1 else 0 for x in y_pred]

# Evaluate the model
print("Classification Report:")
print(classification_report(y_test, y_pred_binary))

print("Confusion Matrix:")
print(confusion_matrix(y_test, y_pred_binary))

# Simulate real-time anomaly detection
def detect_anomaly(transaction):
    """Detects anomalies in a single transaction."""
    amount = transaction['amount']
    time_diff = transaction['time_diff']
    input_data = np.array([[amount, time_diff]])
    prediction = model.predict(input_data)[0]
    return 1 if prediction == 1 else 0 # 1 for normal, 0 for anomaly

# Example of real-time anomaly detection on the last transaction
last_transaction = data.iloc[0].to_dict()
anomaly_flag = detect_anomaly(last_transaction)

print(f"\nReal-time Anomaly Detection for the Latest Transaction:")
print(f"Transaction: {last_transaction}")
print(f"Anomaly Flag: {anomaly_flag} (0: Anomaly, 1: Normal)")