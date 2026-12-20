# Apollo Hospitals · Appointment Performance Dashboard

An interactive Streamlit dashboard for Apollo Hospitals' appointment data, covering booking volume, no-shows, patient engagement, revenue, doctor quality and operational efficiency across 75,000 appointments and 320 doctors (2022–2024).

**Live app: https://rohitmakwanaa-apollo-dashboard-dashboard-f0elis.streamlit.app/

**Repository: https://github.com/rohitmakwanaa/apollo-dashboard/tree/main

## Key results

| Metric | Value |
|---|---|
| Appointments | 75,000 |
| Completion rate | 73.7% |
| No-show rate | 15.94% |
| Patient collections (out-of-pocket) | ₹7.39 Cr |
| Estimated potential collections from no-shows | ₹1.89 Cr |
| Average utilisation | 76.6% |

## No-show rate

No-Show Rate = No-Show ÷ (Completed + No-Show + Cancelled)

Scheduled appointments are excluded from the denominator because their outcome has not yet been recorded.

## Dashboard tabs

- **Volume & Operations:** monthly and quarterly volume, outcome split, booking channels, weekday × hour demand.
- **No-Show Risk:** no-show rate by lead time, time of day, reminder type, specialty, city and appointment type × channel.
- **Patients & Engagement:** prior no-show history, age and gender, visit reason, membership, chronic conditions and loyalty.
- **Revenue & Finance:** revenue by specialty and city, payment modes, insurance coverage, and estimated potential collections.
- **Doctors & Quality:** utilisation, doctor experience against fee, waiting time, satisfaction and top-rated doctors.
- **Operations Efficiency:** no-show trend, outcome mix by channel, utilisation against waiting time, city comparison and a specialty scorecard.

The sidebar filters (dates, specialty, city, booking channel, appointment type) apply to every tab after you press **Apply filters**.

## Data

- `data/apollo_appointments_clean.csv`: cleaned appointments (75,000 rows, 54 columns)
- `data/apollo_doctors_clean.csv`: cleaned doctors (320 rows, 15 columns)
- `raw_data/`: the original files, used by the notebook

## Known data caveats

- **1,785 rows** have more prior no-shows than prior visits. They are flagged in `history_flag` and kept, with a note.
- **7,091 completed visits** are flagged as insured but show no insurer payment. Insurance figures use only the visits where the insurer paid.
- **Walk-In bookings are In-Clinic only.** Combining Walk-In with Home Visit or Video Consult returns no data.
- **Utilisation is recorded per appointment,** so specialty averages are averages across appointments.
- **Estimated potential collections** use each specialty's listed fee scaled by the fee realisation rate of completed visits. They are estimates, not billed amounts.

## Running locally

```bash
pip install -r requirements.txt
streamlit run dashboard.py
```

## Notebook

`jupy.ipynb` contains the cleaning and exploratory analysis. It loads the raw files from `raw_data/`.

## Built with

Python, pandas, NumPy, Plotly and Streamlit.
