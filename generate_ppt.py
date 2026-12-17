from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

# KLE Technological University Reference Theme Colors
WHITE = RGBColor(255, 255, 255)
BLACK = RGBColor(0, 0, 0)
RED_TITLE = RGBColor(192, 0, 0)       # #C00000
NAVY_HEAD = RGBColor(0, 32, 96)       # #002060
BLUE_TBL = RGBColor(68, 114, 196)     # #4472C4
ROW_ALT1 = RGBColor(217, 225, 242)    # #D9E1F2
ROW_ALT2 = RGBColor(233, 237, 244)    # #E9EDF4
BOX_FILL = RGBColor(222, 235, 247)    # #DEebf7
BOX_BORDER = RGBColor(47, 85, 151)    # #2F5597
MUTED = RGBColor(89, 89, 89)          # #595959


def set_white_bg(slide):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = WHITE


def add_content_chrome(slide, slide_num, total_slides, section_title):
    set_white_bg(slide)
    # Top-left project title in red
    tb_proj = slide.shapes.add_textbox(Inches(0.35), Inches(0.22), Inches(8.0), Inches(0.55))
    tf_p = tb_proj.text_frame
    tf_p.word_wrap = True
    p = tf_p.paragraphs[0]
    p.text = "GPU-Accelerated Named Entity Recognition Using Parallel Transformer Processing"
    p.font.size = Pt(12.5)
    p.font.bold = True
    p.font.color.rgb = RED_TITLE

    # Top-right university label
    tb_uni = slide.shapes.add_textbox(Inches(8.5), Inches(0.18), Inches(4.5), Inches(0.6))
    tf_u = tb_uni.text_frame
    tf_u.word_wrap = True
    pu = tf_u.paragraphs[0]
    pu.text = "KLE Technological University"
    pu.font.size = Pt(13)
    pu.font.bold = True
    pu.font.color.rgb = BLACK
    pu.alignment = PP_ALIGN.RIGHT
    pu2 = tf_u.add_paragraph()
    pu2.text = "School of Computer Science & AI Engineering"
    pu2.font.size = Pt(9.5)
    pu2.font.color.rgb = RED_TITLE
    pu2.alignment = PP_ALIGN.RIGHT

    # Red horizontal divider line
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0.88), Inches(13.333), Inches(0.02))
    line.fill.solid()
    line.fill.fore_color.rgb = RED_TITLE
    line.line.fill.background()

    # Centered Navy Section Title
    tb_sec = slide.shapes.add_textbox(Inches(0.5), Inches(1.02), Inches(12.333), Inches(0.6))
    tf_s = tb_sec.text_frame
    ps = tf_s.paragraphs[0]
    ps.text = section_title
    ps.font.size = Pt(24)
    ps.font.bold = True
    ps.font.color.rgb = NAVY_HEAD
    ps.alignment = PP_ALIGN.CENTER

    # Slide number bottom right
    tb_num = slide.shapes.add_textbox(Inches(12.1), Inches(7.05), Inches(1.0), Inches(0.35))
    pn = tb_num.text_frame.paragraphs[0]
    pn.text = f"{slide_num}/{total_slides}"
    pn.font.size = Pt(12)
    pn.font.color.rgb = BLACK
    pn.alignment = PP_ALIGN.RIGHT


def add_bullets(slide, left, top, width, height, items, font_size=15):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = f"•  {item}"
        p.font.size = Pt(font_size)
        p.font.color.rgb = BLACK
        p.space_after = Pt(10)


def style_table(table, headers, rows, font_size=11.5):
    for c_idx, h in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = BLUE_TBL
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.size = Pt(font_size)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.alignment = PP_ALIGN.LEFT

    for r_idx, row in enumerate(rows, start=1):
        bg = ROW_ALT1 if r_idx % 2 == 1 else ROW_ALT2
        for c_idx, val in enumerate(row):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.size = Pt(font_size - 0.5)
            p.font.color.rgb = BLACK
            p.alignment = PP_ALIGN.LEFT


def build_presentation(output_path="GPU_Accelerated_NER_Presentation.pptx"):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    TOTAL = 18

    # ---------------------------------------------------------
    # Slide 1: Title Slide (KLE Tech Style)
    # ---------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    set_white_bg(s1)

    tb_u = s1.shapes.add_textbox(Inches(1.0), Inches(0.25), Inches(11.333), Inches(0.95))
    tf_u = tb_u.text_frame
    p1 = tf_u.paragraphs[0]
    p1.text = "KLE Technological University"
    p1.font.size = Pt(24)
    p1.font.bold = True
    p1.font.color.rgb = BLACK
    p1.alignment = PP_ALIGN.CENTER

    p2 = tf_u.add_paragraph()
    p2.text = "School of Computer Science and Artificial Intelligence Engineering"
    p2.font.size = Pt(15)
    p2.font.bold = True
    p2.font.color.rgb = RED_TITLE
    p2.alignment = PP_ALIGN.CENTER

    line1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(1.25), Inches(13.333), Inches(0.02))
    line1.fill.solid()
    line1.fill.fore_color.rgb = RED_TITLE
    line1.line.fill.background()

    tb_t = s1.shapes.add_textbox(Inches(0.8), Inches(1.55), Inches(11.733), Inches(1.3))
    tf_t = tb_t.text_frame
    tf_t.word_wrap = True
    pt = tf_t.paragraphs[0]
    pt.text = "GPU-Accelerated Named Entity Recognition\nUsing Parallel Transformer Processing"
    pt.font.size = Pt(30)
    pt.font.bold = True
    pt.font.color.rgb = RED_TITLE
    pt.alignment = PP_ALIGN.CENTER

    tb_pb = s1.shapes.add_textbox(Inches(4.0), Inches(3.05), Inches(5.333), Inches(0.4))
    ppb = tb_pb.text_frame.paragraphs[0]
    ppb.text = "Presented By:"
    ppb.font.size = Pt(16)
    ppb.font.color.rgb = BLACK
    ppb.alignment = PP_ALIGN.CENTER

    tbl_s1 = s1.shapes.add_table(2, 4, Inches(2.5), Inches(3.55), Inches(8.333), Inches(0.95)).table
    style_table(
        tbl_s1,
        ["Sl. No", "USN", "Roll No", "Name"],
        [["1", "01FE24BCI069", "139", "VINAY V HIREMATH"]],
        font_size=13,
    )

    tb_div = s1.shapes.add_textbox(Inches(3.5), Inches(4.75), Inches(6.333), Inches(1.5))
    tf_d = tb_div.text_frame
    pd1 = tf_d.paragraphs[0]
    pd1.text = "Division: A"
    pd1.font.size = Pt(16)
    pd1.font.bold = True
    pd1.font.color.rgb = BLACK
    pd1.alignment = PP_ALIGN.CENTER
    pd1.space_after = Pt(14)

    pd2 = tf_d.add_paragraph()
    pd2.text = "Under the guidance of :"
    pd2.font.size = Pt(16)
    pd2.font.color.rgb = BLACK
    pd2.alignment = PP_ALIGN.CENTER

    pd3 = tf_d.add_paragraph()
    pd3.text = "Shrushti Gani Madam"
    pd3.font.size = Pt(19)
    pd3.font.bold = True
    pd3.font.color.rgb = BLACK
    pd3.alignment = PP_ALIGN.CENTER

    tb_n1 = s1.shapes.add_textbox(Inches(12.1), Inches(7.05), Inches(1.0), Inches(0.35))
    pn1 = tb_n1.text_frame.paragraphs[0]
    pn1.text = f"1/{TOTAL}"
    pn1.font.size = Pt(12)
    pn1.alignment = PP_ALIGN.RIGHT

    # ---------------------------------------------------------
    # Slide 2: Structure of the Presentation
    # ---------------------------------------------------------
    s2 = prs.slides.add_slide(blank)
    add_content_chrome(s2, 2, TOTAL, "Structure of the Presentation")

    left_items = [
        "1.  Introduction",
        "2.  Project Area Brief",
        "3.  Literature Survey",
        "4.  Problem Statement",
        "5.  Objectives",
        "6.  Proposed Architecture",
    ]
    right_items = [
        "7.   Algorithm Breakdown",
        "8.   Algorithm Details & GPU Optimizations",
        "9.   Results",
        "10. Comparison with Baselines",
        "11. Conclusion and Future Work",
        "12. References",
    ]
    for idx, items in enumerate([left_items, right_items]):
        tb = s2.shapes.add_textbox(Inches(1.4 + idx * 5.8), Inches(2.0), Inches(5.2), Inches(4.5))
        tf = tb.text_frame
        for i, it in enumerate(items):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            p.text = it
            p.font.size = Pt(18)
            p.font.color.rgb = BLACK
            p.space_after = Pt(16)

    # ---------------------------------------------------------
    # Slide 3: Introduction
    # ---------------------------------------------------------
    s3 = prs.slides.add_slide(blank)
    add_content_chrome(s3, 3, TOTAL, "Introduction")
    add_bullets(s3, 0.7, 1.85, 11.9, 4.8, [
        "Named Entity Recognition (NER) is a core NLP task that identifies and labels important names in text such as Person (PER), Organization (ORG), Location (LOC), and Miscellaneous (MISC).",
        "Traditional sequence models like BiLSTM read sentences one word at a time from left to right, which prevents full use of GPU parallel processing.",
        "Transformer encoders process all words in a sentence simultaneously using matrix multiplications, making them ideal for GPU acceleration.",
        "The proposed system combines a Parallel Transformer Encoder with Length-Sorted Smart Batching and FP16 Mixed Precision on an NVIDIA RTX 3050 GPU.",
        "The project is implemented in PyTorch + CUDA and benchmarked against both CPU execution and a sequential BiLSTM baseline.",
    ], font_size=16)

    # ---------------------------------------------------------
    # Slide 4: Project Area Brief
    # ---------------------------------------------------------
    s4 = prs.slides.add_slide(blank)
    add_content_chrome(s4, 4, TOTAL, "Project Area Brief: Named Entity Recognition")
    add_bullets(s4, 0.6, 1.85, 6.2, 4.8, [
        "Token: A single word or symbol in a sentence.",
        "BIO Tagging: Labels each word as B- (Beginning of entity), I- (Inside entity), or O (Outside / normal word).",
        "Sequential vs. Parallel: BiLSTM waits for each previous word; Transformer processes all words together in one pass.",
        "Why GPU matters: GPUs have thousands of cores that multiply matrices simultaneously, giving massive speedups.",
    ], font_size=15)

    # Right diagram
    diag_steps = [
        ("Input Sentence", "Dr. Elena Rostova works at NVIDIA"),
        ("Parallel Transformer (GPU)", "Processes all words simultaneously"),
        ("BIO Tag Output", "B-PER  I-PER  I-PER  O  O  B-ORG"),
    ]
    for i, (t, d) in enumerate(diag_steps):
        box = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(7.3), Inches(1.9 + i * 1.6), Inches(5.3), Inches(1.15))
        box.fill.solid()
        box.fill.fore_color.rgb = BOX_FILL
        box.line.color.rgb = BOX_BORDER
        tf = box.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = t
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = NAVY_HEAD
        p.alignment = PP_ALIGN.CENTER
        p2 = tf.add_paragraph()
        p2.text = d
        p2.font.size = Pt(12.5)
        p2.font.color.rgb = BLACK
        p2.alignment = PP_ALIGN.CENTER

    # ---------------------------------------------------------
    # Slide 5: Literature Survey (Papers 1 & 2)
    # ---------------------------------------------------------
    s5 = prs.slides.add_slide(blank)
    add_content_chrome(s5, 5, TOTAL, "Literature Survey")
    tbl5 = s5.shapes.add_table(3, 6, Inches(0.45), Inches(1.8), Inches(12.4), Inches(4.5)).table
    style_table(
        tbl5,
        ["Paper Title", "Authors and Year", "Issues", "Objective", "Methodology", "Results"],
        [
            [
                "1. TENER: Adapting Transformer Encoder for NER",
                "Hang Yan et al., 2019 (arXiv:1911.04474)",
                "Standard Transformers lose word direction and distance awareness",
                "Adapt Transformer encoder for sharp entity boundary detection",
                "Direction-aware and distance-aware relative positional attention",
                "Outperformed BiLSTM-CRF while keeping full GPU parallelism",
            ],
            [
                "2. Parallel Instance Query Network for NER (PIQN)",
                "Yongliang Shen et al., 2022 (arXiv:2203.10545)",
                "Older MRC/span models run separate passes per entity type",
                "Extract all flat and nested entities in a single parallel pass",
                "Global learnable parallel instance queries + Linear Assignment",
                "State-of-the-art F1 with much faster parallel inference",
            ],
        ],
        font_size=12,
    )

    # ---------------------------------------------------------
    # Slide 6: Literature Survey (Paper 3)
    # ---------------------------------------------------------
    s6 = prs.slides.add_slide(blank)
    add_content_chrome(s6, 6, TOTAL, "Literature Survey (continued)")
    tbl6 = s6.shapes.add_table(2, 6, Inches(0.45), Inches(1.8), Inches(12.4), Inches(2.8)).table
    style_table(
        tbl6,
        ["Paper Title", "Authors and Year", "Issues", "Objective", "Methodology", "Results"],
        [
            [
                "3. PaDeLLM-NER: Parallel Decoding in LLMs for NER",
                "Jinghui Lu et al., 2024 (arXiv:2402.04838)",
                "Autoregressive token-by-token decoding is slow on GPUs",
                "Eliminate sequential decoding latency for NER",
                "Simultaneous parallel decoding of all entity mentions",
                "Achieved 1.76x to 10.22x GPU inference speedup",
            ],
        ],
        font_size=12,
    )
    add_bullets(s6, 0.5, 4.9, 12.3, 1.8, [
        "How these papers guided our project: We combined TENER's relative distance bias, PIQN's single-pass parallel tagging, and PaDeLLM-NER's non-autoregressive parallel decoding with GPU FP16 + Smart Batching.",
    ], font_size=14.5)

    # ---------------------------------------------------------
    # Slide 7: Problem Statement
    # ---------------------------------------------------------
    s7 = prs.slides.add_slide(blank)
    add_content_chrome(s7, 7, TOTAL, "Problem Statement")

    tb_ps = s7.shapes.add_textbox(Inches(0.9), Inches(2.1), Inches(11.5), Inches(2.2))
    tf_ps = tb_ps.text_frame
    tf_ps.word_wrap = True
    pps = tf_ps.paragraphs[0]
    pps.text = (
        "To design and implement a GPU-accelerated Named Entity Recognition system using "
        "Parallel Transformer processing that eliminates sequential token-by-token bottlenecks, "
        "minimizes padding waste through length-sorted Smart Batching, and maximizes GPU "
        "throughput using FP16 Mixed Precision."
    )
    pps.font.size = Pt(20)
    pps.font.color.rgb = BLACK

    qbox = s7.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(1.4), Inches(4.8), Inches(10.5), Inches(1.1))
    qbox.fill.solid()
    qbox.fill.fore_color.rgb = BOX_FILL
    qbox.line.color.rgb = BOX_BORDER
    tf_q = qbox.text_frame
    tf_q.word_wrap = True
    pq = tf_q.paragraphs[0]
    pq.text = "Key question: Can we process all tokens in parallel on a GPU while keeping high entity recognition accuracy and minimal memory waste?"
    pq.font.size = Pt(15)
    pq.font.bold = True
    pq.font.color.rgb = NAVY_HEAD
    pq.alignment = PP_ALIGN.CENTER

    # ---------------------------------------------------------
    # Slide 8: Objectives
    # ---------------------------------------------------------
    s8 = prs.slides.add_slide(blank)
    add_content_chrome(s8, 8, TOTAL, "Objectives")
    objs = [
        "1. To implement a Parallel Transformer Encoder for NER using PyTorch's fused scaled dot-product attention.",
        "2. To integrate TENER-style relative distance bias so entity span boundaries remain accurate.",
        "3. To reduce GPU padding waste using a length-sorted SmartBatchSampler.",
        "4. To accelerate training and inference using Automatic Mixed Precision (FP16) and pinned memory.",
        "5. To benchmark CPU vs. GPU and Sequential (BiLSTM) vs. Parallel (Transformer) throughput, latency, and memory.",
    ]
    tb_o = s8.shapes.add_textbox(Inches(0.8), Inches(1.9), Inches(11.7), Inches(4.8))
    tf_o = tb_o.text_frame
    tf_o.word_wrap = True
    for i, o in enumerate(objs):
        p = tf_o.paragraphs[0] if i == 0 else tf_o.add_paragraph()
        p.text = o
        p.font.size = Pt(17)
        p.font.color.rgb = BLACK
        p.space_after = Pt(14)

    # ---------------------------------------------------------
    # Slide 9: Proposed Architecture
    # ---------------------------------------------------------
    s9 = prs.slides.add_slide(blank)
    add_content_chrome(s9, 9, TOTAL, "Proposed Architecture")

    # Left column: Data & Smart Batching
    tb_lh = s9.shapes.add_textbox(Inches(0.7), Inches(1.75), Inches(5.6), Inches(0.4))
    plh = tb_lh.text_frame.paragraphs[0]
    plh.text = "Data & Smart Batching Path (CPU)"
    plh.font.size = Pt(15)
    plh.font.bold = True
    plh.font.color.rgb = RED_TITLE

    left_boxes = [
        "1. CoNLL-Style BIO Corpus (2,500 sentences)",
        "2. SmartBatchSampler (sorts by length)",
        "3. Dynamic Padding + Pinned Memory",
        "4. Non-Blocking H2D Transfer to GPU",
    ]
    for i, txt in enumerate(left_boxes):
        b = s9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.7), Inches(2.25 + i * 1.15), Inches(5.6), Inches(0.85))
        b.fill.solid()
        b.fill.fore_color.rgb = BOX_FILL
        b.line.color.rgb = BOX_BORDER
        p = b.text_frame.paragraphs[0]
        p.text = txt
        p.font.size = Pt(13.5)
        p.font.color.rgb = BLACK
        p.alignment = PP_ALIGN.CENTER

    # Right column: GPU Parallel Transformer
    tb_rh = s9.shapes.add_textbox(Inches(6.9), Inches(1.75), Inches(5.6), Inches(0.4))
    prh = tb_rh.text_frame.paragraphs[0]
    prh.text = "Parallel Transformer Path (GPU FP16)"
    prh.font.size = Pt(15)
    prh.font.bold = True
    prh.font.color.rgb = NAVY_HEAD

    right_boxes = [
        "1. Token + Positional Embeddings (d_model = 256)",
        "2. 4x Parallel Transformer Blocks (8 Heads)",
        "3. Fused SDPA + Relative Distance Bias",
        "4. Parallel Linear Classifier -> 9 BIO Tags",
    ]
    for i, txt in enumerate(right_boxes):
        b = s9.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.9), Inches(2.25 + i * 1.15), Inches(5.6), Inches(0.85))
        b.fill.solid()
        b.fill.fore_color.rgb = BOX_FILL
        b.line.color.rgb = BOX_BORDER
        p = b.text_frame.paragraphs[0]
        p.text = txt
        p.font.size = Pt(13.5)
        p.font.color.rgb = BLACK
        p.alignment = PP_ALIGN.CENTER

    # ---------------------------------------------------------
    # Slide 10: Algorithm Breakdown
    # ---------------------------------------------------------
    s10 = prs.slides.add_slide(blank)
    add_content_chrome(s10, 10, TOTAL, "Algorithm Breakdown: Parallel Transformer NER")

    algo_steps = [
        ("1", "Tokenize & Sort", "Convert words to IDs and group similar-length sentences via SmartBatchSampler."),
        ("2", "Dynamic Pad", "Pad each batch only to its longest sentence; mask <PAD> tokens."),
        ("3", "Embed Tokens", "Add token embeddings and positional embeddings in parallel."),
        ("4", "Parallel Attention", "Run F.scaled_dot_product_attention with TENER-style relative distance bias."),
        ("5", "Parallel Tagging", "Predict all 9 BIO entity tags for every token in one forward pass."),
        ("6", "FP16 & Sync", "Use torch.amp.autocast (FP16) and cuda.synchronize() for speed & timing."),
    ]
    for idx, (num, title, desc) in enumerate(algo_steps):
        col = idx % 3
        row = idx // 3
        x = 0.7 + col * 4.1
        y = 1.9 + row * 2.4

        circ = s10.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(0.55), Inches(0.55))
        circ.fill.solid()
        circ.fill.fore_color.rgb = NAVY_HEAD
        circ.line.fill.background()
        pc = circ.text_frame.paragraphs[0]
        pc.text = num
        pc.font.size = Pt(15)
        pc.font.bold = True
        pc.font.color.rgb = WHITE
        pc.alignment = PP_ALIGN.CENTER

        tb_st = s10.shapes.add_textbox(Inches(x + 0.65), Inches(y + 0.05), Inches(3.1), Inches(0.45))
        pst = tb_st.text_frame.paragraphs[0]
        pst.text = title
        pst.font.size = Pt(15)
        pst.font.bold = True
        pst.font.color.rgb = NAVY_HEAD

        tb_d = s10.shapes.add_textbox(Inches(x), Inches(y + 0.65), Inches(3.7), Inches(1.4))
        tf_d = tb_d.text_frame
        tf_d.word_wrap = True
        pd = tf_d.paragraphs[0]
        pd.text = desc
        pd.font.size = Pt(13.5)
        pd.font.color.rgb = BLACK

    # ---------------------------------------------------------
    # Slide 11: Algorithm Details & GPU Optimizations
    # ---------------------------------------------------------
    s11 = prs.slides.add_slide(blank)
    add_content_chrome(s11, 11, TOTAL, "Algorithm Details: Smart Batching & GPU Optimizations")

    fbox = s11.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(1.9), Inches(5.8), Inches(1.4))
    fbox.fill.solid()
    fbox.fill.fore_color.rgb = BOX_FILL
    fbox.line.color.rgb = BOX_BORDER
    tf_f = fbox.text_frame
    tf_f.word_wrap = True
    pf = tf_f.paragraphs[0]
    pf.text = "Padding Efficiency = (Real Tokens / Total Padded Tokens) x 100%\nStandard: 53.5%   -->   Smart Batching: 97.6%"
    pf.font.size = Pt(14)
    pf.font.bold = True
    pf.font.color.rgb = NAVY_HEAD
    pf.alignment = PP_ALIGN.CENTER

    add_bullets(s11, 0.6, 3.6, 5.8, 3.0, [
        "FP16 Mixed Precision activates NVIDIA Tensor Cores on the RTX 3050 GPU.",
        "Fused Attention avoids slow intermediate GPU memory reads/writes.",
        "Pinned Memory speeds up CPU-to-GPU batch transfers.",
    ], font_size=14.5)

    tbl11 = s11.shapes.add_table(5, 2, Inches(6.8), Inches(1.9), Inches(5.9), Inches(3.8)).table
    style_table(
        tbl11,
        ["Component", "Configuration"],
        [
            ["GPU Hardware", "NVIDIA GeForce RTX 3050 Laptop GPU"],
            ["Model Size", "4 Layers, d_model=256, 8 Attention Heads"],
            ["Precision", "FP16 Automatic Mixed Precision (AMP)"],
            ["Dataset", "2,500 CoNLL-style sentences (9 BIO tags)"],
        ],
        font_size=12.5,
    )

    # ---------------------------------------------------------
    # Slide 12: Results (Training & Evaluation)
    # ---------------------------------------------------------
    s12 = prs.slides.add_slide(blank)
    add_content_chrome(s12, 12, TOTAL, "Results: Training & Evaluation")
    add_bullets(s12, 0.7, 1.85, 11.9, 2.8, [
        "Training Time (8 Epochs on RTX 3050 GPU): 10.78 seconds (Loss: 0.6315 -> 0.0014).",
        "Test Set Evaluation: Precision = 1.0000 | Recall = 1.0000 | F1-Score = 1.0000.",
    ], font_size=16)

    sbox = s12.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.7), Inches(3.5), Inches(11.9), Inches(1.7))
    sbox.fill.solid()
    sbox.fill.fore_color.rgb = BOX_FILL
    sbox.line.color.rgb = BOX_BORDER
    tf_sb = sbox.text_frame
    tf_sb.word_wrap = True
    psb = tf_sb.paragraphs[0]
    psb.text = "Live Sample Prediction Output:"
    psb.font.size = Pt(15)
    psb.font.bold = True
    psb.font.color.rgb = NAVY_HEAD
    psb2 = tf_sb.add_paragraph()
    psb2.text = "Dr./B-PER Elena/I-PER Rostova/I-PER developed/O CUDA/B-MISC at/O NVIDIA/B-ORG Corporation/I-ORG in/O San/B-LOC Francisco/I-LOC"
    psb2.font.size = Pt(14)
    psb2.font.color.rgb = BLACK

    # ---------------------------------------------------------
    # Slide 13: Comparison with Baselines
    # ---------------------------------------------------------
    s13 = prs.slides.add_slide(blank)
    add_content_chrome(s13, 13, TOTAL, "Comparison with Baselines")
    tbl13 = s13.shapes.add_table(6, 6, Inches(0.5), Inches(1.8), Inches(12.3), Inches(3.3)).table
    style_table(
        tbl13,
        ["Configuration", "Tokens/sec", "Sentences/sec", "Latency (ms/batch)", "Padding Eff.", "Peak GPU Mem"],
        [
            ["BiLSTM_CPU", "14,971.7", "442.9", "141.12", "53.5%", "0.00 MB"],
            ["Transformer_CPU", "2,641.8", "78.2", "799.74", "53.5%", "0.00 MB"],
            ["BiLSTM_GPU_FP32", "108,754.0", "3,217.2", "19.43", "53.5%", "160.70 MB"],
            ["Transformer_GPU_FP32_StdBatch", "49,852.2", "1,474.7", "42.38", "53.5%", "103.73 MB"],
            ["Transformer_GPU_FP16_SmartBatch", "40,439.3", "1,196.3", "52.25", "97.6%", "91.49 MB"],
        ],
        font_size=12,
    )
    add_bullets(s13, 0.5, 5.35, 12.3, 1.5, [
        "GPU acceleration delivers an ~18.9x speedup for the Parallel Transformer over CPU (2,641.8 -> 49,852.2 tok/s).",
        "Smart Batching + FP16 boosts padding efficiency from 53.5% to 97.6% and lowers peak GPU memory to 91.49 MB.",
    ], font_size=14.5)

    # ---------------------------------------------------------
    # Slide 14: Implementation Output Screenshots
    # ---------------------------------------------------------
    s14_img = prs.slides.add_slide(blank)
    add_content_chrome(s14_img, 14, TOTAL, "Implementation Output: Terminal & Web Interface")
    s14_img.shapes.add_picture("screenshots/terminal_output.png", Inches(0.45), Inches(1.85), width=Inches(6.2))

    wbox = s14_img.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(6.9), Inches(1.85), Inches(5.95), Inches(3.6))
    wbox.fill.solid()
    wbox.fill.fore_color.rgb = BOX_FILL
    wbox.line.color.rgb = BOX_BORDER
    pw = wbox.text_frame.paragraphs[0]
    pw.text = "Web Interface (http://127.0.0.1:8000)\n\nRun 'python app.py' and paste your\nbrowser screenshot here"
    pw.font.size = Pt(14)
    pw.font.color.rgb = NAVY_HEAD
    pw.alignment = PP_ALIGN.CENTER

    # ---------------------------------------------------------
    # Slide 15: Conclusion
    # ---------------------------------------------------------
    s14 = prs.slides.add_slide(blank)
    add_content_chrome(s14, 15, TOTAL, "Conclusion")
    add_bullets(s14, 0.7, 1.9, 11.9, 4.6, [
        "Successfully implemented and evaluated a GPU-Accelerated Parallel Transformer NER system on an NVIDIA RTX 3050 Laptop GPU.",
        "Integrated key ideas from TENER (relative distance bias), PIQN (single-pass parallel tagging), and PaDeLLM-NER (non-autoregressive parallel decoding).",
        "Achieved fast GPU training (10.78s for 8 epochs) and 1.0000 F1-score on the synthetic test split.",
        "Demonstrated an ~18.9x throughput speedup over CPU and 97.6% padding efficiency using Smart Batching.",
    ], font_size=16)

    # ---------------------------------------------------------
    # Slide 15: Future Work
    # ---------------------------------------------------------
    s15 = prs.slides.add_slide(blank)
    add_content_chrome(s15, 16, TOTAL, "Future Work")
    add_bullets(s15, 0.7, 1.9, 11.9, 4.6, [
        "Evaluate the pipeline on large real-world NER benchmarks such as CoNLL-2003 and OntoNotes 5.0.",
        "Export the trained model to ONNX Runtime or NVIDIA TensorRT for even lower production latency.",
        "Scale to larger pretrained Transformer encoders (e.g., DistilBERT / RoBERTa) using the same Smart Batching + FP16 pipeline.",
        "Extend the system to handle nested and overlapping entities.",
    ], font_size=16)

    # ---------------------------------------------------------
    # Slide 16: References
    # ---------------------------------------------------------
    s16 = prs.slides.add_slide(blank)
    add_content_chrome(s16, 17, TOTAL, "References")
    refs = [
        "[1] H. Yan, B. Deng, X. Li, and X. Qiu, \"TENER: Adapting Transformer Encoder for Named Entity Recognition,\" arXiv:1911.04474, 2019.",
        "[2] Y. Shen, X. Wang, Z. Tan, et al., \"Parallel Instance Query Network for Named Entity Recognition (PIQN),\" arXiv:2203.10545, 2022.",
        "[3] J. Lu, Z. Yang, Y. Wang, et al., \"PaDeLLM-NER: Parallel Decoding in Large Language Models for Named Entity Recognition,\" arXiv:2402.04838, 2024.",
        "[4] PyTorch Documentation, \"Automatic Mixed Precision (AMP) & Scaled Dot-Product Attention,\" pytorch.org.",
    ]
    tb_r = s16.shapes.add_textbox(Inches(0.7), Inches(1.9), Inches(11.9), Inches(4.8))
    tf_r = tb_r.text_frame
    tf_r.word_wrap = True
    for i, r in enumerate(refs):
        p = tf_r.paragraphs[0] if i == 0 else tf_r.add_paragraph()
        p.text = r
        p.font.size = Pt(15.5)
        p.font.color.rgb = BLACK
        p.space_after = Pt(16)

    # ---------------------------------------------------------
    # Slide 17: Thank You
    # ---------------------------------------------------------
    s17 = prs.slides.add_slide(blank)
    add_content_chrome(s17, 18, TOTAL, "")
    tb_ty = s17.shapes.add_textbox(Inches(2.0), Inches(3.2), Inches(9.333), Inches(1.2))
    pty = tb_ty.text_frame.paragraphs[0]
    pty.text = "Thank You"
    pty.font.size = Pt(40)
    pty.font.bold = True
    pty.font.color.rgb = NAVY_HEAD
    pty.alignment = PP_ALIGN.CENTER

    prs.save(output_path)
    print(f"Saved KLE-styled presentation to {output_path}")


if __name__ == "__main__":
    build_presentation()
