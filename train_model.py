import pandas as pd
import pickle
from pathlib import Path

from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score

# Project paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_PATH = BASE_DIR / "dataset" / "student_learning_data.csv"
MODEL_PATH = BASE_DIR / "models" / "learning_model.pkl"

# Load dataset
data = pd.read_csv(DATA_PATH)

# Input features
X = data[
    [
        "score",
        "study_hours",
        "attendance",
        "assignment_completion"
    ]
]

# Target output
y = data["learning_level"]

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42,
    stratify=y
)

# Create ML model
model = DecisionTreeClassifier(
    max_depth=3,
    random_state=42
)

# Train model
model.fit(X_train, y_train)

# Test model
predictions = model.predict(X_test)

accuracy = accuracy_score(y_test, predictions)

# Save trained model
with open(MODEL_PATH, "wb") as file:
    pickle.dump(model, file)

print("Model training completed!")
print("Model accuracy:", round(accuracy * 100, 2), "%")
print("Model saved successfully!")