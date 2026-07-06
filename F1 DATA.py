import os
import fastf1
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np

cache_dir = "f1_cache"
os.makedirs(cache_dir, exist_ok=True)

fastf1.Cache.enable_cache(cache_dir)

year = int(input("Enter year (e.g. 2023): "))
race = input("Enter race name (e.g. Silverstone): ")
session_type = input("Session (R = race, Q = quali) : ").upper()

driver1 = input("Enter first driver code (e.g. HAM): ").upper()
driver2 = input("Enter second driver code (or press enter to skip): ").upper()

session = fastf1.get_session(year, race, session_type)
session.load()

laps = session.laps

if session.laps.empty:
    print("No lap data availabe for this session (too old or incomplete).")
    exit()
    
laps1 = session.laps.pick_drivers(driver1).pick_quicklaps()
laps2 = session.laps.pick_drivers(driver2).pick_quicklaps()

d1_times = laps1["LapTime"].dt.total_seconds()
d2_times = laps2["LapTime"].dt.total_seconds()

d1_avg = d1_times.mean()
d2_avg = d2_times.mean()

d1_std = d1_times.std()
d2_std = d2_times.std()

if laps1.empty or laps2.empty:
    print("No data found for one or both drivers.")
    exit()

results = session.results
filtered_results = results[results["Abbreviation"].isin([driver1, driver2])]

print("\n Finishing Positions:")
print(filtered_results[["Abbreviation", "Position"]])

pit_laps = laps[laps["PitInTime"].notna()]
pit_summary = pit_laps.groupby("Driver").size()
filtered_pits = pit_summary.loc[pit_summary.index.isin([driver1, driver2])]

print("\n Pit Stops:")
print(filtered_pits)

tyre_usage = laps.groupby(["Driver", "Compound"]).size()
filtered_tyres = tyre_usage.loc[pd.IndexSlice[[driver1, driver2], :]]

print("\n Tyre Usage:")
print(filtered_tyres)

laps1 = session.laps.pick_drivers(driver1).dropna(subset=["LapTime"]).copy()
laps2 = session.laps.pick_drivers(driver2).dropna(subset=["LapTime"]).copy()
laps1["Stint"] = laps1["Stint"]
laps2["Stint"] = laps2["Stint"]
stint1 = laps.groupby("Stint")["LapTime"].mean().dt.total_seconds()
stint2 = laps.groupby("Stint")["LapTime"].mean().dt.total_seconds()

print("\n Stint Performance: ")
print(f"{driver1}:\n", stint1)
print(f"{driver2}:\n", stint2)

d1_start = laps1["LapTime"].dt.total_seconds().iloc[:5].mean()
d1_end = laps1["LapTime"].dt.total_seconds().iloc[-5:].mean()
d2_start = laps2["LapTime"].dt.total_seconds().iloc[:5].mean()
d2_end = laps2["LapTime"].dt.total_seconds().iloc[-5:].mean()

print("\n Race Degradation:")
print(f"{driver1}: {d1_start:.2f}s -> {d1_end:.2f}s")
print(f"{driver2}: {d2_start:.2f}s -> {d2_end:.2f}s")

print("\n ENGINEER VERDICT:")

d1 = laps1["LapTime"].dt.total_seconds()
d2 = laps2["LapTime"].dt.total_seconds()

pace_winner = driver1 if d1.mean() < d2.mean() else driver2
print(f"Faster overall pace: {pace_winner}")

cons_winner = driver1 if d1.std() < d2.std() else driver2
print(f"More consistent: {cons_winner}")

d1_drop = d1_end - d1_start
d2_drop = d2_end - d2_start

deg_winner = driver1 if d1_drop < d2_drop else driver2
print(f"Better tyre management: {deg_winner}")

score1 = (d2.mean() - d1.mean()) + (d2.std()  - d1.std())  + (d2_drop - d1_drop)
score2 = (d1.mean() - d2.mean()) + (d1.std() - d2.std()) + (d1_drop - d2_drop)
overall = driver1 if score1 > score2 else driver2
print(f"\n OVERALL: {overall} had the better race")

laps1 = laps1.dropna(subset=["LapTime"]).copy()
laps2 = laps2.dropna(subset=["LapTime"]).copy()

plt.figure()
plt.plot(laps1['LapNumber'], d1, label=driver1)
if driver2 != "":
    plt.plot(laps2['LapNumber'], d2, label=driver2)

plt.legend()
plt.xlabel("Lap")
plt.ylabel("Lap Time (seconds)")
plt.title(f"{driver1} vs {driver2}")

plt.show()
