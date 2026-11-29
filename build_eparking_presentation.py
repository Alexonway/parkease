"""
Generate a professional, high-impact 10-slide PowerPoint presentation
for E-Parking Smart System matching Bennett University branding and exact user requirements.
"""

import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE

def create_presentation():
    prs = Presentation()
    prs.slide_width = Inches(10)      # 9,144,000 EMUs (16:9 standard)
    prs.slide_height = Inches(5.625)   # 5,143,500 EMUs

    blank_layout = prs.slide_layouts[6]
    logo_path = os.path.abspath('extracted_assets/ppt/media/image1.png')

    # Palette
    C_NAVY = RGBColor(11, 31, 58)      # #0B1F3A
    C_BLUE = RGBColor(37, 99, 235)     # #2563EB
    C_LIGHT_BLUE = RGBColor(239, 246, 255) # #EFF6FF
    C_MUTED = RGBColor(91, 107, 125)   # #5B6B7D
    C_WHITE = RGBColor(255, 255, 255)
    C_RED = RGBColor(225, 29, 72)      # #E11D48
    C_LIGHT_RED = RGBColor(254, 226, 226) # #FEE2E2
    C_GREEN = RGBColor(16, 185, 129)   # #10B981
    C_LIGHT_GREEN = RGBColor(236, 253, 245)
    C_BORDER = RGBColor(226, 232, 240) # #E2E8F0
    C_CARD_BG = RGBColor(248, 250, 252) # #F8FAFC
    C_DARK_CARD = RGBColor(15, 30, 54) # #0F1E36

    def add_header(slide, slide_num_str):
        # Header white strip
        strip = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(10), Inches(0.5))
        strip.fill.solid()
        strip.fill.fore_color.rgb = C_WHITE
        strip.line.color.rgb = C_BORDER
        strip.line.width = Pt(0.75)

        # Header text
        tf = slide.shapes.add_textbox(Inches(0.5), Inches(0.08), Inches(6.0), Inches(0.35)).text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = "BENNETT UNIVERSITY  |  SCHOOL OF ARTIFICIAL INTELLIGENCE"
        p.font.name = "Calibri"
        p.font.size = Pt(9.5)
        p.font.bold = True
        p.font.color.rgb = C_NAVY

        # Bennett Logo
        if os.path.exists(logo_path):
            slide.shapes.add_picture(logo_path, Inches(8.2), Inches(0.06), width=Inches(1.25))

        # Slide Number Pill
        num_box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(9.0), Inches(0.6), Inches(0.5), Inches(0.3))
        num_box.fill.solid()
        num_box.fill.fore_color.rgb = C_LIGHT_BLUE
        num_box.line.color.rgb = C_BLUE
        num_box.line.width = Pt(1)
        ntf = num_box.text_frame
        ntf.word_wrap = False
        np = ntf.paragraphs[0]
        np.text = slide_num_str
        np.font.name = "Calibri"
        np.font.size = Pt(11)
        np.font.bold = True
        np.font.color.rgb = C_BLUE
        np.alignment = PP_ALIGN.CENTER

    def add_titles(slide, title, subtitle):
        tb = slide.shapes.add_textbox(Inches(0.5), Inches(0.55), Inches(8.3), Inches(0.7))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = title
        p1.font.name = "Calibri"
        p1.font.size = Pt(22)
        p1.font.bold = True
        p1.font.color.rgb = C_NAVY

        p2 = tf.add_paragraph()
        p2.text = subtitle
        p2.font.name = "Calibri"
        p2.font.size = Pt(11.5)
        p2.font.color.rgb = C_MUTED
        p2.space_before = Pt(2)

    def add_footer(slide):
        tb = slide.shapes.add_textbox(Inches(0.5), Inches(5.25), Inches(9.0), Inches(0.3))
        tf = tb.text_frame
        p = tf.paragraphs[0]
        p.text = "E-Parking Smart System  |  MCA (AI) Course: 2026COMP611  |  Aaryan • Deepak • Honey • Aditya  |  Faculty Mentor: Dr. Aditi Bhardwaj"
        p.font.name = "Calibri"
        p.font.size = Pt(8.5)
        p.font.color.rgb = C_MUTED

    # -------------------------------------------------------------
    # SLIDE 1: Introduction of project
    # -------------------------------------------------------------
    s1 = prs.slides.add_slide(blank_layout)
    add_header(s1, "01")
    add_titles(s1, "PROJECT OVERVIEW", "E-Parking Smart System: A DSA-Based Smart Parking and Emergency Management System")

    # Left Box: Team & Academic Identity
    card_l = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(1.35), Inches(4.3), Inches(3.7))
    card_l.fill.solid()
    card_l.fill.fore_color.rgb = C_CARD_BG
    card_l.line.color.rgb = C_BORDER
    card_l.line.width = Pt(1)

    tf_l = card_l.text_frame
    tf_l.word_wrap = True
    p = tf_l.paragraphs[0]
    p.text = "E-PARKING SMART SYSTEM"
    p.font.name = "Calibri"
    p.font.size = Pt(18)
    p.font.bold = True
    p.font.color.rgb = C_BLUE

    p = tf_l.add_paragraph()
    p.text = "Algorithmic Precision for Modern Urban Garages"
    p.font.name = "Calibri"
    p.font.size = Pt(11)
    p.font.color.rgb = C_MUTED
    p.space_before = Pt(3)

    p = tf_l.add_paragraph()
    p.text = "Presented by:"
    p.font.name = "Calibri"
    p.font.size = Pt(12)
    p.font.bold = True
    p.font.color.rgb = C_NAVY
    p.space_before = Pt(14)

    p = tf_l.add_paragraph()
    p.text = "• Aaryan  • Deepak  • Honey  • Aditya"
    p.font.name = "Calibri"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = C_BLUE
    p.space_before = Pt(3)

    p = tf_l.add_paragraph()
    p.text = "Program: Master of Computer Applications - MCA (AI)"
    p.font.name = "Calibri"
    p.font.size = Pt(10.5)
    p.font.color.rgb = C_NAVY
    p.space_before = Pt(8)

    p = tf_l.add_paragraph()
    p.text = "Course: 2026COMP611 (Advanced Data Structures & Algorithms)"
    p.font.name = "Calibri"
    p.font.size = Pt(10.5)
    p.font.color.rgb = C_NAVY
    p.space_before = Pt(3)

    p = tf_l.add_paragraph()
    p.text = "Faculty Mentor: Dr. Aditi Bhardwaj"
    p.font.name = "Calibri"
    p.font.size = Pt(11)
    p.font.bold = True
    p.font.color.rgb = C_GREEN
    p.space_before = Pt(8)

    # Right Box: Core Idea & Architecture
    card_r = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(5.0), Inches(1.35), Inches(4.5), Inches(3.7))
    card_r.fill.solid()
    card_r.fill.fore_color.rgb = C_DARK_CARD
    card_r.line.color.rgb = C_BLUE
    card_r.line.width = Pt(1.5)

    tf_r = card_r.text_frame
    tf_r.word_wrap = True
    p = tf_r.paragraphs[0]
    p.text = "CORE MISSION & SYSTEM DESIGN"
    p.font.name = "Calibri"
    p.font.size = Pt(14)
    p.font.bold = True
    p.font.color.rgb = C_WHITE

    bullets = [
        ("Turn Parking Chaos into Algorithmic Order", "Replaces manual slips and blind cruising with guaranteed mathematical slot allocation."),
        ("Emergency-First Preemption", "Critical medical ambulances and urgent transport vehicles receive priority override over walk-ins."),
        ("Contactless Optical QR Gate Verification", "High-speed camera scanner validates encrypted passes at the gate in under 1.2 seconds."),
        ("Independent Self-Hosted Relational Core", "Built on an autonomous ACID database architecture completely independent of unreliable external cloud APIs.")
    ]

    for title_b, desc_b in bullets:
        p_t = tf_r.add_paragraph()
        p_t.text = f"★ {title_b}"
        p_t.font.name = "Calibri"
        p_t.font.size = Pt(11)
        p_t.font.bold = True
        p_t.font.color.rgb = RGBColor(96, 165, 250) # Light blue
        p_t.space_before = Pt(8)

        p_d = tf_r.add_paragraph()
        p_d.text = desc_b
        p_d.font.name = "Calibri"
        p_d.font.size = Pt(9.5)
        p_d.font.color.rgb = RGBColor(203, 213, 225) # Slate 300
        p_d.space_before = Pt(1)

    add_footer(s1)

    # -------------------------------------------------------------
    # SLIDE 2: Why this topic and what we do
    # -------------------------------------------------------------
    s2 = prs.slides.add_slide(blank_layout)
    add_header(s2, "02")
    add_titles(s2, "Why This Topic & What We Do", "Bridging Real-World Urban Failures with Computational Problem Solving")

    # Left: The Problem (Why This Topic)
    p_box = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(1.35), Inches(4.3), Inches(3.7))
    p_box.fill.solid()
    p_box.fill.fore_color.rgb = C_LIGHT_RED
    p_box.line.color.rgb = C_RED
    p_box.line.width = Pt(1.5)

    tf_p = p_box.text_frame
    tf_p.word_wrap = True
    p = tf_p.paragraphs[0]
    p.text = "THE PROBLEM: WHY THIS TOPIC?"
    p.font.name = "Calibri"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = C_RED

    prob_items = [
        ("Cruising Congestion", "Over 30% of downtown urban traffic is caused purely by drivers circling city blocks hunting for an open spot."),
        ("Emergency Blockages", "Ambulances and critical hospital visitors get stuck in general parking queues, costing precious minutes."),
        ("Manual Double-Bookings", "Paper-based slips and verbal assignments cause frequent bay overlap conflicts and customer frustration."),
        ("Environmental Damage", "Cruising vehicles burn millions of liters of wasted fuel, inflating urban carbon emissions.")
    ]
    for h, b in prob_items:
        p1 = tf_p.add_paragraph()
        p1.text = f"✕ {h}"
        p1.font.name = "Calibri"
        p1.font.size = Pt(11)
        p1.font.bold = True
        p1.font.color.rgb = C_RED
        p1.space_before = Pt(7)

        p2 = tf_p.add_paragraph()
        p2.text = b
        p2.font.name = "Calibri"
        p2.font.size = Pt(9.5)
        p2.font.color.rgb = C_NAVY
        p2.space_before = Pt(1)

    # Right: What We Do (Our Solution)
    s_box = s2.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(5.0), Inches(1.35), Inches(4.5), Inches(3.7))
    s_box.fill.solid()
    s_box.fill.fore_color.rgb = C_LIGHT_BLUE
    s_box.line.color.rgb = C_BLUE
    s_box.line.width = Pt(1.5)

    tf_s = s_box.text_frame
    tf_s.word_wrap = True
    p = tf_s.paragraphs[0]
    p.text = "WHAT WE DO: OUR ALGORITHMIC SOLUTION"
    p.font.name = "Calibri"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = C_BLUE

    sol_items = [
        ("Guaranteed Pre-Reservation", "Drivers inspect visual interactive floor plans and secure a designated stall prior to departure."),
        ("Dynamic Priority Preemption", "Min-Heap priority queue automatically promotes ambulances (Priority 1) over walk-in guests."),
        ("Contactless Optical QR Entry", "Instant barrier gate check-in/out in <1.2 seconds, eliminating entrance queues."),
        ("Zero Cloud Dependency", "Autonomous local database guarantees full barrier operations even during network dropouts.")
    ]
    for h, b in sol_items:
        p1 = tf_s.add_paragraph()
        p1.text = f"✓ {h}"
        p1.font.name = "Calibri"
        p1.font.size = Pt(11)
        p1.font.bold = True
        p1.font.color.rgb = C_BLUE
        p1.space_before = Pt(7)

        p2 = tf_s.add_paragraph()
        p2.text = b
        p2.font.name = "Calibri"
        p2.font.size = Pt(9.5)
        p2.font.color.rgb = C_NAVY
        p2.space_before = Pt(1)

    add_footer(s2)

    # -------------------------------------------------------------
    # SLIDE 3: How we solve the traffic problem
    # -------------------------------------------------------------
    s3 = prs.slides.add_slide(blank_layout)
    add_header(s3, "03")
    add_titles(s3, "How We Solve the Traffic Problem", "Four Strategic Interventions to Eliminate Bottlenecks from Arterial Roads to Parking Bays")

    t_cards = [
        ("1. Zero-Cruising Advance Allocation", 
         "Eliminates on-street cruising entirely.",
         "Instead of hundreds of cars circulating around parking facilities hoping for an open space, drivers are locked into a dedicated bay before departure. Reduces street-level circling by up to 100% around peak commercial hubs.",
         C_LIGHT_BLUE, C_BLUE),
        ("2. Sub-Second Optical Barrier Throughput", 
         "Eliminates entrance queue tailbacks.",
         "Traditional parking gates suffer 45-60s delays from dispensing paper tickets or cash payments, creating long car queues onto main roads. Our QR camera scanner checks drivers in under 1.2s, maintaining fluid traffic flow.",
         C_LIGHT_GREEN, C_GREEN),
        ("3. Concourse Multi-Deck Load Balancing", 
         "Prevents internal garage gridlock.",
         "Our interactive floor map segregates vehicles by floor level (Ground P1 vs Upper P2) and stall type (EV Chargers, Accessible, Standard). Disperses driving traffic across multiple ramps and concourses.",
         C_CARD_BG, C_NAVY),
        ("4. Emergency Corridor Preemption", 
         "Guarantees instant emergency access.",
         "Ambulances and emergency response vehicles never face blocked entrances or occupied hospital stalls. Algorithmic preemption instantly clears and holds barrier-adjacent bays for high-priority arrivals.",
         C_LIGHT_RED, C_RED)
    ]

    coords = [
        (Inches(0.5), Inches(1.35)),
        (Inches(5.0), Inches(1.35)),
        (Inches(0.5), Inches(3.25)),
        (Inches(5.0), Inches(3.25))
    ]

    for (title_c, sub_c, desc_c, bg_c, border_c), (lx, ty) in zip(t_cards, coords):
        card = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, lx, ty, Inches(4.3), Inches(1.75))
        card.fill.solid()
        card.fill.fore_color.rgb = bg_c
        card.line.color.rgb = border_c
        card.line.width = Pt(1.5)

        tf = card.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = title_c
        p1.font.name = "Calibri"
        p1.font.size = Pt(11.5)
        p1.font.bold = True
        p1.font.color.rgb = border_c

        p2 = tf.add_paragraph()
        p2.text = sub_c
        p2.font.name = "Calibri"
        p2.font.size = Pt(9.5)
        p2.font.bold = True
        p2.font.color.rgb = C_NAVY
        p2.space_before = Pt(2)

        p3 = tf.add_paragraph()
        p3.text = desc_c
        p3.font.name = "Calibri"
        p3.font.size = Pt(9)
        p3.font.color.rgb = C_MUTED
        p3.space_before = Pt(3)

    add_footer(s3)

    # -------------------------------------------------------------
    # SLIDE 4: What DSA tool we use and how
    # -------------------------------------------------------------
    s4 = prs.slides.add_slide(blank_layout)
    add_header(s4, "04")
    add_titles(s4, "What DSA Tools We Use & How", "Engineering Theoretical Data Structures Directly into Platform Operations")

    dsa_tools = [
        ("Hash Map (Dictionary)", "O(1)", "Instant Ticket & Bay Lookup",
         "Stores booking references (e.g. PK-7821) and stall IDs as hashed keys. At the barrier gate, lookup takes constant time O(1) without scanning through thousands of database records.", C_BLUE),
        ("Interval Tree", "O(log n)", "Time-Interval Conflict Detection",
         "Each parking stall maintains an Interval Tree of reserved time spans [start_time, end_time]. When a new reservation arrives, overlap detection executes in O(log n), guaranteeing zero double bookings.", C_RED),
        ("Binary Min-Heap", "O(log n)", "Emergency Priority Dispatch",
         "Incoming booking requests are pushed into a Min-Heap keyed on urgency (P1: Ambulance, P2: Urgent Transit, P3: Pre-booked, P4: Walk-in). Peak inspection is O(1) and the most urgent vehicle is popped in O(log n).", C_GREEN),
        ("Trie (Prefix Tree)", "O(L)", "Instant Facility Autocomplete",
         "Indexes cities and parking facility names (Delhi NCR, Greater Noida, Connaught Place). Autocompletion runs in O(L) time where L is the typed string length, totally independent of total database size.", C_NAVY),
        ("Greedy Interval Scheduling", "O(n log n)", "Turnover & Slot Optimization",
         "Orders non-overlapping reservation intervals by earliest completion time. Maximizes daily garage turnover and eliminates dead capacity during peak urban operating hours.", C_MUTED)
    ]

    for idx, (tool_name, compl_badge, role_name, how_used, b_color) in enumerate(dsa_tools):
        top_y = Inches(1.35 + idx * 0.74)
        c = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), top_y, Inches(9.0), Inches(0.68))
        c.fill.solid()
        c.fill.fore_color.rgb = C_CARD_BG
        c.line.color.rgb = C_BORDER
        c.line.width = Pt(1)

        # Left Accent Strip
        strip = s4.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5), top_y, Inches(0.12), Inches(0.68))
        strip.fill.solid()
        strip.fill.fore_color.rgb = b_color
        strip.line.fill.background()

        # Text inside
        tf = c.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = f"{tool_name}   |   Time: {compl_badge}   —   {role_name}"
        p.font.name = "Calibri"
        p.font.size = Pt(11)
        p.font.bold = True
        p.font.color.rgb = b_color

        p2 = tf.add_paragraph()
        p2.text = how_used
        p2.font.name = "Calibri"
        p2.font.size = Pt(9)
        p2.font.color.rgb = C_NAVY
        p2.space_before = Pt(2)

    add_footer(s4)

    # -------------------------------------------------------------
    # SLIDE 5: Tools Time complexity
    # -------------------------------------------------------------
    s5 = prs.slides.add_slide(blank_layout)
    add_header(s5, "05")
    add_titles(s5, "Tools Time Complexity & Benchmarks", "Theoretical Efficiency Comparison: Rigorous DSA vs. Naive Brute Force")

    # Table of Complexity
    rows = 6
    cols = 6
    left = Inches(0.5)
    top = Inches(1.35)
    width = Inches(9.0)
    height = Inches(2.2)

    table_shape = s5.shapes.add_table(rows, cols, left, top, width, height)
    tbl = table_shape.table

    col_widths = [Inches(1.8), Inches(1.4), Inches(1.1), Inches(1.1), Inches(1.8), Inches(1.8)]
    for idx_c, w in enumerate(col_widths):
        tbl.columns[idx_c].width = w

    headers = ["Operational Task", "DSA Tool Used", "Time (Best)", "Time (Worst)", "Brute-Force Cost", "Algorithmic Gain"]
    for c_idx, h_text in enumerate(headers):
        cell = tbl.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_NAVY
        p = cell.text_frame.paragraphs[0]
        p.text = h_text
        p.font.name = "Calibri"
        p.font.size = Pt(9.5)
        p.font.bold = True
        p.font.color.rgb = C_WHITE
        p.alignment = PP_ALIGN.CENTER

    matrix_data = [
        ("Gate Ticket Lookup", "Hash Map", "O(1)", "O(n) hash clash", "O(n) Linear Scan", "Instant O(1) Barrier Open"),
        ("Overlap Conflict Check", "Interval Tree", "O(log n)", "O(log n)", "O(n) Compare All", "14 checks vs 10,000 scans"),
        ("Emergency Dispatch", "Min-Heap", "O(1) peek", "O(log n) pop", "O(n log n) Sort Array", "Zero sorting delay for P1"),
        ("Place Autocomplete", "Trie (Prefix)", "O(L)", "O(L)", "O(n × L) Full Search", "Scales with word length"),
        ("Turnover Maximization", "Greedy Interval", "O(n log n)", "O(n log n)", "O(2^n) Combinatorial", "Polynomial vs Exponential")
    ]

    for r_idx, row_values in enumerate(matrix_data):
        for c_idx, val in enumerate(row_values):
            cell = tbl.cell(r_idx + 1, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = C_WHITE if r_idx % 2 == 0 else C_CARD_BG
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.name = "Calibri"
            p.font.size = Pt(9)
            p.font.color.rgb = C_BLUE if c_idx == 1 else (C_GREEN if c_idx == 5 else C_NAVY)
            if c_idx in [1, 2, 3]:
                p.alignment = PP_ALIGN.CENTER

    # Benchmark takeaway card below table
    b_card = s5.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(3.75), Inches(9.0), Inches(1.35))
    b_card.fill.solid()
    b_card.fill.fore_color.rgb = C_LIGHT_BLUE
    b_card.line.color.rgb = C_BLUE
    b_card.line.width = Pt(1.5)

    tf_b = b_card.text_frame
    tf_b.word_wrap = True
    p = tf_b.paragraphs[0]
    p.text = "EMPIRICAL BENCHMARK ANALYSIS: 10,000 ACTIVE RESERVATIONS"
    p.font.name = "Calibri"
    p.font.size = Pt(11)
    p.font.bold = True
    p.font.color.rgb = C_BLUE

    points = [
        "• Brute-Force Overlap Check: Inspecting 10,000 bookings sequentially takes 10,000 comparisons, causing visible server lag.",
        "• Interval Tree Performance: log₂(10,000) ≈ 13.3 tree traversals. Conflict detection finishes in microseconds.",
        "• Gate Barrier Scaling: Hash Map ticket lookup executes in constant time O(1) regardless of whether the garage holds 10 or 100,000 cars."
    ]
    for pt in points:
        p = tf_b.add_paragraph()
        p.text = pt
        p.font.name = "Calibri"
        p.font.size = Pt(9.5)
        p.font.color.rgb = C_NAVY
        p.space_before = Pt(2)

    add_footer(s5)

    # -------------------------------------------------------------
    # SLIDE 6: How Qr work
    # -------------------------------------------------------------
    s6 = prs.slides.add_slide(blank_layout)
    add_header(s6, "06")
    add_titles(s6, "How QR Code Verification Works", "High-Speed Cryptographic Ticket Generation, Optical Scanning & Gate Barrier Action")

    qr_steps = [
        ("Step 1: Cryptographic Token Generation",
         "When a booking is confirmed, the engine creates an irreversible unique reference code (e.g. PK-7B93E1) paired with an HMAC signature. Bound to driver ID, vehicle license plate, and start/end time window.",
         C_BLUE),
        ("Step 2: High-Density 2D Matrix Encoding",
         "Python qrcode library synthesizes the verification URL into a 2D matrix with Error Correction Level M/H (15-30% redundancy). Allows seamless scanning even if mobile screens are scratched or smudged.",
         C_GREEN),
        ("Step 3: Optical Camera Scanner Acquisition",
         "Admin scanner uses html5-qrcode running locally in the browser via WebAssembly. Streams video feed at 30 FPS, recognizing QR patterns in under 250 milliseconds with zero photo upload overhead.",
         C_NAVY),
        ("Step 4: Atomic Barrier Verification & Action",
         "The scanner triggers an asynchronous AJAX check: validates time validity, records check-in timestamp, triggers physical barrier open signal with audio confirmation, and releases slot upon checkout.",
         C_RED)
    ]

    for idx, (s_title, s_desc, s_color) in enumerate(qr_steps):
        lx = Inches(0.5 + (idx % 2) * 4.6)
        ty = Inches(1.35 + (idx // 2) * 1.85)

        card = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, lx, ty, Inches(4.4), Inches(1.7))
        card.fill.solid()
        card.fill.fore_color.rgb = C_CARD_BG
        card.line.color.rgb = s_color
        card.line.width = Pt(1.5)

        # Top pill badge
        pill = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, lx + Inches(0.2), ty + Inches(0.12), Inches(1.8), Inches(0.28))
        pill.fill.solid()
        pill.fill.fore_color.rgb = s_color
        pill.line.fill.background()
        pp = pill.text_frame.paragraphs[0]
        pp.text = f"PHASE 0{idx+1}"
        pp.font.name = "Calibri"
        pp.font.size = Pt(8.5)
        pp.font.bold = True
        pp.font.color.rgb = C_WHITE
        pp.alignment = PP_ALIGN.CENTER

        tf = card.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = "" # spacing

        p2 = tf.add_paragraph()
        p2.text = s_title
        p2.font.name = "Calibri"
        p2.font.size = Pt(11)
        p2.font.bold = True
        p2.font.color.rgb = s_color
        p2.space_before = Pt(4)

        p3 = tf.add_paragraph()
        p3.text = s_desc
        p3.font.name = "Calibri"
        p3.font.size = Pt(9)
        p3.font.color.rgb = C_NAVY
        p3.space_before = Pt(3)

    add_footer(s6)

    # -------------------------------------------------------------
    # SLIDE 7: How we create our own database and why not reliable on other Database
    # -------------------------------------------------------------
    s7 = prs.slides.add_slide(blank_layout)
    add_header(s7, "07")
    add_titles(s7, "Our Custom Database vs. External Cloud DBs", "Why We Built an Autonomous Relational Engine Instead of Relying on Third-Party Services")

    # Left: Why Not External DBs (Firebase/Airtable/Supabase)
    box_l = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(1.35), Inches(4.3), Inches(3.7))
    box_l.fill.solid()
    box_l.fill.fore_color.rgb = C_LIGHT_RED
    box_l.line.color.rgb = C_RED
    box_l.line.width = Pt(1.5)

    tf_l = box_l.text_frame
    tf_l.word_wrap = True
    p = tf_l.paragraphs[0]
    p.text = "WHY NOT RELY ON EXTERNAL CLOUD DBS?"
    p.font.name = "Calibri"
    p.font.size = Pt(12)
    p.font.bold = True
    p.font.color.rgb = C_RED

    p_pts = [
        ("Network Latency & Gate Stalls", "External API roundtrips take 300-800ms. If the facility internet hiccups, gate barriers freeze completely, causing road queues."),
        ("No Pessimistic Row Locking", "Cloud NoSQL engines lack ACID select_for_update() row locking, allowing race-condition double bookings during traffic surges."),
        ("Vendor Lock-in & Read/Write Quotas", "Third-party SaaS services enforce strict request paywalls and rate-limits, risking unexpected shut-offs during high volume."),
        ("Data Sovereignty & Privacy", "Exposing vehicle license plates, driver mobile numbers, and parking tariffs to third-party cloud hosts violates data privacy standards.")
    ]
    for h, b in p_pts:
        p1 = tf_l.add_paragraph()
        p1.text = f"✕ {h}"
        p1.font.name = "Calibri"
        p1.font.size = Pt(10.5)
        p1.font.bold = True
        p1.font.color.rgb = C_RED
        p1.space_before = Pt(6)

        p2 = tf_l.add_paragraph()
        p2.text = b
        p2.font.name = "Calibri"
        p2.font.size = Pt(8.8)
        p2.font.color.rgb = C_NAVY
        p2.space_before = Pt(1)

    # Right: How We Created Our Own Database
    box_r = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(5.0), Inches(1.35), Inches(4.5), Inches(3.7))
    box_r.fill.solid()
    box_r.fill.fore_color.rgb = C_LIGHT_GREEN
    box_r.line.color.rgb = C_GREEN
    box_r.line.width = Pt(1.5)

    tf_r = box_r.text_frame
    tf_r.word_wrap = True
    p = tf_r.paragraphs[0]
    p.text = "HOW WE CREATED OUR OWN DATABASE"
    p.font.name = "Calibri"
    p.font.size = Pt(12)
    p.font.bold = True
    p.font.color.rgb = C_GREEN

    s_pts = [
        ("Strict Relational ACID Architecture", "Built on Django ORM with native Foreign Keys, Unique Indexes, and cascading deletes across Facilities, Floors, Slots, and Payments."),
        ("Zero-Dependency SQL Portability", "Auto-synchronizes complete schema and records into standalone SQL scripts (parkease_facilities_export.sql & MySQL) for instant 1-click deployment."),
        ("Sub-Millisecond Local Execution", "Direct in-process query execution takes <2ms, ensuring instantaneous gate barrier verification without external network dependency."),
        ("100% Offline Operational Resilience", "The entire parking facility operates seamlessly even during total city internet blackouts — gates scan, verify, and log locally.")
    ]
    for h, b in s_pts:
        p1 = tf_r.add_paragraph()
        p1.text = f"✓ {h}"
        p1.font.name = "Calibri"
        p1.font.size = Pt(10.5)
        p1.font.bold = True
        p1.font.color.rgb = C_GREEN
        p1.space_before = Pt(6)

        p2 = tf_r.add_paragraph()
        p2.text = b
        p2.font.name = "Calibri"
        p2.font.size = Pt(8.8)
        p2.font.color.rgb = C_NAVY
        p2.space_before = Pt(1)

    add_footer(s7)

    # -------------------------------------------------------------
    # SLIDE 8: How our database work
    # -------------------------------------------------------------
    s8 = prs.slides.add_slide(blank_layout)
    add_header(s8, "08")
    add_titles(s8, "How Our Database Works", "Entity Relationships, Pessimistic Concurrency Locking & Automated State Machines")

    db_cards = [
        ("1. Relational Schema Hierarchy",
         "Strict Cascading Entity Models",
         "• ParkingFacility (Root): Location, address, GPS coords, pricing tariffs (₹50/hr), and operational states.\n• ParkingFloor (Decks): Multi-floor garage layers (Ground P1, Upper P2, Basement).\n• ParkingSlot (Bays): Individual stalls classified by type (Standard, EV Supercharger, Handicap).\n• Booking & Payment: Driver details, plate number, time intervals, transaction records.",
         C_BLUE),
        ("2. Pessimistic Row-Level Locking",
         "Preventing Race Conditions",
         "• When concurrent drivers attempt to reserve the exact same stall at the same second, Django ORM executes ParkingSlot.objects.select_for_update().\n• Operates within an atomic block (transaction.atomic()), temporarily locking the selected database row.\n• The first transaction confirms and updates the state; the competing user is gracefully notified that the bay is reserved.",
         C_RED),
        ("3. Automated State Machine & Sync",
         "Lifecycle Transition Control",
         "• State progression: Available → Reserved (checkout) → Occupied (optical QR check-in) → Completed (QR check-out) → Available (auto-freed).\n• Real-Time SQL Serialization: Any modification in the admin console or registration view automatically triggers sync_facilities_to_sql(), updating offline SQL export files in real time.",
         C_GREEN)
    ]

    for idx, (c_h, c_sub, c_body, c_col) in enumerate(db_cards):
        top_y = Inches(1.35 + idx * 1.25)
        card = s8.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), top_y, Inches(9.0), Inches(1.15))
        card.fill.solid()
        card.fill.fore_color.rgb = C_CARD_BG
        card.line.color.rgb = c_col
        card.line.width = Pt(1.5)

        tf = card.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = f"{c_h}  —  {c_sub}"
        p1.font.name = "Calibri"
        p1.font.size = Pt(11)
        p1.font.bold = True
        p1.font.color.rgb = c_col

        p2 = tf.add_paragraph()
        p2.text = c_body
        p2.font.name = "Calibri"
        p2.font.size = Pt(8.5)
        p2.font.color.rgb = C_NAVY
        p2.space_before = Pt(2)

    add_footer(s8)

    # -------------------------------------------------------------
    # SLIDE 9: What kind of data we create or use
    # -------------------------------------------------------------
    s9 = prs.slides.add_slide(blank_layout)
    add_header(s9, "09")
    add_titles(s9, "What Kind of Data We Create or Use", "Structured Taxonomy of System State, Telemetry, and Operational Data")

    data_quads = [
        ("1. Facility & Spatial Data",
         "Static & dynamic parking environment metadata:",
         [
             "• Facility Name & URL Slug: e.g. 'Bennett University Ground Parking', 'bennett-university'",
             "• Geolocation: Address, postal code, city/region (Greater Noida UP, Delhi NCR), GPS coordinates",
             "• Tariffs: Hourly rate (₹50) and daily maximum cap (₹300) in Indian Rupees (₹)",
             "• Bay Attributes: Stall ID (A-01, EV-01), floor level, EV charger wattage (60kW CCS2, 22kW Type-2), handicap access"
         ], C_BLUE),
        ("2. Booking & Temporal Data",
         "Reservation lifecycles and interval schedules:",
         [
             "• Unique Reference Pass: Cryptographic identifier (e.g. 'PK-98FA12')",
             "• Time Intervals: Start datetime, end datetime, reserved duration in hours",
             "• Vehicle Identification: Plate number (e.g. DL-03-AQ-9999), vehicle model and category (Car, SUV, EV, Bike)",
             "• Booking States: Confirmed, Checked-In, Completed, Cancelled"
         ], C_GREEN),
        ("3. Financial & Audit Telemetry",
         "Transaction accounting and revenue auditing:",
         [
             "• Tariff Calculation: Base parking rate × hours reserved",
             "• Platform & Taxes: Platform service fee (₹1.50) + 18% GST tax breakdown",
             "• Transaction ID: Unique payment identifier (e.g. 'TXN_4892A1')",
             "• Refund Logs: Automated refund entries and slot release logs on cancellations"
         ], C_RED),
        ("4. Gate Security & Media Data",
         "Optical barrier telemetry and visual assets:",
         [
             "• Cryptographic QR Payloads: Encrypted Base64 string representations of verification passes",
             "• Gate Timestamps: checked_in_at timestamp, checked_out_at timestamp, gate barrier operator ID",
             "• Audio Feedback Events: High-pitched success tone (gate open), low error buzz (invalid/expired pass)",
             "• Visual Media: Uploaded facility cover photos, bay thumbnail maps"
         ], C_NAVY)
    ]

    for idx, (q_title, q_sub, q_bullets, q_col) in enumerate(data_quads):
        lx = Inches(0.5 + (idx % 2) * 4.6)
        ty = Inches(1.35 + (idx // 2) * 1.85)

        card = s9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, lx, ty, Inches(4.4), Inches(1.72))
        card.fill.solid()
        card.fill.fore_color.rgb = C_CARD_BG
        card.line.color.rgb = q_col
        card.line.width = Pt(1.5)

        tf = card.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = q_title
        p1.font.name = "Calibri"
        p1.font.size = Pt(11)
        p1.font.bold = True
        p1.font.color.rgb = q_col

        p2 = tf.add_paragraph()
        p2.text = q_sub
        p2.font.name = "Calibri"
        p2.font.size = Pt(8.5)
        p2.font.bold = True
        p2.font.color.rgb = C_NAVY
        p2.space_before = Pt(2)

        for b_item in q_bullets:
            p_b = tf.add_paragraph()
            p_b.text = b_item
            p_b.font.name = "Calibri"
            p_b.font.size = Pt(8)
            p_b.font.color.rgb = C_MUTED
            p_b.space_before = Pt(1.5)

    add_footer(s9)

    # -------------------------------------------------------------
    # SLIDE 10: future scope and thank u
    # -------------------------------------------------------------
    s10 = prs.slides.add_slide(blank_layout)
    add_header(s10, "10")
    add_titles(s10, "Future Scope & Conclusion", "Engineering Roadmap, Academic Acknowledgments & Technical Discussion")

    # Left: Future Scope (Roadmap)
    f_box = s10.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(1.35), Inches(4.3), Inches(3.7))
    f_box.fill.solid()
    f_box.fill.fore_color.rgb = C_CARD_BG
    f_box.line.color.rgb = C_BLUE
    f_box.line.width = Pt(1.5)

    tf_f = f_box.text_frame
    tf_f.word_wrap = True
    p = tf_f.paragraphs[0]
    p.text = "FUTURE TECHNOLOGICAL ROADMAP"
    p.font.name = "Calibri"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = C_BLUE

    scope_items = [
        ("ANPR Computer Vision", "Automatic Number Plate Recognition cameras for 100% hands-free drive-through barrier entry without scanning mobile screens."),
        ("IoT Ultrasonic Bay Sensors", "Low-power LoRaWAN sensors mounted above each stall, streaming sub-second physical occupancy to the database."),
        ("AI Predictive Surge Pricing", "Machine learning demand-forecasting models adjusting hourly parking tariffs based on city traffic and local events."),
        ("Smart EV Grid Integration", "Automated kilowatt-hour energy metering integrated into the driver's parking invoice.")
    ]
    for h, b in scope_items:
        p1 = tf_f.add_paragraph()
        p1.text = f"★ {h}"
        p1.font.name = "Calibri"
        p1.font.size = Pt(10.5)
        p1.font.bold = True
        p1.font.color.rgb = C_BLUE
        p1.space_before = Pt(6)

        p2 = tf_f.add_paragraph()
        p2.text = b
        p2.font.name = "Calibri"
        p2.font.size = Pt(8.8)
        p2.font.color.rgb = C_NAVY
        p2.space_before = Pt(1)

    # Right: Thank You & Academic Credits
    t_box = s10.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(5.0), Inches(1.35), Inches(4.5), Inches(3.7))
    t_box.fill.solid()
    t_box.fill.fore_color.rgb = C_DARK_CARD
    t_box.line.color.rgb = C_GREEN
    t_box.line.width = Pt(1.5)

    tf_t = t_box.text_frame
    tf_t.word_wrap = True
    p = tf_t.paragraphs[0]
    p.text = "THANK YOU!"
    p.font.name = "Calibri"
    p.font.size = Pt(24)
    p.font.bold = True
    p.font.color.rgb = C_WHITE
    p.alignment = PP_ALIGN.CENTER

    p = tf_t.add_paragraph()
    p.text = "E-PARKING SMART SYSTEM"
    p.font.name = "Calibri"
    p.font.size = Pt(13)
    p.font.bold = True
    p.font.color.rgb = RGBColor(96, 165, 250)
    p.alignment = PP_ALIGN.CENTER
    p.space_before = Pt(4)

    p = tf_t.add_paragraph()
    p.text = "Advanced Data Structures & Algorithms (2026COMP611)"
    p.font.name = "Calibri"
    p.font.size = Pt(10)
    p.font.color.rgb = RGBColor(203, 213, 225)
    p.alignment = PP_ALIGN.CENTER
    p.space_before = Pt(2)

    # Divider line
    p = tf_t.add_paragraph()
    p.text = "────────────────────────────"
    p.font.name = "Calibri"
    p.font.size = Pt(9)
    p.font.color.rgb = C_MUTED
    p.alignment = PP_ALIGN.CENTER
    p.space_before = Pt(6)

    p = tf_t.add_paragraph()
    p.text = "Project Team Members:"
    p.font.name = "Calibri"
    p.font.size = Pt(11)
    p.font.bold = True
    p.font.color.rgb = C_WHITE
    p.alignment = PP_ALIGN.CENTER
    p.space_before = Pt(6)

    p = tf_t.add_paragraph()
    p.text = "Aaryan  •  Deepak  •  Honey  •  Aditya"
    p.font.name = "Calibri"
    p.font.size = Pt(12)
    p.font.bold = True
    p.font.color.rgb = RGBColor(96, 165, 250)
    p.alignment = PP_ALIGN.CENTER
    p.space_before = Pt(3)

    p = tf_t.add_paragraph()
    p.text = "Faculty Mentor: Dr. Aditi Bhardwaj"
    p.font.name = "Calibri"
    p.font.size = Pt(11)
    p.font.bold = True
    p.font.color.rgb = C_GREEN
    p.alignment = PP_ALIGN.CENTER
    p.space_before = Pt(8)

    p = tf_t.add_paragraph()
    p.text = "School of Artificial Intelligence | Bennett University"
    p.font.name = "Calibri"
    p.font.size = Pt(10)
    p.font.color.rgb = RGBColor(203, 213, 225)
    p.alignment = PP_ALIGN.CENTER
    p.space_before = Pt(3)

    p = tf_t.add_paragraph()
    p.text = "Questions & Technical Discussion"
    p.font.name = "Calibri"
    p.font.size = Pt(12)
    p.font.bold = True
    p.font.color.rgb = C_WHITE
    p.alignment = PP_ALIGN.CENTER
    p.space_before = Pt(12)

    add_footer(s10)

    output_path = "E_Parking_Smart_System_10Slide_Presentation.pptx"
    prs.save(output_path)
    print(f"Presentation successfully created: {os.path.abspath(output_path)}")

if __name__ == "__main__":
    create_presentation()
