import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

df = pd.read_csv('C:/Andmeteadus/archive/games_cleaned.csv')

# known before the match starts
model_df = df.dropna(subset=["winner", "white_rating", "black_rating"]).copy()
model_df["rating_diff_white"] = (
    model_df["white_rating"] - model_df["black_rating"]
)
model_df["avg_rating"] = (
    model_df["white_rating"] + model_df["black_rating"]
) / 2.0

num_features = ["rating_diff_white", "avg_rating"]
cat_features = [
    c for c in ["time_format", "rated"] if c in model_df.columns
]

X = model_df[num_features + cat_features]
y = model_df["winner"]
# Train / test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# Preprocessing + Logistic Regression pipeline
preprocessor = ColumnTransformer(
    transformers=[
        (
            "num",
            Pipeline([
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler()),
            ]),
            num_features,
        ),
        (
            "cat",
            Pipeline([
                ("imputer", SimpleImputer(strategy="most_frequent")),
                ("ohe", OneHotEncoder(handle_unknown="ignore")),
            ]),
            cat_features,
        ),
    ]
)

clf = Pipeline([
    ("prep", preprocessor),
    ("model", LogisticRegression(max_iter=1000)),
])

clf.fit(X_train, y_train)
y_pred = clf.predict(X_test)
# Evaluate against majority class
majority_class = y_train.mode()[0]
baseline_acc = (y_test == majority_class).mean()
model_acc = accuracy_score(y_test, y_pred)

print(f"Majority-Class Baseline Accuracy ({majority_class}): {baseline_acc:.1%}")
print(f"Logistic Regression Test Accuracy: {model_acc:.1%}\n")
print("Classification Report:")
print(classification_report(y_test, y_pred, zero_division=0))

# 5. Inspect feature weights for predicting a White win
feature_names = clf.named_steps["prep"].get_feature_names_out()
white_idx = list(clf.named_steps["model"].classes_).index("white")
coefs = clf.named_steps["model"].coef_[white_idx]

importance = pd.Series(coefs, index=feature_names).sort_values(ascending=False)
print("Top Feature Coefficients for Predicting 'white' Win:")
print(importance.round(3))
