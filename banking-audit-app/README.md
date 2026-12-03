# NileTrust Bank — Cybersecurity Audit Checklist (BINF 711)

An interactive audit checklist for a fictional Egyptian bank, built on **PCI DSS v4.0.1** and **NIST CSF 2.0**.

## Features
- 32 checklist items in 8 functional domains, each with: Section, Standard & Control, Audit Question, Action Items, Risk, Urgency, Justification
- Live status per item (Met / Partially met / Not met / Not reviewed) and notes for the client's answers
- **Hide completed items** toggle, filters by domain, auditor and risk, plus search
- Hover (?) on each item title shows its justification; the **Standard reference** pop-up shows the requirement number, page and NIST CSF text, with links to the official sources
- **Prioritized action plan** tab: unresolved items sorted by urgency, then risk, downloadable as CSV or a Markdown report
- English / Arabic toggle with right-to-left layout (Arabic item text is read from optional `(AR)` columns)
- Save and load progress as a JSON file, since a page refresh clears it

## Run locally
```bash
pip install -r requirements.txt
streamlit run app.py
```

## Deploy (Streamlit Community Cloud)
1. Push this folder to a GitHub repository.
2. Go to share.streamlit.io, sign in with GitHub, click **Create app**, pick the repo and set the main file to `app.py`.
3. Open the app link before the grading session to wake it up, since free apps sleep when unused.

Do not commit the PCI DSS PDF. Its license does not allow redistribution.

## Editing the content
All content is in `data/checklist.csv`, which has the same columns as the team's **Checklist** sheet.
To update it, edit the sheet, download the Checklist tab as CSV, and replace `data/checklist.csv`.

Optional extra columns the app picks up automatically:
- `PCI Excerpt`: the exact requirement text from your PDF, shown in the Standard reference pop-up
- `Section (AR)`, `TL;DR (AR)`, `Audit Question (AR)`, `Associated Action Items (AR)`, `Justification (AR)`: Arabic versions shown when the language is set to Arabic

`Standard & Control` must keep the format `PCI DSS v4.0.1 Req. X.Y.Z (p. N) | NIST CSF 2.0 AA.BB-01`, because the app reads the requirement, page and NIST IDs from it.
