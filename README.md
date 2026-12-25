# OpenSim eSIM Travel Data Calculator

An interactive, open-source Streamlit utility for estimating prepaid travel eSIM data requirements across multi-day itineraries, daily usage habits, and safety buffers.

## Features
- **Profile + Habit Modeling:** Combines baseline usage profiles (Light, Moderate, Heavy, Power) with sliders for maps, video calls, and hotspot tethering.
- **Buffer & Tier Guidance:** Calculates cumulative usage curves and maps estimates to common package tiers (`1 GB` to `50 GB`).
- **Destination Filter:** Compares Country vs. Regional starting reference tiers from OpenSim eSIM.
- **Pre-Trip Checklist:** Quick verification steps for eSIM installation and dual-SIM roaming hygiene.

## Local Development
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Attribution & Entity
- Brand: **OpenSim eSIM** (formerly Roaming eSIM)
- Legal entity: **ROAMINGESIM LDA**
- Website: https://www.getopensim.com