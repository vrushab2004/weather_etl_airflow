# 🌦️ Australia Weather ETL Pipeline — Version 2 (Airflow Orchestration)

This is **Version 2** of my Australia Weather ETL project.  
Version 1 was a simple Python script that had to be run manually.  
Version 2 uses **Apache Airflow** to run it automatically every day at **3pm Melbourne time**.

> 🔗 Version 1 (manual script): [australia-weather-etl](https://github.com/YOUR_USERNAME/australia-weather-etl)

---

## 📌 What This Project Does

Every day at 3pm Melbourne time, Airflow automatically:

1. **Extracts** live weather data for 8 Australian cities from the [Open-Meteo API](https://open-meteo.com) (free, no API key needed)
2. **Transforms** the raw data into a clean table
3. **Loads** the data into a PostgreSQL database AND a CSV file

**Cities covered:**
Sydney, Melbourne, Brisbane, Perth, Adelaide, Canberra, Darwin, Hobart

---

## 🛠️ Tools & Technologies

| Tool | Purpose |
|---|---|
| Python 3 | Programming language |
| Apache Airflow | Orchestration — schedules and runs the pipeline automatically |
| Docker | Runs Airflow in a container on your computer |
| Open-Meteo API | Free weather data source |
| PostgreSQL | Database to store weather data |
| pandas | Data transformation and CSV export |

---

## 📂 Project Structure

```
australia_weather_airflow/
│
├── dags/
│   ├── australia_weather_etl.py   ← The ETL script (Version 1 script)
│   └── weather_dag.py             ← The Airflow DAG (scheduler)
│
├── logs/                          ← Airflow stores run logs here (auto-generated)
├── plugins/                       ← Empty for now, required by Airflow
├── config/                        ← Empty for now, required by Airflow
├── docker-compose.yaml            ← Tells Docker how to run Airflow
├── .env                           ← Airflow user ID config
└── README.md                      ← This file
```

---

## ⚙️ How to Set This Up From Scratch

Follow these steps exactly in order.

---

### Step 1 — Install Prerequisites

You need these installed before anything else:

- **Python 3** → https://www.python.org/downloads/
- **Docker Desktop** → https://www.docker.com/products/docker-desktop/
- **PostgreSQL** → https://www.postgresql.org/download/
- **WSL (Windows only)** → Open PowerShell and run:
  ```powershell
  wsl --install
  ```
  Restart your computer after this.

---

### Step 2 — Create a PostgreSQL Database

1. Open **pgAdmin** (installed with PostgreSQL)
2. On the left panel: right-click **Databases → Create → Database**
3. Name it `weather_db`
4. Click **Save**

The ETL script will create the `weather` table automatically on first run.

---

### Step 3 — Clone This Repository

```bash
git clone https://github.com/YOUR_USERNAME/australia-weather-airflow.git
cd australia-weather-airflow
```

---

### Step 4 — Update Your PostgreSQL Password

Open `dags/australia_weather_etl.py` and update this line with your PostgreSQL password:

```python
DB_PASSWORD = "your_password_here"
```

> ⚠️ Never commit real passwords to GitHub. In a production project you would use environment variables or a `.env` file for this.

---

### Step 5 — Start Airflow with Docker

Open a terminal in the project folder and run these commands one by one:

**Initialise Airflow (first time only):**
```bash
docker compose up airflow-init
```
Wait until you see `airflow-init exited with code 0` — that means success.

**Start all Airflow services:**
```bash
docker compose up -d
```
The `-d` flag runs everything in the background. Wait about 2 minutes for everything to start up.

---

### Step 6 — Install Python Libraries Inside Docker

```bash
docker compose exec airflow-worker python -m pip install --user requests psycopg2-binary pandas
```

This installs the required libraries inside the Docker container where Airflow runs.

---

### Step 7 — Open the Airflow UI

Go to: **http://localhost:8080**

Login with:
- Username: `airflow`
- Password: `airflow`

---

### Step 8 — Turn On and Run the DAG

1. Find `australia_weather_etl` in the DAG list
2. Click the **toggle switch** on the left to turn it **on (blue)**
3. Click the DAG name → click **▶ Trigger DAG** to run it immediately for testing
4. Watch the task turn **green** ✅

From now on it will run automatically every day at 3pm Melbourne time — no manual steps needed.

---

## 📊 Checking Your Data

**In pgAdmin** — open Query Tool on `weather_db` and run:
```sql
SELECT * FROM weather ORDER BY timestamp DESC;
```

**In the CSV file** — check inside the `dags/` folder for `australia_weather.csv`

---

## 🔍 How the DAG Works

```
weather_dag.py
      ↓
Airflow checks: is it 3pm Melbourne time?
      ↓
YES → runs this command in the terminal:
      python /opt/airflow/dags/australia_weather_etl.py
      ↓
ETL script fetches data → saves to PostgreSQL + CSV
```

The DAG file (`weather_dag.py`) is just 20 lines — it doesn't contain any ETL logic itself. It just tells Airflow **when** to run the existing ETL script and **how** to run it (via a bash command).

---

## 📅 Schedule

The pipeline runs on this cron schedule:
```
0 15 * * *
```
Which means: **minute 0, hour 15 (3pm), every day, every month, every day of the week.**

---

## 🗺️ What's Coming in Version 3

- ☁️ **Snowflake** — move from local PostgreSQL to a cloud data warehouse
- 📊 **Power BI** — live dashboard connected to Snowflake
- 🐳 **Docker** — properly containerise the full pipeline

---

## 🙋 About

I'm learning Data Engineering from scratch.  
This project is part of my learning journey — building real pipelines step by step.

Connect with me on LinkedIn: [Your LinkedIn URL]
