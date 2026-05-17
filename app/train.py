from pathlib import Path

from joblib import dump
from sklearn.datasets import fetch_california_housing
from sklearn.linear_model import LinearRegression


# Save the model next to this script so the Docker image and local app can load it easily.
MODEL_PATH = Path(__file__).with_name("model.pkl")


def main() -> None:
    # Load the built-in California housing dataset.
    housing = fetch_california_housing()

    # Train a very simple baseline model for easy teaching and fast iteration.
    model = LinearRegression()
    model.fit(housing.data, housing.target)

    # Persist the trained model so the API can reuse it without retraining.
    dump(model, MODEL_PATH)

    print("Training complete.")
    print(f"Model saved to: {MODEL_PATH}")


if __name__ == "__main__":
    main()

