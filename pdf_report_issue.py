import io
from datetime import datetime
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak,
)
from reportlab.graphics.shapes import Drawing, Rect


def mini_bar(pct, color_hex, width=100, height=8):
    d = Drawing(width, height)
    d.add(Rect(0, 0, width, height, fillColor=colors.HexColor("#f1f5f9"), strokeColor=None))
    fw = max(0, min(width, width * pct / 100))
    if fw > 0:
        d.add(Rect(0, 0, fw, height, fillColor=colors.HexColor(color_hex), strokeColor=None))
    return d


def PS(name, **kw):
    return ParagraphStyle(name, **kw)


def generate_issue_pdf_report(df, rep_df, total_all, resolved_all, res_rate,
                               bugs_all, impr_all, open_all, n_rep,
                               project_key, fetched_at):
    buf = io.BytesIO()

    # ── Palette ───────────────────────────────────────────────────
    C_BLUE   = colors.HexColor("#2563eb")
    C_DARK   = colors.HexColor("#0f172a")
    C_SLATE  = colors.HexColor("#475569")
    C_LIGHT  = colors.HexColor("#f0f4f8")
    C_GREEN  = colors.HexColor("#10b981")
    C_RED    = colors.HexColor("#ef4444")
    C_ORANGE = colors.HexColor("#f97316")
    C_WHITE  = colors.white
    C_BORDER = colors.HexColor("#e2e8f0")
    C_HDR    = colors.HexColor("#1e40af")

    TYPE_COLORS = {
        "Bug":         "#ef4444", "Improvement": "#3b82f6", "Task":       "#8b5cf6",
        "Epic":        "#f97316", "Story":       "#22c55e", "New Feature": "#06b6d4",
        "Sub-task":    "#eab308", "Initiative":  "#ec4899",
    }
    TYPE_ICONS = {
        "Bug": "Bug", "Improvement": "Impr", "Task": "Task", "Epic": "Epic",
        "Story": "Story", "New Feature": "Feature", "Sub-task": "Sub", "Initiative": "Init",
    }
    STATUS_COLORS = {
        "NEW": "#3b82f6", "To Do": "#8b5cf6", "In Progress": "#f97316",
        "Assigned To Developer": "#06b6d4", "IN TESTING": "#eab308",
        "RE-TEST FAIL": "#ef4444", "ACCEPTED": "#10b981", "Done": "#22c55e",
        "Rejected": "#94a3b8", "BLOCKED": "#dc2626",
    }
    PRIORITY_COLORS = {
        "Highest": "#ef4444", "High": "#f97316",
        "Medium":  "#eab308", "Low":  "#22c55e", "Lowest": "#3b82f6",
    }

    pw = A4[0] - 3 * cm

    # ── Shared paragraph styles ────────────────────────────────────
    sTitle   = PS("sTitle",  fontSize=24, textColor=C_WHITE,  fontName="Helvetica-Bold", leading=30, alignment=TA_CENTER)
    sSub     = PS("sSub",    fontSize=10, textColor=colors.HexColor("#bfdbfe"), fontName="Helvetica", leading=14, alignment=TA_CENTER)
    sSecH    = PS("sSecH",   fontSize=13, textColor=C_BLUE,   fontName="Helvetica-Bold", leading=18, spaceBefore=14, spaceAfter=6)
    sBody    = PS("sBody",   fontSize=9,  textColor=C_DARK,   fontName="Helvetica",      leading=13)
    sBold    = PS("sBold",   fontSize=9,  textColor=C_DARK,   fontName="Helvetica-Bold", leading=13)
    sSmall   = PS("sSmall",  fontSize=8,  textColor=C_SLATE,  fontName="Helvetica",      leading=11)
    sCenter  = PS("sCenter", fontSize=9,  textColor=C_DARK,   fontName="Helvetica",      leading=13, alignment=TA_CENTER)
    sCB      = PS("sCB",     fontSize=9,  textColor=C_DARK,   fontName="Helvetica-Bold", leading=13, alignment=TA_CENTER)
    sWhite   = PS("sWhite",  fontSize=9,  textColor=C_WHITE,  fontName="Helvetica-Bold", leading=13, alignment=TA_CENTER)
    sGreen   = PS("sGreen",  fontSize=9,  textColor=C_GREEN,  fontName="Helvetica-Bold", leading=13, alignment=TA_CENTER)
    sRed     = PS("sRed",    fontSize=9,  textColor=C_RED,    fontName="Helvetica-Bold", leading=13, alignment=TA_CENTER)
    sOrange  = PS("sOrange", fontSize=9,  textColor=C_ORANGE, fontName="Helvetica-Bold", leading=13, alignment=TA_CENTER)
    sBlue    = PS("sBlue",   fontSize=9,  textColor=C_BLUE,   fontName="Helvetica-Bold", leading=13, alignment=TA_CENTER)

    def base_style():
        return TableStyle([
            ("BACKGROUND",    (0, 0), (-1, 0), C_HDR),
            ("TEXTCOLOR",     (0, 0), (-1, 0), C_WHITE),
            ("FONTNAME",      (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE",      (0, 0), (-1, 0), 8.5),
            ("ALIGN",         (0, 0), (-1, 0), "CENTER"),
            ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
            ("ROWBACKGROUNDS",(0, 1), (-1, -1), [C_WHITE, C_LIGHT]),
            ("FONTNAME",      (0, 1), (-1, -1), "Helvetica"),
            ("FONTSIZE",      (0, 1), (-1, -1), 8.5),
            ("GRID",          (0, 0), (-1, -1), 0.4, C_BORDER),
            ("TOPPADDING",    (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
            ("LEFTPADDING",   (0, 0), (-1, -1), 6),
            ("RIGHTPADDING",  (0, 0), (-1, -1), 6),
        ])

    story = []

    # ════════════════════════════════════════════════════
    # COVER
    # ════════════════════════════════════════════════════
    cover = Table([[Paragraph("Issue Tracker Report", sTitle)]], colWidths=[pw])
    cover.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, -1), C_HDR),
        ("TOPPADDING",    (0, 0), (-1, -1), 28),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 28),
        ("LEFTPADDING",   (0, 0), (-1, -1), 20),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 20),
        ("ROUNDEDCORNERS",(0, 0), (-1, -1), 8),
    ]))
    story.append(cover)
    story.append(Spacer(1, 0.3 * cm))

    meta = Table([[
        Paragraph(f"Project: <b>{project_key}</b>", sSmall),
        Paragraph(f"Generated: <b>{fetched_at}</b>", sSmall),
        Paragraph(f"Total Issues: <b>{total_all:,}</b>", sSmall),
        Paragraph(f"Reporters: <b>{n_rep}</b>", sSmall),
    ]], colWidths=[pw / 4] * 4)
    meta.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, -1), colors.HexColor("#eff6ff")),
        ("ALIGN",         (0, 0), (-1, -1), "CENTER"),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING",    (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("GRID",          (0, 0), (-1, -1), 0.4, C_BORDER),
    ]))
    story.append(meta)
    story.append(Spacer(1, 0.5 * cm))

    # ════════════════════════════════════════════════════
    # SECTION 1 — EXECUTIVE SUMMARY
    # ════════════════════════════════════════════════════
    story.append(Paragraph("1. Executive Summary", sSecH))
    story.append(HRFlowable(width=pw, thickness=1.5, color=C_BLUE, spaceAfter=8))

    kpi = Table([
        [Paragraph("METRIC", sWhite), Paragraph("VALUE", sWhite),
         Paragraph("METRIC", sWhite), Paragraph("VALUE", sWhite)],
        [Paragraph("Total Issues",    sBold), Paragraph(f"{total_all:,}",  sBlue),
         Paragraph("Total Bugs",      sBold), Paragraph(f"{bugs_all:,}",   sRed)],
        [Paragraph("Improvements",    sBold), Paragraph(f"{impr_all:,}",   sBlue),
         Paragraph("Still Open (NEW)",sBold), Paragraph(f"{open_all:,}",   sOrange)],
        [Paragraph("Resolved Issues", sBold), Paragraph(f"{resolved_all:,}", sGreen),
         Paragraph("Resolution Rate", sBold), Paragraph(f"{res_rate}%",    sGreen)],
        [Paragraph("Active Reporters",sBold), Paragraph(f"{n_rep}",        sBlue),
         Paragraph("Bug Rate",        sBold), Paragraph(f"{round(bugs_all/total_all*100,1) if total_all else 0}%", sRed)],
    ], colWidths=[pw * 0.28, pw * 0.22, pw * 0.28, pw * 0.22])
    kpi.setStyle(TableStyle([
        ("BACKGROUND",    (0, 0), (-1, 0), C_HDR),
        ("TEXTCOLOR",     (0, 0), (-1, 0), C_WHITE),
        ("FONTNAME",      (0, 0), (-1, 0), "Helvetica-Bold"),
        ("ALIGN",         (0, 0), (-1, -1), "LEFT"),
        ("ALIGN",         (1, 0), (1, -1), "CENTER"),
        ("ALIGN",         (3, 0), (3, -1), "CENTER"),
        ("VALIGN",        (0, 0), (-1, -1), "MIDDLE"),
        ("ROWBACKGROUNDS",(0, 1), (-1, -1), [C_WHITE, C_LIGHT]),
        ("FONTSIZE",      (0, 0), (-1, -1), 9),
        ("GRID",          (0, 0), (-1, -1), 0.4, C_BORDER),
        ("TOPPADDING",    (0, 0), (-1, -1), 7),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
        ("LEFTPADDING",   (0, 0), (-1, -1), 10),
        ("RIGHTPADDING",  (0, 0), (-1, -1), 10),
        ("LINEAFTER",     (1, 1), (1, -1), 1.5, C_BORDER),
    ]))
    story.append(kpi)
    story.append(Spacer(1, 0.6 * cm))

    # ════════════════════════════════════════════════════
    # SECTION 2 — ISSUE TYPE SUMMARY
    # ════════════════════════════════════════════════════
    story.append(Paragraph("2. Issue Type Summary", sSecH))
    story.append(HRFlowable(width=pw, thickness=1.5, color=C_BLUE, spaceAfter=8))

    type_counts = df["issue_type"].value_counts().reset_index()
    type_counts.columns = ["Type", "Count"]
    type_counts["Pct"] = (type_counts["Count"] / total_all * 100).round(1)

    it_hdr = [Paragraph("Issue Type", sWhite), Paragraph("Count", sWhite),
              Paragraph("% of Total", sWhite), Paragraph("Resolved", sWhite),
              Paragraph("Resolution %", sWhite), Paragraph("Visual", sWhite)]
    it_rows = [it_hdr]
    for _, row in type_counts.iterrows():
        t = row["Type"]
        c_hex = TYPE_COLORS.get(t, "#6366f1")
        resolved_t = int(df[(df["issue_type"] == t) & df["status"].isin(["Done", "ACCEPTED"])].shape[0])
        res_pct_t = round(resolved_t / row["Count"] * 100, 1) if row["Count"] else 0
        bar_c = "#10b981" if res_pct_t >= 60 else ("#eab308" if res_pct_t >= 30 else "#ef4444")
        it_rows.append([
            Paragraph(f"<b>{t}</b>", PS(f"it{t}", fontSize=9, textColor=colors.HexColor(c_hex), fontName="Helvetica-Bold", leading=13)),
            Paragraph(str(int(row["Count"])), sCB),
            Paragraph(f"{row['Pct']}%", sCenter),
            Paragraph(str(resolved_t), sGreen),
            Paragraph(f"{res_pct_t}%", PS(f"rp{t}", fontSize=9, textColor=colors.HexColor(bar_c), fontName="Helvetica-Bold", leading=13, alignment=TA_CENTER)),
            mini_bar(row["Pct"], c_hex, width=110, height=8),
        ])

    it_cw = [pw * 0.22, pw * 0.12, pw * 0.12, pw * 0.12, pw * 0.14, pw * 0.28]
    it_tbl = Table(it_rows, colWidths=it_cw, repeatRows=1)
    it_tbl.setStyle(base_style())
    story.append(it_tbl)
    story.append(Spacer(1, 0.6 * cm))

    # ════════════════════════════════════════════════════
    # SECTION 3 — REPORTER LEADERBOARD
    # ════════════════════════════════════════════════════
    story.append(Paragraph("3. Reporter Leaderboard", sSecH))
    story.append(HRFlowable(width=pw, thickness=1.5, color=C_BLUE, spaceAfter=8))

    lb_hdr = [
        Paragraph("Reporter",    sWhite), Paragraph("Total",      sWhite),
        Paragraph("Bugs",        sWhite), Paragraph("Improvem.",   sWhite),
        Paragraph("Resolved",    sWhite), Paragraph("Res %",       sWhite),
        Paragraph("High Prio",   sWhite), Paragraph("Retest Fail", sWhite),
        Paragraph("Blocked",     sWhite), Paragraph("Open",        sWhite),
    ]
    lb_rows = [lb_hdr]
    for _, r in rep_df.iterrows():
        lb_rows.append([
            Paragraph(r["reporter"], sBold),
            Paragraph(str(int(r["total"])),        sBlue),
            Paragraph(str(int(r["bugs"])),         sRed),
            Paragraph(str(int(r["improv"])),       sBlue),
            Paragraph(str(int(r["resolved"])),     sGreen),
            Paragraph(f"{r['res_pct']:.0f}%",      sGreen if r["res_pct"] >= 40 else sOrange),
            Paragraph(str(int(r["high_prio"])),    sOrange),
            Paragraph(str(int(r["retest_fail"])), sRed if r["retest_fail"] > 0 else sCenter),
            Paragraph(str(int(r["blocked"])),     sRed if r["blocked"] > 0 else sCenter),
            Paragraph(str(int(r["new_open"])),    sOrange if r["new_open"] > 0 else sCenter),
        ])

    lb_cw = [pw*0.20, pw*0.07, pw*0.07, pw*0.09, pw*0.09, pw*0.07, pw*0.09, pw*0.10, pw*0.09, pw*0.09]
    lb_tbl = Table(lb_rows, colWidths=lb_cw, repeatRows=1)
    lb_tbl.setStyle(base_style())
    story.append(lb_tbl)
    story.append(PageBreak())

    # ════════════════════════════════════════════════════
    # SECTION 4 — STATUS DISTRIBUTION
    # ════════════════════════════════════════════════════
    story.append(Paragraph("4. Status Distribution per Reporter", sSecH))
    story.append(HRFlowable(width=pw, thickness=1.5, color=C_BLUE, spaceAfter=8))

    stat_pivot = (df.groupby(["reporter", "status"]).size()
                  .unstack(fill_value=0)
                  .reindex(index=rep_df["reporter"].tolist(), fill_value=0))
    stat_cols_list = list(stat_pivot.columns)
    st_hdr = [Paragraph("Reporter", sWhite)] + [Paragraph(s[:10], sWhite) for s in stat_cols_list]
    st_rows = [st_hdr]
    for rep_name, row_s in stat_pivot.iterrows():
        cells = [Paragraph(rep_name, sBold)]
        for s in stat_cols_list:
            val = int(row_s.get(s, 0))
            c_hex = STATUS_COLORS.get(s, "#64748b")
            sty = PS(f"sv{s}{rep_name}", fontSize=8, textColor=colors.HexColor(c_hex),
                     fontName="Helvetica-Bold" if val > 0 else "Helvetica",
                     leading=12, alignment=TA_CENTER)
            cells.append(Paragraph(str(val) if val > 0 else "–", sty))
        st_rows.append(cells)

    st_cw = [pw * 0.22] + [(pw * 0.78) / max(len(stat_cols_list), 1)] * len(stat_cols_list)
    st_tbl = Table(st_rows, colWidths=st_cw, repeatRows=1)
    st_tbl.setStyle(base_style())
    story.append(st_tbl)
    story.append(Spacer(1, 0.6 * cm))

    # ════════════════════════════════════════════════════
    # SECTION 5 — PRIORITY DISTRIBUTION
    # ════════════════════════════════════════════════════
    story.append(Paragraph("5. Priority Distribution per Reporter", sSecH))
    story.append(HRFlowable(width=pw, thickness=1.5, color=C_BLUE, spaceAfter=8))

    prio_order_list = ["Highest", "High", "Medium", "Low", "Lowest"]
    prio_pivot = (df.groupby(["reporter", "priority"]).size()
                  .unstack(fill_value=0)
                  .reindex(columns=prio_order_list, fill_value=0)
                  .reindex(index=rep_df["reporter"].tolist(), fill_value=0))
    pr_hdr = [Paragraph("Reporter", sWhite)] + [Paragraph(p, sWhite) for p in prio_order_list] + [Paragraph("Total", sWhite)]
    pr_rows = [pr_hdr]
    for rep_name, row_p in prio_pivot.iterrows():
        cells = [Paragraph(rep_name, sBold)]
        for p in prio_order_list:
            val = int(row_p.get(p, 0))
            c_hex = PRIORITY_COLORS.get(p, "#64748b")
            sty = PS(f"pv{p}{rep_name}", fontSize=8.5, textColor=colors.HexColor(c_hex),
                     fontName="Helvetica-Bold" if val > 0 else "Helvetica",
                     leading=13, alignment=TA_CENTER)
            cells.append(Paragraph(str(val) if val > 0 else "–", sty))
        cells.append(Paragraph(str(int(row_p.sum())), sCB))
        pr_rows.append(cells)

    pr_cw = [pw * 0.28, pw * 0.12, pw * 0.12, pw * 0.12, pw * 0.12, pw * 0.12, pw * 0.12]
    pr_tbl = Table(pr_rows, colWidths=pr_cw, repeatRows=1)
    pr_tbl.setStyle(base_style())
    story.append(pr_tbl)
    story.append(PageBreak())

    # ════════════════════════════════════════════════════
    # SECTION 6 — ISSUE TYPE × REPORTER CROSS-TAB
    # ════════════════════════════════════════════════════
    story.append(Paragraph("6. Issue Type × Reporter Breakdown", sSecH))
    story.append(HRFlowable(width=pw, thickness=1.5, color=C_BLUE, spaceAfter=8))

    known_types = [t for t in ["Bug", "Improvement", "Task", "Epic", "Story", "New Feature", "Sub-task", "Initiative"]
                   if t in df["issue_type"].unique()]
    type_pivot = (df.groupby(["reporter", "issue_type"]).size()
                  .unstack(fill_value=0)
                  .reindex(columns=known_types, fill_value=0)
                  .reindex(index=rep_df["reporter"].tolist(), fill_value=0))
    tp_hdr = [Paragraph("Reporter", sWhite)] + [Paragraph(TYPE_ICONS.get(t, t[:5]), sWhite) for t in known_types] + [Paragraph("Total", sWhite)]
    tp_rows = [tp_hdr]
    for rep_name, row_t in type_pivot.iterrows():
        cells = [Paragraph(rep_name, sBold)]
        for t in known_types:
            val = int(row_t.get(t, 0))
            c_hex = TYPE_COLORS.get(t, "#6366f1")
            sty = PS(f"tv{t}{rep_name}", fontSize=8.5, textColor=colors.HexColor(c_hex),
                     fontName="Helvetica-Bold" if val > 0 else "Helvetica",
                     leading=13, alignment=TA_CENTER)
            cells.append(Paragraph(str(val) if val > 0 else "–", sty))
        cells.append(Paragraph(str(int(row_t.sum())), sCB))
        tp_rows.append(cells)

    n_tc = len(known_types)
    tp_cw = [pw * 0.25] + [(pw * 0.65) / max(n_tc, 1)] * n_tc + [pw * 0.10]
    tp_tbl = Table(tp_rows, colWidths=tp_cw, repeatRows=1)
    tp_tbl.setStyle(base_style())
    story.append(tp_tbl)
    story.append(Spacer(1, 0.6 * cm))

    # ════════════════════════════════════════════════════
    # SECTION 7 — RESOLUTION RATE RANKING
    # ════════════════════════════════════════════════════
    story.append(Paragraph("7. Resolution Rate Ranking", sSecH))
    story.append(HRFlowable(width=pw, thickness=1.5, color=C_BLUE, spaceAfter=8))

    rr_hdr = [
        Paragraph("Rank",         sWhite), Paragraph("Reporter",    sWhite),
        Paragraph("Total",        sWhite), Paragraph("Resolved",    sWhite),
        Paragraph("Resolution %", sWhite), Paragraph("Progress Bar",sWhite),
        Paragraph("Status",       sWhite),
    ]
    rr_rows = [rr_hdr]
    for i, (_, r) in enumerate(rep_df.sort_values("res_pct", ascending=False).reset_index(drop=True).iterrows()):
        pct = r["res_pct"]
        bar_c = "#10b981" if pct >= 60 else ("#eab308" if pct >= 30 else "#ef4444")
        status_txt = "Excellent" if pct >= 60 else ("Good" if pct >= 40 else ("Moderate" if pct >= 20 else "Needs Work"))
        st_col = colors.HexColor("#10b981" if pct >= 60 else ("#b45309" if pct >= 40 else ("#ea580c" if pct >= 20 else "#dc2626")))
        medal = ["1st", "2nd", "3rd"][i] if i < 3 else f"#{i+1}"
        rr_rows.append([
            Paragraph(medal, sCB),
            Paragraph(r["reporter"], sBold),
            Paragraph(str(int(r["total"])),    sCenter),
            Paragraph(str(int(r["resolved"])), sGreen),
            Paragraph(f"{pct:.1f}%", PS(f"rpc{i}", fontSize=10, textColor=colors.HexColor(bar_c), fontName="Helvetica-Bold", leading=13, alignment=TA_CENTER)),
            mini_bar(pct, bar_c, width=100, height=8),
            Paragraph(status_txt, PS(f"rst{i}", fontSize=9, textColor=st_col, fontName="Helvetica-Bold", leading=13, alignment=TA_CENTER)),
        ])

    rr_cw = [pw*0.07, pw*0.24, pw*0.10, pw*0.10, pw*0.13, pw*0.20, pw*0.16]
    rr_tbl = Table(rr_rows, colWidths=rr_cw, repeatRows=1)
    rr_tbl.setStyle(base_style())
    # Gold/silver/bronze row highlights
    rr_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0,1),(6,1), colors.HexColor("#fef9c3")),
        ("BACKGROUND", (0,2),(6,2), colors.HexColor("#f0fdf4")),
        ("BACKGROUND", (0,3),(6,3), colors.HexColor("#fff7ed")),
    ]))
    story.append(rr_tbl)
    story.append(PageBreak())

    # ════════════════════════════════════════════════════
    # SECTION 8 — PER-REPORTER DEEP DIVE
    # ════════════════════════════════════════════════════
    story.append(Paragraph("8. Per-Reporter Deep Dive", sSecH))
    story.append(HRFlowable(width=pw, thickness=1.5, color=C_BLUE, spaceAfter=10))

    for idx, (_, r) in enumerate(rep_df.iterrows()):
        rep_name = r["reporter"]
        rdf_s    = df[df["reporter"] == rep_name]
        badge    = ("Good Resolver" if r["res_pct"] >= 40
                    else ("Has Blocked" if r["blocked"] > 0
                    else ("High Open Rate" if r["open_pct"] > 80 else "Active")))

        hdr_tbl = Table([[
            Paragraph(f"<b>{rep_name}</b>", PS("rh", fontSize=11, textColor=C_WHITE, fontName="Helvetica-Bold", leading=15)),
            Paragraph(f"Total Issues: <b>{int(r['total'])}</b>  |  {badge}",
                      PS("rhs", fontSize=9, textColor=colors.HexColor("#bfdbfe"), fontName="Helvetica", leading=13)),
        ]], colWidths=[pw * 0.40, pw * 0.60])
        hdr_tbl.setStyle(TableStyle([
            ("BACKGROUND",    (0,0), (-1,-1), colors.HexColor("#1e3a8a")),
            ("TOPPADDING",    (0,0), (-1,-1), 8),
            ("BOTTOMPADDING", (0,0), (-1,-1), 8),
            ("LEFTPADDING",   (0,0), (-1,-1), 12),
            ("RIGHTPADDING",  (0,0), (-1,-1), 12),
            ("VALIGN",        (0,0), (-1,-1), "MIDDLE"),
        ]))
        story.append(hdr_tbl)
        story.append(Spacer(1, 0.2 * cm))

        # Stats row
        def mk(label, val, c): return Paragraph(
            f"{label}\n<b>{val}</b>",
            PS(f"sk{label}{rep_name}", fontSize=9, textColor=colors.HexColor(c),
               fontName="Helvetica", leading=14, alignment=TA_CENTER))

        stats = Table([[
            mk("Bugs",          int(r["bugs"]),        "#dc2626"),
            mk("Improvements",  int(r["improv"]),      "#2563eb"),
            mk("Resolved",      f"{int(r['resolved'])} ({r['res_pct']:.0f}%)", "#16a34a"),
            mk("High Priority", int(r["high_prio"]),   "#c2410c"),
            mk("Retest Fail",   int(r["retest_fail"]), "#be185d"),
            mk("Blocked",       int(r["blocked"]),     "#dc2626" if r["blocked"] > 0 else "#94a3b8"),
        ]], colWidths=[pw / 6] * 6)
        stats.setStyle(TableStyle([
            ("BACKGROUND",    (0,0),(-1,-1), colors.HexColor("#f8fafc")),
            ("GRID",          (0,0),(-1,-1), 0.4, C_BORDER),
            ("TOPPADDING",    (0,0),(-1,-1), 8),
            ("BOTTOMPADDING", (0,0),(-1,-1), 8),
            ("ALIGN",         (0,0),(-1,-1), "CENTER"),
            ("VALIGN",        (0,0),(-1,-1), "MIDDLE"),
        ]))
        story.append(stats)
        story.append(Spacer(1, 0.2 * cm))

        # Issue types for this reporter
        tc = rdf_s["issue_type"].value_counts()
        it_r_hdr = [Paragraph("Issue Type", PS("ith", fontSize=8, textColor=C_WHITE, fontName="Helvetica-Bold", leading=11, alignment=TA_CENTER)),
                    Paragraph("Count",       PS("ith2", fontSize=8, textColor=C_WHITE, fontName="Helvetica-Bold", leading=11, alignment=TA_CENTER)),
                    Paragraph("%",           PS("ith3", fontSize=8, textColor=C_WHITE, fontName="Helvetica-Bold", leading=11, alignment=TA_CENTER))]
        it_r_rows = [it_r_hdr]
        for t_name, cnt in tc.items():
            c_hex = TYPE_COLORS.get(t_name, "#6366f1")
            pct_v = round(cnt / len(rdf_s) * 100, 1) if len(rdf_s) else 0
            it_r_rows.append([
                Paragraph(t_name, PS(f"itn{t_name}{rep_name}", fontSize=8, textColor=colors.HexColor(c_hex), fontName="Helvetica-Bold", leading=11)),
                Paragraph(str(cnt),    PS(f"itc{t_name}{rep_name}", fontSize=8, textColor=colors.HexColor(c_hex), fontName="Helvetica-Bold", leading=11, alignment=TA_CENTER)),
                Paragraph(f"{pct_v}%", sSmall),
            ])

        # Status for this reporter
        sc = rdf_s["status"].value_counts()
        st_r_hdr = [Paragraph("Status",  PS("sth",  fontSize=8, textColor=C_WHITE, fontName="Helvetica-Bold", leading=11, alignment=TA_CENTER)),
                    Paragraph("Count",   PS("sth2", fontSize=8, textColor=C_WHITE, fontName="Helvetica-Bold", leading=11, alignment=TA_CENTER)),
                    Paragraph("%",       PS("sth3", fontSize=8, textColor=C_WHITE, fontName="Helvetica-Bold", leading=11, alignment=TA_CENTER))]
        st_r_rows = [st_r_hdr]
        for s_name, cnt in sc.items():
            c_hex = STATUS_COLORS.get(s_name, "#64748b")
            pct_v = round(cnt / len(rdf_s) * 100, 1) if len(rdf_s) else 0
            st_r_rows.append([
                Paragraph(s_name, PS(f"stn{s_name}{rep_name}", fontSize=8, textColor=colors.HexColor(c_hex), fontName="Helvetica-Bold", leading=11)),
                Paragraph(str(cnt),    PS(f"stc{s_name}{rep_name}", fontSize=8, textColor=colors.HexColor(c_hex), fontName="Helvetica-Bold", leading=11, alignment=TA_CENTER)),
                Paragraph(f"{pct_v}%", sSmall),
            ])

        # Pad to equal length
        empty3 = [Paragraph("", sSmall)] * 3
        max_r = max(len(it_r_rows), len(st_r_rows))
        while len(it_r_rows) < max_r: it_r_rows.append(empty3)
        while len(st_r_rows) < max_r: st_r_rows.append(empty3)

        side_rows = [it_r_rows[i] + [Paragraph("", sSmall)] + st_r_rows[i] for i in range(max_r)]
        side_cw = [pw*0.22, pw*0.08, pw*0.08, pw*0.02, pw*0.22, pw*0.08, pw*0.08]
        side_tbl = Table(side_rows, colWidths=side_cw)
        side_tbl.setStyle(TableStyle([
            ("BACKGROUND",    (0,0),(2,0), colors.HexColor("#1e40af")),
            ("BACKGROUND",    (4,0),(6,0), colors.HexColor("#1e40af")),
            ("ROWBACKGROUNDS",(0,1),(2,-1), [C_WHITE, C_LIGHT]),
            ("ROWBACKGROUNDS",(4,1),(6,-1), [C_WHITE, C_LIGHT]),
            ("GRID",          (0,0),(2,-1), 0.4, C_BORDER),
            ("GRID",          (4,0),(6,-1), 0.4, C_BORDER),
            ("TOPPADDING",    (0,0),(-1,-1), 4),
            ("BOTTOMPADDING", (0,0),(-1,-1), 4),
            ("LEFTPADDING",   (0,0),(-1,-1), 5),
            ("RIGHTPADDING",  (0,0),(-1,-1), 5),
            ("VALIGN",        (0,0),(-1,-1), "MIDDLE"),
        ]))
        story.append(side_tbl)
        story.append(Spacer(1, 0.3 * cm))

        if idx < len(rep_df) - 1:
            story.append(HRFlowable(width=pw, thickness=0.5, color=C_BORDER, spaceAfter=10))

    # ════════════════════════════════════════════════════
    # FOOTER PAGE
    # ════════════════════════════════════════════════════
    story.append(PageBreak())
    story.append(Spacer(1, 1 * cm))
    ft = Table([[Paragraph(
        f"<b>Jira Issue Tracker Report</b><br/>"
        f"Project: {project_key}<br/>"
        f"Generated: {fetched_at}<br/>"
        f"Total Issues: {total_all:,} across {n_rep} reporters",
        PS("ft", fontSize=9, textColor=C_SLATE, fontName="Helvetica", leading=14, alignment=TA_CENTER)
    )]], colWidths=[pw])
    ft.setStyle(TableStyle([
        ("BACKGROUND",    (0,0),(-1,-1), colors.HexColor("#f0f4f8")),
        ("GRID",          (0,0),(-1,-1), 0.4, C_BORDER),
        ("TOPPADDING",    (0,0),(-1,-1), 20),
        ("BOTTOMPADDING", (0,0),(-1,-1), 20),
    ]))
    story.append(ft)

    # ── Build ──────────────────────────────────────────
    def on_page(canvas, doc):
        canvas.saveState()
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(C_SLATE)
        canvas.drawString(1.5*cm, 1*cm, f"Jira Issue Tracker Report  |  {fetched_at}")
        canvas.drawRightString(A4[0]-1.5*cm, 1*cm, f"Page {doc.page}")
        canvas.restoreState()

    doc = SimpleDocTemplate(buf, pagesize=A4,
                            leftMargin=1.5*cm, rightMargin=1.5*cm,
                            topMargin=1.5*cm, bottomMargin=1.8*cm)
    doc.build(story, onFirstPage=on_page, onLaterPages=on_page)
    buf.seek(0)
    return buf
