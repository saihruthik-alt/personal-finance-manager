import os
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

def generate_pdf_report(filename, username, month, year, summary, transactions, budgets, spent_dict, savings_goals):
    """
    Generates a professional, modern PDF financial report for the user.
    """
    # Create the document template
    doc = SimpleDocTemplate(
        filename,
        pagesize=letter,
        rightMargin=54,
        leftMargin=54,
        topMargin=54,
        bottomMargin=54
    )
    
    story = []
    styles = getSampleStyleSheet()
    
    # Custom Premium Color Palette
    PRIMARY = colors.HexColor("#1A365D")  # Deep Navy
    SECONDARY = colors.HexColor("#2B6CB0")  # Slate Blue
    ACCENT_GREEN = colors.HexColor("#2F855A")  # Forest Green
    ACCENT_RED = colors.HexColor("#C53030")  # Crimson Red
    BG_LIGHT = colors.HexColor("#F7FAFC")  # Ice White
    TEXT_DARK = colors.HexColor("#2D3748")  # Charcoal
    
    # Custom Paragraph Styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=24,
        textColor=PRIMARY,
        leading=28,
        spaceAfter=6
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=12,
        textColor=SECONDARY,
        leading=16,
        spaceAfter=20
    )
    
    h1_style = ParagraphStyle(
        'H1',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=16,
        textColor=PRIMARY,
        leading=20,
        spaceBefore=15,
        spaceAfter=10,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'Body',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        textColor=TEXT_DARK,
        leading=14
    )
    
    body_bold = ParagraphStyle(
        'BodyBold',
        parent=body_style,
        fontName='Helvetica-Bold'
    )
    
    header_table_style = ParagraphStyle(
        'HeaderTableStyle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=10,
        textColor=colors.white,
        leading=12
    )

    # 1. Header Section
    story.append(Paragraph("Personal Finance Manager", title_style))
    date_str = datetime.now().strftime("%B %d, %Y")
    report_month_name = datetime.strptime(f"{year}-{month}-01", "%Y-%m-%d").strftime("%B %Y")
    story.append(Paragraph(f"Monthly Financial Report for <b>{username}</b> | Statement Period: {report_month_name} | Generated: {date_str}", subtitle_style))
    story.append(Spacer(1, 10))
    
    # 2. Key Metrics Summary Grid (Table)
    story.append(Paragraph("Overview Metrics", h1_style))
    
    net_val = summary["net"]
    net_color = ACCENT_GREEN if net_val >= 0 else ACCENT_RED
    net_label = "Net Savings" if net_val >= 0 else "Net Deficit"
    
    summary_data = [
        [
            Paragraph("<b>Total Income</b>", body_style),
            Paragraph("<b>Total Expenses</b>", body_style),
            Paragraph(f"<b>{net_label}</b>", body_style)
        ],
        [
            Paragraph(f"<font color='{ACCENT_GREEN.hexval()}'>${summary['income']:.2f}</font>", ParagraphStyle('IncStyle', parent=body_bold, fontSize=14)),
            Paragraph(f"<font color='{ACCENT_RED.hexval()}'>${summary['expense']:.2f}</font>", ParagraphStyle('ExpStyle', parent=body_bold, fontSize=14)),
            Paragraph(f"<font color='{net_color.hexval()}'>${net_val:.2f}</font>", ParagraphStyle('NetStyle', parent=body_bold, fontSize=14))
        ]
    ]
    
    summary_table = Table(summary_data, colWidths=[2.3 * inch, 2.3 * inch, 2.3 * inch])
    summary_table.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,-1), BG_LIGHT),
        ('ALIGN', (0,0), (-1,-1), 'CENTER'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('TEXTCOLOR', (0,0), (-1,-1), TEXT_DARK),
        ('PADDING', (0,0), (-1,-1), 12),
        ('BOX', (0,0), (-1,-1), 1, SECONDARY),
        ('INNERGRID', (0,0), (-1,-1), 0.5, colors.lightgrey),
    ]))
    story.append(summary_table)
    story.append(Spacer(1, 20))
    
    # 3. Budget Status Table
    story.append(Paragraph("Budget Performance", h1_style))
    if not budgets:
        story.append(Paragraph("No monthly budgets defined for this period.", body_style))
    else:
        # Table Header
        budget_table_data = [[
            Paragraph("Category", header_table_style),
            Paragraph("Monthly Budget Limit", header_table_style),
            Paragraph("Actual Spending", header_table_style),
            Paragraph("Remaining / Alert", header_table_style)
        ]]
        
        for b in budgets:
            cat = b["category"]
            limit = b["amount"]
            spent = spent_dict.get(cat, 0.0)
            diff = limit - spent
            
            if diff < 0:
                diff_text = f"<font color='{ACCENT_RED.hexval()}'>-${abs(diff):.2f} (Exceeded)</font>"
            elif spent >= 0.85 * limit:
                diff_text = f"<font color='orange'>${diff:.2f} (Warning)</font>"
            else:
                diff_text = f"<font color='{ACCENT_GREEN.hexval()}'>${diff:.2f} (Under)</font>"
                
            budget_table_data.append([
                Paragraph(cat, body_style),
                Paragraph(f"${limit:.2f}", body_style),
                Paragraph(f"${spent:.2f}", body_style),
                Paragraph(diff_text, body_style)
            ])
            
        b_table = Table(budget_table_data, colWidths=[2.0 * inch, 1.6 * inch, 1.6 * inch, 1.8 * inch])
        b_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), PRIMARY),
            ('ALIGN', (0,0), (-1,-1), 'LEFT'),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('PADDING', (0,0), (-1,-1), 8),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, BG_LIGHT]),
            ('BOX', (0,0), (-1,-1), 1, PRIMARY),
            ('INNERGRID', (0,0), (-1,-1), 0.5, colors.lightgrey),
        ]))
        story.append(b_table)
    story.append(Spacer(1, 20))
    
    # 4. Savings Tracker Goals
    story.append(Paragraph("Savings Goals Progression", h1_style))
    if not savings_goals:
        story.append(Paragraph("No savings goals defined.", body_style))
    else:
        savings_table_data = [[
            Paragraph("Goal Name", header_table_style),
            Paragraph("Target Amount", header_table_style),
            Paragraph("Saved Balance", header_table_style),
            Paragraph("Target Date", header_table_style),
            Paragraph("Completion %", header_table_style)
        ]]
        for g in savings_goals:
            pct = (g["current_amount"] / g["target_amount"] * 100) if g["target_amount"] > 0 else 0
            pct = min(100.0, pct)
            savings_table_data.append([
                Paragraph(g["name"], body_style),
                Paragraph(f"${g['target_amount']:.2f}", body_style),
                Paragraph(f"${g['current_amount']:.2f}", body_style),
                Paragraph(g["target_date"], body_style),
                Paragraph(f"<b>{pct:.1f}%</b>", body_style)
            ])
            
        s_table = Table(savings_table_data, colWidths=[1.8 * inch, 1.2 * inch, 1.2 * inch, 1.3 * inch, 1.5 * inch])
        s_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), SECONDARY),
            ('ALIGN', (0,0), (-1,-1), 'LEFT'),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('PADDING', (0,0), (-1,-1), 8),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, BG_LIGHT]),
            ('BOX', (0,0), (-1,-1), 1, SECONDARY),
            ('INNERGRID', (0,0), (-1,-1), 0.5, colors.lightgrey),
        ]))
        story.append(s_table)
    story.append(Spacer(1, 20))
    
    # 5. Transactions Log
    story.append(Paragraph("Monthly Transaction Log", h1_style))
    # Filter transactions matching this month/year
    month_trans = [t for t in transactions if t["date"].startswith(f"{year}-{month}")]
    
    if not month_trans:
        story.append(Paragraph("No transaction records found for this period.", body_style))
    else:
        trans_table_data = [[
            Paragraph("Date", header_table_style),
            Paragraph("Type", header_table_style),
            Paragraph("Category", header_table_style),
            Paragraph("Description", header_table_style),
            Paragraph("Amount", header_table_style)
        ]]
        for t in month_trans:
            amt_color = ACCENT_GREEN if t["type"] == "Income" else ACCENT_RED
            prefix = "+" if t["type"] == "Income" else "-"
            amt_text = f"<font color='{amt_color.hexval()}'>{prefix}${t['amount']:.2f}</font>"
            trans_table_data.append([
                Paragraph(t["date"], body_style),
                Paragraph(t["type"], body_style),
                Paragraph(t["category"], body_style),
                Paragraph(t["description"] or "", body_style),
                Paragraph(amt_text, body_style)
            ])
            
        t_table = Table(trans_table_data, colWidths=[1.1 * inch, 1.0 * inch, 1.3 * inch, 2.3 * inch, 1.3 * inch])
        t_table.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), PRIMARY),
            ('ALIGN', (0,0), (-1,-1), 'LEFT'),
            ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
            ('PADDING', (0,0), (-1,-1), 6),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, BG_LIGHT]),
            ('BOX', (0,0), (-1,-1), 1, PRIMARY),
            ('INNERGRID', (0,0), (-1,-1), 0.5, colors.lightgrey),
        ]))
        story.append(t_table)
        
    # Build the document
    doc.build(story)
