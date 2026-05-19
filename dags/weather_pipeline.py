#Library to be used
# pip install requests if not pre-installed
# pip install psycopg2 pandas
# pip install psycopg2-binary
import requests       # This help to call URLs (like a browser, but in Python code)
import psycopg2       # This helps Python talk to a PostgreSQL database
import pandas as pd   # This help to create tables (DataFrames) and export CSV
from datetime import datetime  # Save each records exact date and time

# Australian cities we want weather for
CITIES = [
    "Sydney",
    "Melbourne",
    "Brisbane",
    "Perth",
    "Adelaide",
    "Canberra",
    "Darwin",
    "Hobart"
]

# PostgreSQL connection details
# DB_HOST     = "localhost"  # If your database is running on the same machine as this script, use "localhost"
DB_HOST = "host.docker.internal"  # If your database is running on your local machine but this script is running inside Docker, use "host.docker.internal"
DB_NAME     = "weather_db"   
DB_USER     = "postgres"     
DB_PASSWORD = "VG@4ever"

# Initialize CSV file  
CSV_FILE = "australia_weather.csv"

# The API returns a weather "code" (a number) instead of words.
# Got this from https://open-meteo.com/en/docs#current=temperature_2m&hourly=&daily=
WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
    45: "Foggy", 48: "Icy fog",
    51: "Light drizzle", 53: "Moderate drizzle", 55: "Dense drizzle",
    61: "Slight rain", 63: "Moderate rain", 65: "Heavy rain",
    71: "Slight snow", 73: "Moderate snow", 75: "Heavy snow",
    80: "Slight showers", 81: "Moderate showers", 82: "Violent showers",
    95: "Thunderstorm", 96: "Thunderstorm with hail",
}

# The Open-Meteo API needs GPS coordinates (latitude, longitude)
CITY_COORDS = {
    "Sydney":    {"lat": -33.8688, "lon": 151.2093},
    "Melbourne": {"lat": -37.8136, "lon": 144.9631},
    "Brisbane":  {"lat": -27.4698, "lon": 153.0251},
    "Perth":     {"lat": -31.9505, "lon": 115.8605},
    "Adelaide":  {"lat": -34.9285, "lon": 138.6007},
    "Canberra":  {"lat": -35.2809, "lon": 149.1300},
    "Darwin":    {"lat": -12.4634, "lon": 130.8456},
    "Hobart":    {"lat": -42.8821, "lon": 147.3272},
}

#  STEP 1 — EXTRACT
#  Call the weather API and collect raw data for each city.
print("=" * 55)
print("🌦️  AUSTRALIA WEATHER ETL PIPELINE")
print("=" * 55)
print("\n📡 STEP 1 — EXTRACTING data from API...\n")
 
# This list will hold one dictionary per city (like one row in a table)
weather_data = []
 
for city in CITIES:
 
    # Look up the GPS coordinates for this city
    coords = CITY_COORDS[city]
 
    # Build the API request URL
    # We are asking for: temperature, feels-like, humidity, rainfall, weather code, and wind speed
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={coords['lat']}"
        f"&longitude={coords['lon']}"
        f"&current=temperature_2m,apparent_temperature,"
        f"relative_humidity_2m,precipitation,"
        f"weather_code,wind_speed_10m"
        f"&timezone=auto"
    )
 
    # Send the request to the API — this is like visiting a URL in your browser but instead of a webpage, we get back data (in JSON format)
    response = requests.get(url)
 
    # .json() converts the raw text response into a Python dictionary
    # so we can access values like data["current"]["temperature_2m"]
    data = response.json()
 
    # Navigate into the "current" section of the API response
    # The full response looks like: { "current": { "temperature_2m": 22.1, ... } }
    current = data["current"]
 
    # Extract each piece of data we need
    temperature = current["temperature_2m"]           # Actual temperature in °C
    feels_like  = current["apparent_temperature"]     # What it feels like in °C
    humidity    = current["relative_humidity_2m"]     # Humidity as a percentage
    rain        = current["precipitation"]            # Rainfall in mm
    wind        = current["wind_speed_10m"]           # Wind speed in km/h
    code        = current["weather_code"]             # Weather condition code (number)
    description = WEATHER_CODES.get(code, "Unknown") # Translate code → words
 
    # Record the current date and time (so we know when this data was collected)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
 
    # Bundle all the values into one dictionary and add it to our list
    weather_data.append({
        "city":        city,
        "timestamp":   timestamp,
        "temperature": temperature,
        "feels_like":  feels_like,
        "humidity":    humidity,
        "rain_mm":     rain,
        "wind_kmh":    wind,
        "weather":     description,
    })
 
    print(f"  ✅ {city} — {temperature}°C, {description}")
 
 # =============================================================
#  STEP 2 — TRANSFORM
#  Organise the data into a Pandas DataFrame.
#
#  Think of a DataFrame like a spreadsheet:
#    - Each dictionary in weather_data becomes one ROW
#    - Each key (city, temperature, etc.) becomes a COLUMN
# =============================================================
 
print("\n🔄 STEP 2 — TRANSFORMING into a table...\n")
 
# pd.DataFrame() converts our list of dictionaries into a table
df = pd.DataFrame(weather_data)
 
# Print the table so we can see it nicely in the terminal
# index=False hides the row numbers on the left
print(df.to_string(index=False))
 
#  STEP 3A — LOAD into PostgreSQL

print("\n🗄️  STEP 3A — SAVING to PostgreSQL...\n")
 
# Connect to the PostgreSQL database using the settings at the top
# If this fails, double-check your DB_HOST, DB_NAME, DB_USER, DB_PASSWORD
conn = psycopg2.connect(
    host=DB_HOST,
    dbname=DB_NAME,
    user=DB_USER,
    password=DB_PASSWORD
)
 
# Create a cursor — we use this to send SQL commands to the database
cursor = conn.cursor()

# CREATE TABLE IF NOT EXISTS:
cursor.execute("""
    CREATE TABLE IF NOT EXISTS weather (
        id          SERIAL PRIMARY KEY,
        city        VARCHAR(50),
        timestamp   TIMESTAMP,
        temperature FLOAT,
        feels_like  FLOAT,
        humidity    INT,
        rain_mm     FLOAT,
        wind_kmh    FLOAT,
        weather     VARCHAR(100)
    )
""")

# INSERT each city's data as a new row in the table

for row in weather_data:
    cursor.execute("""
        INSERT INTO weather
            (city, timestamp, temperature, feels_like,
             humidity, rain_mm, wind_kmh, weather)
        VALUES
            (%s, %s, %s, %s, %s, %s, %s, %s)
    """, (
        row["city"],
        row["timestamp"],
        row["temperature"],
        row["feels_like"],
        row["humidity"],
        row["rain_mm"],
        row["wind_kmh"],
        row["weather"],
    ))
    print(f"  ✅ {row['city']} inserted into PostgreSQL")
 
# conn.commit() saves all the inserts permanently to the database
# Without this line, the data is temporary and disappears when you disconnect!
conn.commit()
 
print("\n✅ All rows committed (saved) to PostgreSQL!")
 
# Always close the cursor and connection when you're done
# It's good practice — like closing a file after you're done reading it
cursor.close()
conn.close()

#  STEP 3B — LOAD into CSV
print(f"\n📄 STEP 3B — SAVING to CSV file ({CSV_FILE})...\n")
 
df.to_csv(CSV_FILE, index=False)
 
print(f"  ✅ Saved! Open '{CSV_FILE}' in Excel or Google Sheets.")

#  STEP 4 — ANALYSE
#  Use pandas to find interesting facts from the data.

print("\n" + "=" * 55)
print("   📊  WEATHER SUMMARY")
print("=" * 55)
 
# Find the row index (position) of the hottest, coldest, windiest city
hottest_idx  = df["temperature"].idxmax()
coldest_idx  = df["temperature"].idxmin()
windiest_idx = df["wind_kmh"].idxmax()
 
# Use .loc to look up the city name and value at that row
hottest_city  = df.loc[hottest_idx,  "city"]
coldest_city  = df.loc[coldest_idx,  "city"]
windiest_city = df.loc[windiest_idx, "city"]
 
print(f"\n🌡️  Hottest city   : {hottest_city} — {df.loc[hottest_idx, 'temperature']}°C")
print(f"🥶  Coldest city   : {coldest_city} — {df.loc[coldest_idx, 'temperature']}°C")
print(f"💨  Windiest city  : {windiest_city} — {df.loc[windiest_idx, 'wind_kmh']} km/h")
print(f"🌡️  Avg temperature: {df['temperature'].mean():.1f}°C")
print(f"🌧️  Total rainfall : {df['rain_mm'].sum():.1f} mm across all cities")
 
print("\n" + "=" * 55)
print("   ✅  PIPELINE COMPLETE!")
print(f"   📄  CSV     → {CSV_FILE}")
print(f"   🗄️   Postgres → 'weather' table in '{DB_NAME}'")
print("=" * 55 + "\n")