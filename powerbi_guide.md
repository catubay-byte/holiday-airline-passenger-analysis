# Power BI build guide

## 1. Load data (Home > Transform data > New source > Blank query > Advanced Editor)
```
let
    // Change to the folder where you saved the CSV
    Source = Csv.Document(File.Contents("C:\Project\passengers.csv"), [Delimiter=",", Encoding=65001]),
    // First row becomes column names
    Headers = Table.PromoteHeaders(Source),
    // Set data types so measures calculate correctly
    Typed = Table.TransformColumnTypes(Headers, {{"booking_id", Int64.Type}, {"flight_date", type date},
        {"year", Int64.Type}, {"days_before", Int64.Type}, {"fare_php", type number},
        {"delay_min", Int64.Type}, {"rating", Int64.Type}}, "en-US")
in
    Typed
```
Name the query **bookings**.

## 2. DAX measures (Modeling > New measure, one at a time)
```
// Number of bookings in the current slicer selection
Passengers = COUNTROWS(bookings)
// Mean ticket price
Avg Fare = AVERAGE(bookings[fare_php])
// Share of bookings on delayed flights (format as %)
Delay Rate = DIVIDE(CALCULATE([Passengers], bookings[status] = "Delayed"), [Passengers])
// Share of cancelled bookings (format as %)
Cancel Rate = DIVIDE(CALCULATE([Passengers], bookings[status] = "Cancelled"), [Passengers])
// Satisfaction score, 1 to 5
Avg Rating = AVERAGE(bookings[rating])
// Sort key: select booking_window, then Sort by column > Window Order (this one is a NEW COLUMN)
Window Order = SWITCH(bookings[booking_window], "0-7 days",1, "8-30 days",2, "31-60 days",3, 4)
```

## 3. Report pages
**Slicers (all pages, use View > Sync slicers):** year, holiday, airline, route, booking_window.

| Page | Visual | Fields |
|---|---|---|
| Overview | 5 cards | the five measures |
| Overview | Clustered column | holiday, Passengers |
| Overview | Donut | status, Passengers |
| Airlines | Bar | airline, Delay Rate |
| Airlines | Matrix | airline by holiday, Cancel Rate |
| Passengers | Line | booking_window, Avg Fare (filter by route) |
| Passengers | Scatter | days_before (X), fare_php (Y), booking_id in Values |
| Decisions | Text boxes | decisions from analysis.md |

Save as **HolidayFlights.pbix**.
