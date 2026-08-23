# Horsepower Prediction App

An Arabic Flask application that estimates a car engine's horsepower from
fuel economy, cylinder count, displacement, acceleration, and model year.

## Run with Docker

Build and start the application with Docker Compose:

```bash
docker compose up --build
```

Open <http://localhost:5050>. To use a different host port, place a value such
as `APP_PORT=8000` in a local `.env` file before starting the container.

Stop the application with:

```bash
docker compose down
```

## Requirements

- Python 3.10+
- The packages listed in `requirements.txt`

## Run locally

```bash
python -m venv .venv
```

Activate the environment:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS or Linux
source .venv/bin/activate
```

Install dependencies and start the app:

```bash
python -m pip install -r requirements.txt
python app.py
```

Open <http://localhost:5000>.

The server binds to `127.0.0.1` by default. Set `FLASK_HOST`, `PORT`, or
`FLASK_DEBUG=1` when a different local development configuration is needed.

## Retrain the model

The repository includes a trained model for the demo. To rebuild it from
`Automobile.csv`:

```bash
python train_model.py
```

The training script uses a fixed random seed so repeated runs use the same
train/test split.

## Inputs

| Field | Accepted range |
| --- | --- |
| Fuel economy | 10–50 MPG |
| Cylinders | 4–12 |
| Displacement | 50–500 |
| Acceleration | 5–25 seconds |
| Model year | 1970–2025 |

The prediction is educational and should not be treated as a certified engine
measurement.
