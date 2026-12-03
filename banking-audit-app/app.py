"""
NileTrust Bank - Cybersecurity Audit Checklist (BINF 711)

Interactive audit checklist built on PCI DSS v4.0.1 and NIST CSF 2.0.
Data lives in data/checklist.csv (export of the team's "Checklist" sheet)
and data/nist_csf.csv. Edit the CSVs, not this file, to change content.
"""

import json
import re
from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

DATA_DIR = Path(__file__).parent / "data"

# Official sources (checked links)
PCI_LIBRARY_URL = "https://www.pcisecuritystandards.org/document_library/"
NIST_CSF_PDF_URL = "https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf"
NIST_CSF_PAGE_URL = "https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final"

STATUSES = ["Not reviewed", "Met", "Partially met", "Not met"]
URGENCY_ORDER = {"Immediate": 0, "1–2 Weeks": 1, "1–3 Months": 2, "3–6 Months": 3}
RISK_ORDER = {"High": 0, "Medium": 1, "Low": 2}
RISK_COLOR = {"High": "red", "Medium": "orange", "Low": "green"}
URGENCY_COLOR = {"Immediate": "red", "1–2 Weeks": "orange", "1–3 Months": "blue", "3–6 Months": "gray"}
STATUS_ICON = {"Not reviewed": "⚪", "Met": "🟢", "Partially met": "🟡", "Not met": "🔴"}

# Columns that can have an Arabic version, named "<column> (AR)" in the CSV
TRANSLATABLE = ["Section", "TL;DR", "Audit Question", "Associated Action Items", "Justification"]

UI = {
    "en": {
        "title": "NileTrust Bank — Cybersecurity Audit Checklist",
        "subtitle": "PCI DSS v4.0.1 · NIST CSF 2.0 · Prepared by the BINF 711 audit team",
        "lang": "Language",
        "filters": "Filters",
        "section": "Domain",
        "owner": "Auditor",
        "risk": "Risk",
        "search": "Search",
        "hide_done": "Hide completed (Met) items",
        "progress": "Audit progress",
        "tab_check": "Checklist",
        "tab_plan": "Prioritized action plan",
        "tab_about": "Standards & scope",
        "question": "Audit question",
        "actions": "Associated action items",
        "why": "Justification",
        "status": "Status",
        "notes": "Client answer / evidence notes",
        "reference": "Standard reference",
        "risk_lbl": "Risk",
        "urg_lbl": "Urgency",
        "met": "Met",
        "partial": "Partially met",
        "notmet": "Not met",
        "notrev": "Not reviewed",
        "no_items": "No items match the filters.",
        "all_done": "All items in this domain are completed.",
        "plan_intro": "Unresolved items, ordered by urgency, then risk.",
        "include_notrev": "Include items not yet reviewed",
        "plan_empty": "No unresolved items yet. Mark items as Not met or Partially met in the checklist.",
        "dl_csv": "Download action plan (CSV)",
        "dl_md": "Download action plan (Markdown report)",
        "save": "Save progress",
        "load": "Load saved progress",
        "reset": "Reset all statuses",
        "save_help": "Streamlit forgets progress on page refresh. Download it here and load it back if needed.",
        "pci_text": "Open your PCI DSS v4.0.1 PDF at this page to show the exact requirement text.",
        "pci_lib": "PCI SSC Document Library",
        "nist_src": "NIST CSF 2.0 (CSWP 29), Appendix A",
        "excerpt": "Requirement text",
        "page": "page",
    },
    "ar": {
        "title": "بنك نايل ترست — قائمة تدقيق الأمن السيبراني",
        "subtitle": "PCI DSS v4.0.1 · NIST CSF 2.0 · إعداد فريق التدقيق لمقرر BINF 711",
        "lang": "اللغة",
        "filters": "عوامل التصفية",
        "section": "المجال",
        "owner": "المدقق",
        "risk": "الخطورة",
        "search": "بحث",
        "hide_done": "إخفاء البنود المستوفاة",
        "progress": "تقدم التدقيق",
        "tab_check": "قائمة التدقيق",
        "tab_plan": "خطة الإجراءات حسب الأولوية",
        "tab_about": "المعايير والنطاق",
        "question": "سؤال التدقيق",
        "actions": "الإجراءات المرتبطة",
        "why": "المبرر",
        "status": "الحالة",
        "notes": "إجابة العميل / ملاحظات الأدلة",
        "reference": "مرجع المعيار",
        "risk_lbl": "الخطورة",
        "urg_lbl": "الأولوية الزمنية",
        "met": "مستوفى",
        "partial": "مستوفى جزئيًا",
        "notmet": "غير مستوفى",
        "notrev": "لم تتم مراجعته",
        "no_items": "لا توجد بنود مطابقة لعوامل التصفية.",
        "all_done": "تم استيفاء جميع البنود في هذا المجال.",
        "plan_intro": "البنود غير المحلولة مرتبة حسب الأولوية الزمنية ثم الخطورة.",
        "include_notrev": "تضمين البنود التي لم تتم مراجعتها",
        "plan_empty": "لا توجد بنود غير محلولة بعد. حدّد البنود كغير مستوفاة أو مستوفاة جزئيًا.",
        "dl_csv": "تنزيل خطة الإجراءات (CSV)",
        "dl_md": "تنزيل خطة الإجراءات (تقرير Markdown)",
        "save": "حفظ التقدم",
        "load": "تحميل تقدم محفوظ",
        "reset": "إعادة تعيين جميع الحالات",
        "save_help": "يفقد التطبيق التقدم عند تحديث الصفحة. نزّله هنا وأعد تحميله عند الحاجة.",
        "pci_text": "افتح ملف PCI DSS v4.0.1 على هذه الصفحة لعرض نص المتطلب الدقيق.",
        "pci_lib": "مكتبة وثائق PCI SSC",
        "nist_src": "إطار NIST CSF 2.0 (CSWP 29)، الملحق أ",
        "excerpt": "نص المتطلب",
        "page": "صفحة",
    },
}
STATUS_LABEL_KEY = {"Not reviewed": "notrev", "Met": "met", "Partially met": "partial", "Not met": "notmet"}


# ---------------------------------------------------------------- data
@st.cache_data
def load_checklist() -> pd.DataFrame:
    df = pd.read_csv(DATA_DIR / "checklist.csv", dtype=str).fillna("")
    df = df[df["ID"].str.strip() != ""].copy()
    std = df["Standard & Control"]
    df["PCI Req"] = std.str.extract(r"Req\.\s*([\d.]+)", expand=False).fillna("")
    df["PCI Page"] = std.str.extract(r"\(p\.\s*(\d+)\)", expand=False).fillna("")
    df["NIST IDs"] = std.apply(lambda s: re.findall(r"[A-Z]{2}\.[A-Z]{2}-\d{2}", s))
    return df.reset_index(drop=True)


@st.cache_data
def load_nist() -> dict:
    path = DATA_DIR / "nist_csf.csv"
    if not path.exists():
        return {}
    n = pd.read_csv(path, dtype=str).fillna("")
    return {r["ID"]: (r["Function"], r["Subcategory text"]) for _, r in n.iterrows()}


def field(row: pd.Series, col: str, lang: str) -> str:
    """Arabic text when available, otherwise English."""
    if lang == "ar":
        ar = row.get(f"{col} (AR)", "")
        if isinstance(ar, str) and ar.strip():
            return ar
    return row[col]


# ---------------------------------------------------------------- state
def init_state(df: pd.DataFrame) -> None:
    if "status" not in st.session_state:
        st.session_state.status = {
            r["ID"]: (r["Status"] if r.get("Status") in STATUSES else "Not reviewed")
            for _, r in df.iterrows()
        }
    if "notes" not in st.session_state:
        st.session_state.notes = {r["ID"]: "" for _, r in df.iterrows()}


def set_status(item_id: str) -> None:
    val = st.session_state.get(f"w_status_{item_id}")
    st.session_state.status[item_id] = val if val in STATUSES else "Not reviewed"


def set_note(item_id: str) -> None:
    st.session_state.notes[item_id] = st.session_state.get(f"w_note_{item_id}", "")


# ---------------------------------------------------------------- UI pieces
def reference_popover(row: pd.Series, nist: dict, t: dict) -> None:
    with st.popover(f"📖 {t['reference']}", use_container_width=False):
        req, page = row["PCI Req"], row["PCI Page"]
        st.markdown(f"**PCI DSS v4.0.1 — Requirement {req}** ({t['page']} {page})")
        excerpt = row.get("PCI Excerpt", "")
        if isinstance(excerpt, str) and excerpt.strip():
            st.markdown(f"> {excerpt}")
        else:
            st.caption(t["pci_text"])
        st.markdown(f"[{t['pci_lib']}]({PCI_LIBRARY_URL})")
        st.divider()
        for nid in row["NIST IDs"]:
            func, text = nist.get(nid, ("", ""))
            st.markdown(f"**NIST CSF 2.0 — {nid}** ({func})")
            if text:
                st.markdown(f"> {text}")
        st.markdown(f"[{t['nist_src']}]({NIST_CSF_PDF_URL})")


def render_item(row: pd.Series, nist: dict, t: dict, lang: str) -> None:
    iid = row["ID"]
    status = st.session_state.status[iid]
    with st.container(border=True):
        top_l, top_r = st.columns([5, 2])
        with top_l:
            st.markdown(
                f"{STATUS_ICON[status]} **{iid} · {field(row, 'TL;DR', lang)}**",
                help=f"{t['why']}: {field(row, 'Justification', lang)}",
            )
            risk, urg = row["Risk / Severity"], row["Urgency"]
            st.markdown(
                f":{RISK_COLOR.get(risk, 'gray')}-badge[{t['risk_lbl']}: {risk}] "
                f":{URGENCY_COLOR.get(urg, 'gray')}-badge[{t['urg_lbl']}: {urg}] "
                f":gray-badge[{row['Owner']}]"
            )
            st.caption(row["Standard & Control"])
        with top_r:
            reference_popover(row, nist, t)

        st.markdown(f"**{t['question']}:** {field(row, 'Audit Question', lang)}")
        with st.expander(t["actions"]):
            st.markdown(field(row, "Associated Action Items", lang).replace("\n", "  \n"))
            st.markdown(f"**{t['why']}:** {field(row, 'Justification', lang)}")

        c1, c2 = st.columns([3, 4])
        with c1:
            st.segmented_control(
                t["status"],
                STATUSES,
                format_func=lambda s: t[STATUS_LABEL_KEY[s]],
                default=status,
                key=f"w_status_{iid}",
                on_change=set_status,
                args=(iid,),
            )
        with c2:
            st.text_input(
                t["notes"],
                value=st.session_state.notes.get(iid, ""),
                key=f"w_note_{iid}",
                on_change=set_note,
                args=(iid,),
            )


def action_plan(df: pd.DataFrame, include_not_reviewed: bool) -> pd.DataFrame:
    wanted = {"Not met", "Partially met"} | ({"Not reviewed"} if include_not_reviewed else set())
    plan = df[df["ID"].map(st.session_state.status).isin(wanted)].copy()
    plan["Status"] = plan["ID"].map(st.session_state.status)
    plan["Notes"] = plan["ID"].map(st.session_state.notes)
    plan["_u"] = plan["Urgency"].map(URGENCY_ORDER).fillna(9)
    plan["_r"] = plan["Risk / Severity"].map(RISK_ORDER).fillna(9)
    plan["_s"] = plan["Status"].map({"Not met": 0, "Partially met": 1, "Not reviewed": 2})
    plan = plan.sort_values(["_u", "_r", "_s", "ID"]).reset_index(drop=True)
    plan.insert(0, "Priority", range(1, len(plan) + 1))
    return plan


def plan_markdown(plan: pd.DataFrame, lang: str) -> str:
    lines = [
        "# NileTrust Bank — Prioritized Security Action Plan",
        f"Prepared {date.today().isoformat()} · Standards: PCI DSS v4.0.1, NIST CSF 2.0",
        "",
    ]
    for _, r in plan.iterrows():
        lines += [
            f"## {r['Priority']}. {r['ID']} — {field(r, 'TL;DR', lang)}",
            f"- **Status:** {r['Status']}  |  **Risk:** {r['Risk / Severity']}  |  **Urgency:** {r['Urgency']}",
            f"- **Domain:** {field(r, 'Section', lang)}  |  **Responsible auditor:** {r['Owner']}",
            f"- **Standard:** {r['Standard & Control']}",
            f"- **Finding / notes:** {r['Notes'] or '—'}",
            "",
            "**Action items:**",
            "",
            field(r, "Associated Action Items", lang),
            "",
            f"**Why it matters:** {field(r, 'Justification', lang)}",
            "",
        ]
    return "\n".join(lines)


# ---------------------------------------------------------------- page
def main() -> None:
    st.set_page_config(page_title="NileTrust Audit Checklist", page_icon="🛡️", layout="wide")
    df = load_checklist()
    nist = load_nist()
    init_state(df)

    with st.sidebar:
        lang_choice = st.radio("Language / اللغة", ["English", "العربية"], horizontal=True)
        lang = "ar" if lang_choice == "العربية" else "en"
        t = UI[lang]

        st.subheader(t["filters"])
        sections = list(dict.fromkeys(df["Section"]))
        sel_sections = st.multiselect(t["section"], sections, default=sections)
        owners = sorted(df["Owner"].unique())
        sel_owners = st.multiselect(t["owner"], owners, default=owners)
        sel_risk = st.multiselect(t["risk"], list(RISK_ORDER), default=list(RISK_ORDER))
        query = st.text_input(t["search"])
        hide_done = st.toggle(t["hide_done"], value=False)

        st.divider()
        st.download_button(
            t["save"],
            data=json.dumps({"status": st.session_state.status, "notes": st.session_state.notes},
                            ensure_ascii=False, indent=2),
            file_name="audit_progress.json",
            mime="application/json",
            help=t["save_help"],
            use_container_width=True,
        )
        up = st.file_uploader(t["load"], type="json")
        if up is not None and st.session_state.get("_loaded") != up.file_id:
            saved = json.load(up)
            st.session_state.status.update({k: v for k, v in saved.get("status", {}).items() if v in STATUSES})
            st.session_state.notes.update(saved.get("notes", {}))
            for k in list(st.session_state.keys()):
                if k.startswith("w_"):
                    del st.session_state[k]
            st.session_state._loaded = up.file_id
            st.rerun()
        if st.button(t["reset"], use_container_width=True):
            st.session_state.status = {i: "Not reviewed" for i in df["ID"]}
            st.session_state.notes = {i: "" for i in df["ID"]}
            for k in list(st.session_state.keys()):
                if k.startswith("w_"):
                    del st.session_state[k]
            st.rerun()

    if lang == "ar":
        st.markdown(
            "<style>.stMainBlockContainer, section[data-testid='stSidebar'] "
            "{direction: rtl; text-align: right;}</style>",
            unsafe_allow_html=True,
        )

    st.title(f"🛡️ {t['title']}")
    st.caption(t["subtitle"])

    counts = pd.Series(st.session_state.status).value_counts()
    total = len(df)
    m = st.columns(5)
    m[0].metric(t["progress"], f"{total - counts.get('Not reviewed', 0)}/{total}")
    m[1].metric(f"🟢 {t['met']}", counts.get("Met", 0))
    m[2].metric(f"🟡 {t['partial']}", counts.get("Partially met", 0))
    m[3].metric(f"🔴 {t['notmet']}", counts.get("Not met", 0))
    m[4].metric(f"⚪ {t['notrev']}", counts.get("Not reviewed", 0))
    st.progress((total - counts.get("Not reviewed", 0)) / total)

    tab_check, tab_plan, tab_about = st.tabs([t["tab_check"], t["tab_plan"], t["tab_about"]])

    with tab_check:
        view = df[
            df["Section"].isin(sel_sections)
            & df["Owner"].isin(sel_owners)
            & df["Risk / Severity"].isin(sel_risk)
        ]
        if query:
            q = query.lower()
            view = view[view.apply(lambda r: q in " ".join(map(str, r.values)).lower(), axis=1)]
        if view.empty:
            st.info(t["no_items"])
        for section in [s for s in sections if s in set(view["Section"])]:
            rows = view[view["Section"] == section]
            met = sum(st.session_state.status[i] == "Met" for i in rows["ID"])
            label = field(rows.iloc[0], "Section", lang)
            with st.expander(f"**{label}** — {met}/{len(rows)} {t['met']}", expanded=True):
                shown = 0
                for _, row in rows.iterrows():
                    if hide_done and st.session_state.status[row["ID"]] == "Met":
                        continue
                    render_item(row, nist, t, lang)
                    shown += 1
                if shown == 0:
                    st.success(t["all_done"])

    with tab_plan:
        st.markdown(t["plan_intro"])
        inc = st.checkbox(t["include_notrev"], value=False)
        plan = action_plan(df, inc)
        if plan.empty:
            st.info(t["plan_empty"])
        else:
            for _, r in plan.iterrows():
                with st.container(border=True):
                    st.markdown(
                        f"### {r['Priority']}. {STATUS_ICON[r['Status']]} {r['ID']} — {field(r, 'TL;DR', lang)}"
                    )
                    st.markdown(
                        f":{URGENCY_COLOR.get(r['Urgency'], 'gray')}-badge[{t['urg_lbl']}: {r['Urgency']}] "
                        f":{RISK_COLOR.get(r['Risk / Severity'], 'gray')}-badge[{t['risk_lbl']}: {r['Risk / Severity']}] "
                        f":gray-badge[{field(r, 'Section', lang)}]"
                    )
                    st.caption(r["Standard & Control"])
                    if r["Notes"]:
                        st.markdown(f"**{t['notes']}:** {r['Notes']}")
                    st.markdown(field(r, "Associated Action Items", lang).replace("\n", "  \n"))
                    st.markdown(f"**{t['why']}:** {field(r, 'Justification', lang)}")
            export = plan[["Priority", "ID", "Status", "Risk / Severity", "Urgency", "Section", "TL;DR",
                           "Standard & Control", "Associated Action Items", "Justification", "Owner", "Notes"]]
            c1, c2 = st.columns(2)
            c1.download_button(t["dl_csv"], export.to_csv(index=False).encode("utf-8-sig"),
                               "action_plan.csv", "text/csv", use_container_width=True)
            c2.download_button(t["dl_md"], plan_markdown(plan, lang).encode("utf-8"),
                               "action_plan.md", "text/markdown", use_container_width=True)

    with tab_about:
        st.markdown(
            f"""
**Client:** NileTrust Bank (fictional Egyptian retail bank that issues cards and acquires merchant payments).

**Scope:** systems that store, process or transmit card data (core banking, card management, ATM network,
POS acquiring, internet and mobile banking, DR site) and the vendors connected to them.

**Standards**
- **PCI DSS v4.0.1** — main source of requirements. Available from the [{t['pci_lib']}]({PCI_LIBRARY_URL}).
  Page numbers refer to the page footers of the official PDF.
- **NIST CSF 2.0** (NIST CSWP 29) — second reference on every item.
  [PDF]({NIST_CSF_PDF_URL}) · [Publication page]({NIST_CSF_PAGE_URL})

**Rating scales**
- Risk / Severity: High, Medium, Low
- Urgency: Immediate, 1–2 Weeks, 1–3 Months, 3–6 Months
"""
        )


if __name__ == "__main__":
    main()
