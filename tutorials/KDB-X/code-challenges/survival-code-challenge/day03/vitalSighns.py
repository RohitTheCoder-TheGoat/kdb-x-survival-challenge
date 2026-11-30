import pykx as kx
import pandas as pd

# =========================================================
# STEP 1: Load both datasets
# =========================================================

# --- 1a. Load weather (Day 1 parquet) ---
weather_path = "/home/ubuntu/KX-Automated/kdb_course/tutorials/KDB-X/code-challenges/survival-code-challenge/day01/weather.parquet"
wdf = pd.read_parquet(weather_path)
kx.q['weather'] = kx.toq(wdf)

# Add Celsius-free but keep temperatureF; ensure sorted by time (needed for aj)
kx.q('weather: `time xasc weather')

print("=== WEATHER (head) ===")
print(kx.q('5#weather'))
print(kx.q('meta weather'))

# --- 1b. Load vitals.csv ---
# Required types: time=timestamp(p), heartRate=int(i), hydration=real(e)
# CSV columns assumed: time,heartRate,hydration  (header present)
kx.q('vitals: ("PIE"; enlist ",") 0: `:vitals.csv')

# Ensure sorted by time (needed for aj)
kx.q('vitals: `time xasc vitals')

print("\n=== VITALS (head) ===")
print(kx.q('5#vitals'))
print(kx.q('meta vitals'))

# =========================================================
# STEP 2: As-of join — closest PREVIOUS weather for each vitals row
# =========================================================
# aj matches each vitals row with the most recent weather row at/just before its time.
# Weather has multiple sensors per timestamp; aj on `time alone takes the LAST
# matching weather row per time bucket. To attribute a sensor, we join on time.
kx.q('joined: aj[`time; vitals; weather]')

print("\n=== JOINED (head) ===")
print(kx.q('5#joined'))
print(kx.q('meta joined'))

# =========================================================
# STEP 3: High-stress points (HR > 100 AND temp > 77F)
# =========================================================
kx.q('stress: select from joined where heartRate > 100, temperatureF > 77')

# add hour-of-day column for Q3
kx.q('stress: update hour:`hh$time from stress')

print("\n=== HIGH-STRESS POINTS (head) ===")
print(kx.q('5#stress'))

# =========================================================
# QUIZ ANSWERS
# =========================================================
print("\n================ DAY 3 QUIZ ANSWERS ================\n")

# Q1: Which sensor's data was matched most often during the asof join?
print("Q1 - Sensor matched most often in asof join:")
print(kx.q('''
    1# `cnt xdesc select cnt:count i by sensorId from joined
'''))

# Q2: How many high-stress points (HR>100 AND Temp>77F)?
print("\nQ2 - Number of high-stress points:")
print(kx.q('count stress'))

# Q3: During which hour of day do high-stress points most frequently occur?
print("\nQ3 - Hour with most high-stress points:")
print(kx.q('''
    1# `cnt xdesc select cnt:count i by hour from stress
'''))

# ====================Quiz Result ======================

'''
Quiz answers (including q code that can be used to avoid creating visualization)
Which sensor’s weather data was matched most often during the asof join?

select from joined where heartRate > 100, temperatureF > 77
28
How many high-stress points (HR > 100 and Temp > 77°F) are visible on the chart? 

count select from joined where heartRate > 100, temperatureF > 77 
10
During which hour of the day do the high-stress points most frequently occur?

`x xdesc select count i by time.hh from joined where heartRate > 100, temperatureF > 77 
1pm 
13
'''
