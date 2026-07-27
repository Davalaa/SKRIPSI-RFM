from sklearn.tree import DecisionTreeClassifier, export_text
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import pandas as pd
import joblib
import os


def train_decision_tree(df_cluster, save_model=True):
    X = df_cluster[["Recency", "Frequency", "Monetary"]]
    y = df_cluster["Segment_KMeans"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42,
        stratify=y if y.value_counts().min() >= 2 else None
    )

    model = DecisionTreeClassifier(random_state=42, max_depth=4)
    model.fit(X_train, y_train)

    y_pred = model.predict(X_test)
    accuracy = accuracy_score(y_test, y_pred)
    report = classification_report(y_test, y_pred, output_dict=True, zero_division=0)
    labels = sorted(y.unique())
    cm = confusion_matrix(y_test, y_pred, labels=labels)

    feature_importance = pd.DataFrame({
        "Feature": X.columns,
        "Importance": model.feature_importances_
    }).sort_values(by="Importance", ascending=False)

    if save_model:
        os.makedirs("model", exist_ok=True)
        joblib.dump(model, "model/decision_tree_model.pkl")

    return model, accuracy, report, cm, labels, feature_importance


def predict_segment(model, recency, frequency, monetary):
    input_data = pd.DataFrame(
        [[recency, frequency, monetary]],
        columns=["Recency", "Frequency", "Monetary"]
    )
    return model.predict(input_data)[0]


def get_tree_rules(model, feature_names=None):
    if feature_names is None:
        feature_names = ["Recency", "Frequency", "Monetary"]
    return export_text(model, feature_names=feature_names, decimals=1)