# NHS Workforce Burnout & Shift-Attrition Early-Warning Control Centre

A **zero-budget, zero-burden** early-warning overlay that reads existing Friday rota spreadsheets to spot clinician fatigue **14 days before** it turns into sudden sickness or emergency agency cover.

**Live Interactive Demo:** [https://YOUR-USERNAME.github.io/nhs-burnout-early-warning/](https://YOUR-USERNAME.github.io/nhs-burnout-early-warning/)  
*(Runs entirely in your browser on synthetic data. Zero servers, zero logins, zero patient data.)*

---

## The Problem
Hospitals rarely see a burnout crisis coming until a nurse or junior doctor calls in sick at 6:00 AM or hands in their notice. That triggers a costly chain reaction: emergency agency cover, heavier loads on whoever is left on the ward, and more exhaustion.

Most wellbeing tools fail because they ask already-tired frontline staff to fill out extra mood surveys or log into new apps.

## The Zero-Burden Design
This tool adds **0 minutes per week** for frontline nurses and doctors.
* **No new apps or logins:** Clinicians keep caring for patients and checking their normal NHS rota app.
* **Uses data already exported:** Rota coordinators drop their standard weekly Friday CSV export into the browser.
* **Actionable plain English:** Instead of black-box math, managers see the exact trigger behind a Red or Amber flag (e.g., *Back-to-back night shifts*, *Short rest gaps (<11h)*, or *Missed break ratio*) and make one calm shift tweak two weeks early.
* **Unexpected absence ripple check:** Sudden sick calls today are handled using normal bank/float/agency rules. Next Friday's updated CSV automatically flags extra strain on covering staff to prevent a domino effect.

---

## How It Fits Existing NHS Systems
This is **not** another competing platform to buy or maintain. It sits as a read-only overlay beside systems trusts already use:
* **RLDatix / Allocate HealthRoster:** Builds shifts and logs leave; this layer spots cumulative multi-week fatigue.
* **Patchwork Health / Bank Systems:** Fills empty shifts; this layer helps prevent gaps before they open.
* **HealthRota:** Manages self-rostering and swaps; this layer catches when late swaps stack up into burnout.
* **ESR & Staff Surveys:** Look backward at last month's absence; this layer looks **14 days forward**.

---

## Lean Six Sigma (DMAIC) & 30-Second Rollback
Built around a **Level 0 Reversible** shadow-pilot model so IT and ward managers can test it without risking live rosters:

1. **Define:** Target last-minute sickness spikes and emergency agency reliance.
2. **Measure:** Read the existing Friday pseudonymised roster CSV export (8 standard columns).
3. **Analyze:** Score shift strain and surface plain-English triggers (paired with Python `SMOTE` + `XGBoost` + `SHAP` reference pipeline in `app.py`).
4. **Improve:** Make one calm rota adjustment two weeks early during the normal Friday review.
5. **Control:** Run a 14-day shadow pilot beside current rotas.

**Zero-Panic Rollback:** Stop uploading the weekly CSV, close the browser tab (clears local session data), and continue using the baseline rota—no IT tickets or downtime required.

---

## Five Safes Governance Alignment
Designed with UK Secure Data Environment (SDE) readiness in mind:
* **Safe Projects:** Strictly for preventing burnout and improving rota fairness—never for scoring or disciplining staff.
* **Safe People:** Used only by authorised rota coordinators and wellbeing leads during normal Friday reviews.
* **Safe Data:** Zero patient records. Real names and payroll IDs are replaced with random codes (`Staff_Code_001`) before entering the browser.
* **Safe Settings:** Uploaded CSV files are processed strictly inside your local browser session—nothing leaves your device.
* **Safe Outputs:** Public ward charts apply small-number suppression (`< 5` masked to `0`) so individuals cannot be singled out.

---

## What's Inside the Repo
* **`index.html`** — Complete single-file GitHub Pages dashboard featuring:
  * Hospital → Division → Ward drill-down navigation & role lenses (*Executive / Division Lead / Ward Coordinator*).
  * Pre- vs. Post-Intervention trend chart (clearly labeled as *illustrative simulation* until validated in a real pilot).
  * Click-to-drill-down popups on every chart bar, point, and doughnut slice.
  * Coordinator Action Screen (15 rows per page with page slider, `All / Red / Amber / Green` filter, and colour-coded risk scores).
  * Coordinator Action Centre for local admin task reminders.
  * Governance & Five Safes compliance page with audit log.
  * One-click **Download Sample CSV (360 rows)** button to test local uploads immediately.
* **`app.py` & `requirements.txt`** — Optional Python reference implementation (`pandas`, `SMOTE`, `XGBoost`, `SHAP`, `Streamlit`).

---

## Expected CSV Format (For Local Testing)
To test your own pseudonymised spreadsheet locally, use these 8 exact column headers:
`Staff_Code`, `Ward`, `Consecutive_Nights`, `Short_Turnarounds_14d`, `Unpaid_Overtime_Hrs`, `Last_Min_Swaps_30d`, `Missed_Break_Ratio`, `Weeks_Since_Annual_Leave`

---

## Research Papers & Integrity Verification
* **Public White Paper:** *Preventing Acute Workforce Attrition: Rethinking How We Protect Our Hospital Teams* (`NHS_Burnout_Early_Warning_White_Paper_2.pdf`, December 2026)
* **Technical Blueprint (v1.0):** *Clinician Burnout & Shift-Attrition Early-Warning Control Centre: Technical Blueprint and Implementation Guide* (`Technical Workpaper & Blueprint_ Clinician Burnout & Shift-Attrition Early-Warning Control Centre_2.pdf`, December 2026)
* **SHA-256 Hash (Technical Blueprint v1.0):** `ea2a6e79da921b8a23967ce0be7684a28a4a63908aa2c2c54b2f2c90018c1a75`
* **Anchored Timestamp:** 23 December 2026 (UTC)
* **Zenodo DOI:** `[10.5281/zenodo.25573757]`
---

## Author & Disclaimer
Created by **Ashwin Yadhav Kumar** (ORCID: `0009-0007-2825-4474`).  
*Note: This prototype runs on synthetic data by default. Business-case comparisons are illustrative simulations until validated through a real NHS shadow pilot. No real staff or patient data is stored or transmitted.*
