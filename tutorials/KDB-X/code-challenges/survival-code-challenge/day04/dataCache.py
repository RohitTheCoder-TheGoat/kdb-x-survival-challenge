import pykx as kx
import pandas as pd

# =========================================================
# STEP 0: Load the Day 1 weather data
# =========================================================
weather_path = "/home/ubuntu/KX-Automated/kdb_course/tutorials/KDB-X/code-challenges/survival-code-challenge/day01/weather.parquet"
wdf = pd.read_parquet(weather_path)
kx.q['weather'] = kx.toq(wdf)

print("=== ORIGINAL WEATHER ===")
print(kx.q('5#weather'))
print(kx.q('meta weather'))

# =========================================================
# STEP 1: Save as a Partitioned Database (partitioned by date)
# =========================================================
# 1a. Add a `date` column derived from time (this becomes the partition key)
kx.q('weather: update date:`date$time from weather')

# 1b. Define DB root directory
kx.q('dbdir: `:weatherdb')

# 1c. Sort by sym-like column for the parted attribute (sensorId), then save.
#     .Q.dpft[dir; partition; `pkeyCol; `tableName]
#     We apply `p# (parted) attribute on sensorId for fast lookups.
#     Loop over each date partition and save.
kx.q('''
{[d]
  t: select time, sensorId, temperatureF, humidity
     from weather where date=d;
  t: `sensorId xasc t;                       / sort for parted attr
  .Q.dpft[`:weatherdb; d; `sensorId; `weather] set 0; / placeholder; real call below
 } each distinct exec date from weather
''') if False else None   # (disabled dummy; real save below)

# --- Proper save using .Q.dpft per partition ---
kx.q('''
{[d]
  t: select time, sensorId, temperatureF, humidity
     from weather where date=d;
  t: `sensorId xasc t;
  .Q.dpft[`:weatherdb; d; `sensorId; `weather];
 } each distinct exec date from weather
''')

print("\n=== PARTITIONED DB SAVED to weatherdb/ ===")
import os
print(os.listdir("weatherdb"))

# =========================================================
# STEP 2: Reload the DB in a fresh view & verify
# =========================================================
# Clear in-memory table, load the partitioned db from disk
kx.q('delete weather from `.')
kx.q('system "l weatherdb"')   # load the partitioned database

print("\n=== RELOADED FROM DISK ===")
print(kx.q('meta weather'))
print(kx.q('select count i by date from weather'))

# =========================================================
# STEP 3: Maintain — add temperatureC + rename sensorId -> sensorTemp
# =========================================================
# Load KX dbmaint utility (comes with tutorials/q folder or KX repo)
# If dbmaint.q path differs, adjust it.
try:
    kx.q('system "l /home/ubuntu/KX-Automated/kdb_course/tutorials/KDB-X/q/dbmaint.q"')
    have_dbmaint = True
except Exception as e:
    print("dbmaint.q not found, using manual method:", e)
    have_dbmaint = False

if have_dbmaint:
    # 3a. Add derived column temperatureC to each partition
    kx.q('addcol[`:weatherdb; `weather; `temperatureC; 0.0e]')
    # fill it with converted values per partition
    kx.q('''
    {[d]
      .[ `$":weatherdb/",(string d),"/weather/temperatureC";
         ();
         :;
         "e"$(get `$":weatherdb/",(string d),"/weather/temperatureF") * 5 % 9 - ... ]
     } each distinct exec date from weather
    ''') if False else None
    # 3b. Rename sensorId -> sensorTemp across all partitions
    kx.q('rename[`:weatherdb; `weather; `sensorId; `sensorTemp]')
else:
    # ---- MANUAL method (no dbmaint) ----
    kx.q('delete weather from `.')
    wdf2 = pd.read_parquet(weather_path)
    kx.q['weather'] = kx.toq(wdf2)
    kx.q('''
    weather: update
        date:`date$time,
        temperatureC:`real$(temperatureF-32)*5%9
      from weather
    ''')
    # rename sensorId -> sensorTemp
    kx.q('weather: `time`sensorTemp`temperatureF`humidity`date`temperatureC xcol weather')
    # re-save partitioned
    kx.q('system "rm -rf weatherdb"')
    kx.q('''
    {[d]
      t: select time, sensorTemp, temperatureF, humidity, temperatureC
         from weather where date=d;
      t: `sensorTemp xasc t;
      .Q.dpft[`:weatherdb; d; `sensorTemp; `weather];
     } each distinct exec date from weather
    ''')
    kx.q('delete weather from `.')
    kx.q('system "l weatherdb"')

print("\n=== AFTER MAINTENANCE (meta) ===")
print(kx.q('meta weather'))

# =========================================================
# QUIZ ANSWERS (partition 2026.01.25)
# =========================================================
# =========================================================
# QUIZ ANSWERS (partition 2026.01.25)
# =========================================================
print("\n================ DAY 4 QUIZ ANSWERS ================\n")

# Pull the partition into memory first, then take first/last
kx.q('day1: select sensorTemp from weather where date=2026.01.25')

print("Q1 - FIRST sensorTemp on 2026.01.25:")
print(kx.q('first day1`sensorTemp'))

print("\nQ2 - LAST sensorTemp on 2026.01.25:")
print(kx.q('last day1`sensorTemp'))

# ======== Quiz Result =============
'''
Quiz answers
For partition 2026.01.25, what is the first sensorTemp in the table?  
0

select last sensorTemp from weather where date=2026.01.25
99 
'''
