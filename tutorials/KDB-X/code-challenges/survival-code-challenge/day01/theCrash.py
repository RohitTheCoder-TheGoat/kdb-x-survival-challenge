import pykx as kx
import pandas as pd

# Load the REAL parquet
path = "/home/ubuntu/KX-Automated/kdb_course/tutorials/KDB-X/code-challenges/survival-code-challenge/day01/weather.parquet"
df = pd.read_parquet(path)
kx.q['weather'] = kx.toq(df)

# ---- STEP 1 & 2: Convert F to C, add date & hour columns ----
kx.q('''
weather: update 
    temperatureC:(temperatureF - 32) * 5 % 9,
    date:`date$time,
    hour:`hh$time 
  from weather
''')

# ---- STEP 3: Simple hourly average temperature (C) per date/hour/sensor ----
kx.q('avgTemp: select avgC:avg temperatureC by date, hour, sensorId from weather')

# ---- STEP 4: Weighted hourly average (humidity as weight) ----
kx.q('wavgTemp: select wavgC:humidity wavg temperatureC by date, hour, sensorId from weather')

print("================ QUIZ ANSWERS (2026.01.25) ================\n")

# Q1: Which sensor recorded the HIGHEST hourly average temperature?
q1 = kx.q('''
    first 1!`avgC xdesc select sensorId, avgC 
    from avgTemp where date=2026.01.25
''')
print("Q1 - Sensor with HIGHEST hourly avg temp:")
print(kx.q('''
    1#`avgC xdesc select sensorId, hour, avgC 
    from avgTemp where date=2026.01.25
'''))

# Q2: What was the HIGHEST hourly average temperature (C)?
print("\nQ2 - HIGHEST hourly avg temp (C):")
print(kx.q('max exec avgC from avgTemp where date=2026.01.25'))

# Q3: Which sensor had the LOWEST weighted hourly avg temperature (C)?
print("\nQ3 - Sensor with LOWEST weighted hourly avg temp:")
print(kx.q('''
    1#`wavgC xasc select sensorId, hour, wavgC 
    from wavgTemp where date=2026.01.25
'''))

# Q4: What was the LOWEST weighted average temperature (C)?
print("\nQ4 - LOWEST weighted hourly avg temp (C):")
print(kx.q('min exec wavgC from wavgTemp where date=2026.01.25'))

'''
Quiz answers
Which sensor had the highest average temperature on 2026.01.25 and what was the temperature?  

select from hourlyAvg where date=2026.01.25,  avgTempC=max avgTempC  

date      | hh |sensorId| avgTempC 
----------|----|--------| -------- 
2026.01.25| 4  |   25   | 24.54098  
Which sensor had the lowest weighted average temperature on 2026.01.25 and what was the temperature?

select from hourlyWavg where date=2026.01.25, wavgTemp=min wavgTemp 

date       | hh |sensorId| wavgTemp 
-----------|----|--------| -------- 
2026.01.25 | 20 | 18     | 23.22762 
'''
