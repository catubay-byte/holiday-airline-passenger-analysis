# Holiday Airline Passenger project: generates CSV -> SQLite -> analysis -> dashboard
import csv, json, random, sqlite3, datetime as dt
import pandas as pd

random.seed(42)  # same data on every run
# Holiday windows (approximate travel periods) and their demand weight
HOL = {"Non-Holiday":[("09-01","09-20",1.0)], "Holy Week":[("03-27","04-06",1.6)],
       "Undas":[("10-29","11-03",1.3)], "Christmas-New Year":[("12-18","12-31",2.2)]}
# Fictional airlines: (name, probability of delay in a normal period)
AIR = [("Isla Air",.16),("Bayan Airways",.22),("Perla Pacific",.28)]
# Routes: (name, base fare in PHP)
ROUTE = [("MNL-CEB",2800),("MNL-DVO",3500),("MNL-MPH",3200),("MNL-SIN",8500),("MNL-NRT",14000)]

# 1) SIMULATE one row per booking (synthetic, NOT real passengers)
rows=[]; pid=1
for year in (2024,2025):
    for hol,[(a,b,w)] in HOL.items():
        start=dt.date.fromisoformat(f"{year}-{a}"); days=(dt.date.fromisoformat(f"{year}-{b}")-start).days
        for _ in range(int(500*w*(1.08 if year==2025 else 1))):
            air,p=random.choice(AIR); route,base=random.choice(ROUTE)
            lead=int(random.triangular(0,120,20))                       # days booked before flight
            window="0-7 days" if lead<8 else "8-30 days" if lead<31 else "31-60 days" if lead<61 else "61+ days"
            mult={"0-7 days":1.45,"8-30 days":1.15,"31-60 days":1.0,"61+ days":.9}[window]
            fare=round(base*mult*(1+(w-1)*.35)*random.uniform(.85,1.15)) # assumed holiday premium
            r=random.random(); dp=p*(1+(w-1)*.6)                         # holidays raise delay risk
            status="Cancelled" if r<.015*w else "Delayed" if r<.015*w+dp else "On Time"
            delay=random.randint(15,180) if status=="Delayed" else 0
            rating=max(1,min(5,round(random.gauss({"On Time":4.2,"Delayed":2.8,"Cancelled":1.6}[status],.7))))
            rows.append(dict(booking_id=pid,flight_date=str(start+dt.timedelta(random.randint(0,days))),year=year,
                holiday=hol,airline=air,route=route,days_before=lead,booking_window=window,
                fare_php=fare,status=status,delay_min=delay,rating=rating)); pid+=1
df=pd.DataFrame(rows); df.to_csv("passengers.csv",index=False)

# 2) DATABASE: annotated SQL kept in its own file, then executed
sql="""-- Holiday passenger database (SQLite). Load passengers.csv into table 'bookings' first.
-- Lookup table: one row per airline
CREATE TABLE dim_airline AS SELECT DISTINCT airline FROM bookings;
-- Lookup table: one row per route
CREATE TABLE dim_route AS SELECT DISTINCT route FROM bookings;
-- Reusable summary: volume, fare, delay rate and rating per holiday
CREATE VIEW v_holiday AS
SELECT holiday, COUNT(*) AS passengers, ROUND(AVG(fare_php)) AS avg_fare,
       ROUND(100.0*SUM(status='Delayed')/COUNT(*),1) AS delay_pct,   -- share delayed
       ROUND(AVG(rating),2) AS avg_rating
FROM bookings GROUP BY holiday;
"""
open("database.sql","w").write(sql)
import os
if os.path.exists("airline_holiday.db"): os.remove("airline_holiday.db")
con=sqlite3.connect("airline_holiday.db"); df.to_sql("bookings",con,index=False); con.executescript(sql); con.commit()

# 3) ANALYSIS: every number in the report is computed from the data
def summary(col):  # KPIs grouped by one column
    g=df.groupby(col)
    return pd.DataFrame({"passengers":g.size(),"avg_fare":g.fare_php.mean().round(),
      "delay_pct":(g.status.apply(lambda s:(s=="Delayed").mean())*100).round(1),
      "cancel_pct":(g.status.apply(lambda s:(s=="Cancelled").mean())*100).round(1),
      "rating":g.rating.mean().round(2)})
def table(t):      # DataFrame -> Markdown table
    head=[t.index.name]+list(t.columns)
    return "\n".join(["| "+" | ".join(map(str,head))+" |","|"+"---|"*len(head)]+
        ["| "+" | ".join(map(str,[i]+list(r)))+" |" for i,r in zip(t.index,t.values.tolist())])
H,A,W=summary("holiday"),summary("airline"),summary("booking_window")
# Route-neutral fare comparison: each fare relative to its route's average
df["fare_idx"]=df.fare_php/df.groupby("route").fare_php.transform("mean")
idx=df.groupby("booking_window").fare_idx.mean()
save=(1-idx["31-60 days"]/idx["0-7 days"])*100
x,n=H.loc["Christmas-New Year"],H.loc["Non-Holiday"]
report=f"""# Holiday Airline Passenger Analysis
**Data note:** synthetic sample ({len(df):,} bookings). The patterns come from assumptions in build.py, so they show the method, not real market facts.

## Problem
Holiday demand surges bring higher fares, more delays and cancellations, and lower satisfaction.
Questions: How big is the surge? Who performs worst? When should passengers book?

## Findings
{table(H)}

{table(A)}

{table(W)}

- Christmas-New Year vs Non-Holiday: passengers {x.passengers/n.passengers:.1f}x, fare {x.avg_fare/n.avg_fare-1:+.0%}, delay rate {n.delay_pct}% to {x.delay_pct}%.
- Highest delay rate: {A.delay_pct.idxmax()} ({A.delay_pct.max()}%). Lowest: {A.delay_pct.idxmin()} ({A.delay_pct.min()}%).
- Booking 31-60 days ahead is about {save:.0f}% cheaper than 0-7 days (compared within routes).

## Business decisions (airline)
1. Add Christmas capacity (extra flights or larger aircraft), after checking load factor and cost, which this data lacks.
2. Run a punctuality plan for {A.delay_pct.idxmax()}: spare crew, standby aircraft, longer turnaround at peaks.
3. Offer early-bird fares 31-60+ days out to spread demand.
4. Send delay alerts and set rebooking rules before each holiday.

## Passenger decisions
1. Book at least 31 days ahead.
2. Prefer {A.delay_pct.idxmin()} when fares are similar.
3. In holiday periods, leave buffer time and avoid tight connections.
4. Check rebooking and refund terms before paying.

## Success measures
Track delay %, cancel %, average rating and share booked 31+ days ahead, holiday against holiday.
"""
open("analysis.md","w").write(report)

# 4) DASHBOARD preview: data embedded, slicers filter every chart
data=df[["year","holiday","airline","route","booking_window","fare_php","status","rating"]].values.tolist()
html=open("template.html").read().replace("__DATA__",json.dumps(data,separators=(",",":")))
open("dashboard.html","w").write(html)
print(report); print(con.execute("select * from v_holiday").fetchall())
