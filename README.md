# How to run
pip install pandas
python build.py   (keep template.html in the same folder)

https://catubay-byte.github.io/holiday-airline-passenger-analysis/

I've built the project on made-up sample data (6,344 bookings, 2024–2025, fictional airlines). The Power BI .pbix file isn't included because I can't create one here; powerbi_guide.md gives you the load script, measures and page layout to build it.

Problem: holiday demand raises fares and delays and lowers passenger ratings. In this sample, Christmas–New Year compared with non-holiday dates shows:

• 2.2 times as many passengers
• fares 42% higher
• delays up from 22.7% to 37.7%

Business decisions

• Add Christmas capacity, after checking seat occupancy and cost, which the data doesn't include.
• Fix punctuality at Perla Pacific, the most delayed airline (38.1%).
• Offer early-bird fares and send delay alerts before holidays.

Passenger decisions

• Book at least 31 days ahead. Booking 31–60 days out is about 32% cheaper than 0–7 days.
• Choose Isla Air (23.3% delays) when fares are similar.
• Allow buffer time and check refund terms.

These patterns come from assumptions I wrote into the code, so replace the CSV with real data before presenting them as findings.

The zip holds the CSV, SQLite database, annotated SQL and Python, analysis report and Power BI guide. dashboard.html is a browser preview with five slicers and six charts; it needs internet to load the charts.
