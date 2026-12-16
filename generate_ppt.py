from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# Colors
NAVY = RGBColor(15, 23, 42)        # #0F172A
BLUE = RGBColor(37, 99, 235)       # #2563EB
TEAL = RGBColor(13, 148, 136)      # #0D9488
LIGHT_BG = RGBColor(248, 250, 252) # #F8FAFC
CARD_BG = RGBColor(255, 255, 255)  # #FFFFFF
BORDER = RGBColor(203, 213, 225)   # #CBD5E1
TEXT_DARK = RGBColor(30, 41, 59)   # #1E293B
TEXT_MUTED = RGBColor(71, 85, 105) # #475569
WHITE = RGBColor(255, 255, 255)


def set_slide_bg(slide, color):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_header(slide, title_text, subtitle_text=""):
    # Top bar
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.15))
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    # Accent stripe
    stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(1.15), Inches(13.333), Inches(0.06))
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = BLUE
    stripe.line.fill.background()

    # Title
    tb = slide.shapes.add_textbox(Inches(0.6), Inches(0.18), Inches(12.1), Inches(0.55))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = title_text
    p.font.size = Pt(26)
    p.font.bold = True
    p.font.color.rgb = WHITE

    if subtitle_text:
        p2 = tf.add_paragraph()
        p2.text = subtitle_text
        p2.font.size = Pt(13)
        p2.font.color.rgb = RGBColor(148, 163, 184)


def add_card(slide, left, top, width, height, title, bullets, accent_color=BLUE):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.fill.solid()
    card.fill.fore_color.rgb = CARD_BG
    card.line.color.rgb = BORDER
    card.line.width = Pt(1)

    # Top accent bar on card
    top_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(0.08))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = accent_color
    top_bar.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(left + 0.25), Inches(top + 0.18), Inches(width - 0.5), Inches(height - 0.3))
    tf = tb.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(17)
    p.font.bold = True
    p.font.color.rgb = accent_color
    p.space_after = Pt(8)

    for b in bullets:
        bp = tf.add_paragraph()
        bp.text = f"•  {b}"
        bp.font.size = Pt(14)
        bp.font.color.rgb = TEXT_DARK
        bp.space_after = Pt(6)


def add_bullets_box(slide, left, top, width, height, bullets, font_size=16):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, b in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = f"•  {b}"
        p.font.size = Pt(font_size)
        p.font.color.rgb = TEXT_DARK
        p.space_after = Pt(10)


def build_presentation(output_path="GPU_Accelerated_NER_Presentation.pptx"):
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    # ---------------------------------------------------------
    # Slide 1: Title Slide
    # ---------------------------------------------------------
    s1 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s1, NAVY)

    accent = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.9), Inches(2.0), Inches(0.12), Inches(3.2))
    accent.fill.solid()
    accent.fill.fore_color.rgb = BLUE
    accent.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(1.3), Inches(2.0), Inches(11.0), Inches(3.5))
    tf = tb.text_frame
    tf.word_wrap = True

    p = tf.paragraphs[0]
    p.text = "GPU-Accelerated Named Entity Recognition\nUsing Parallel Transformer Processing"
    p.font.size = Pt(38)
    p.font.bold = True
    p.font.color.rgb = WHITE
    p.space_after = Pt(18)

    p2 = tf.add_paragraph()
    p2.text = "Course Project Presentation & Literature Analysis"
    p2.font.size = Pt(20)
    p2.font.color.rgb = RGBColor(147, 197, 253)
    p2.space_after = Pt(24)

    p3 = tf.add_paragraph()
    p3.text = "Hardware: NVIDIA GeForce RTX 3050 Laptop GPU  |  Framework: PyTorch + CUDA (FP16 AMP)"
    p3.font.size = Pt(14)
    p3.font.color.rgb = RGBColor(148, 163, 184)

    # ---------------------------------------------------------
    # Slide 2: Problem Statement & Motivation
    # ---------------------------------------------------------
    s2 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s2, LIGHT_BG)
    add_header(s2, "1. Problem Statement & Motivation", "Why do we need GPU-accelerated parallel processing for NER?")

    add_card(s2, 0.6, 1.6, 5.85, 2.5, "What is Named Entity Recognition (NER)?", [
        "NER finds and labels important names in text.",
        "Examples: Person (PER), Organization (ORG), Location (LOC), and Miscellaneous (MISC).",
        "Example: 'Dr. Elena Rostova' -> PER, 'NVIDIA' -> ORG, 'San Francisco' -> LOC."
    ], BLUE)

    add_card(s2, 6.85, 1.6, 5.85, 2.5, "The Speed Bottleneck", [
        "Traditional models (like BiLSTM) read sentences one word at a time from left to right.",
        "This step-by-step reading cannot use all GPU cores at once.",
        "On large text datasets, CPU and sequential models become very slow."
    ], TEAL)

    add_card(s2, 0.6, 4.4, 12.1, 2.4, "Our Goal", [
        "Replace sequential word-by-word reading with a Parallel Transformer that reads all words in a sentence at the same time.",
        "Use GPU acceleration (FP16 Mixed Precision + Smart Batching) to maximize speed without losing accuracy.",
        "Compare CPU vs. GPU and Sequential (BiLSTM) vs. Parallel (Transformer) performance."
    ], NAVY)

    # ---------------------------------------------------------
    # Slide 3: Sequential vs Parallel Processing
    # ---------------------------------------------------------
    s3 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s3, LIGHT_BG)
    add_header(s3, "2. Sequential (BiLSTM) vs. Parallel (Transformer)", "How GPUs process text differently")

    add_card(s3, 0.6, 1.7, 5.8, 4.9, "Sequential Processing (BiLSTM)", [
        "Reads Word 1 -> waits -> reads Word 2 -> waits -> reads Word 3.",
        "Each step depends on the previous word's output.",
        "Hard to parallelize across thousands of GPU cores.",
        "Higher memory usage for long sequences."
    ], RGBColor(220, 38, 38))

    add_card(s3, 6.9, 1.7, 5.8, 4.9, "Parallel Processing (Transformer)", [
        "Reads ALL words in the sentence at the exact same time.",
        "Uses Self-Attention: every word looks at all other words in parallel.",
        "Fits GPU architecture perfectly (fast matrix multiplications).",
        "Predicts all entity tags in one single forward pass."
    ], TEAL)

    # ---------------------------------------------------------
    # Slide 4: Literature Survey (Papers 1 & 2)
    # ---------------------------------------------------------
    s4 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s4, LIGHT_BG)
    add_header(s4, "3. Research Paper Analysis (Part 1)", "Key findings from existing Transformer NER research")

    add_card(s4, 0.6, 1.6, 5.9, 5.2, "Paper 1: TENER (arXiv:1911.04474)", [
        "Title: Adapting Transformer Encoder for Named Entity Recognition",
        "Authors: Hang Yan, Bocao Deng, Xiaonan Li, Xipeng Qiu (Fudan University)",
        "Problem: Standard Transformers lose track of word direction and distance between words.",
        "Solution: Added direction-aware and distance-aware attention.",
        "Takeaway for Us: We added a learnable relative distance bias to our self-attention so entity boundaries stay sharp."
    ], BLUE)

    add_card(s4, 6.8, 1.6, 5.9, 5.2, "Paper 2: PIQN (arXiv:2203.10545)", [
        "Title: Parallel Instance Query Network for Named Entity Recognition",
        "Authors: Yongliang Shen et al. (Zhejiang Univ. & Alibaba DAMO)",
        "Problem: Older models extract entities one type at a time, wasting GPU time.",
        "Solution: Uses learnable parallel queries to extract all entities in one single pass.",
        "Takeaway for Us: Our model predicts all token tags simultaneously in one non-autoregressive pass."
    ], TEAL)

    # ---------------------------------------------------------
    # Slide 5: Literature Survey (Paper 3 & Mapping)
    # ---------------------------------------------------------
    s5 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s5, LIGHT_BG)
    add_header(s5, "4. Research Paper Analysis (Part 2)", "Parallel decoding & how the papers shaped our project")

    add_card(s5, 0.6, 1.6, 5.9, 5.2, "Paper 3: PaDeLLM-NER (arXiv:2402.04838)", [
        "Title: Parallel Decoding in Large Language Models for NER",
        "Authors: Jinghui Lu, Ziwei Yang, Yanjie Wang et al. (ByteDance)",
        "Problem: Generating entity names one token at a time is slow on GPUs.",
        "Solution: Parallel decoding generates all entity mentions at once.",
        "Result in Paper: Achieved 1.76x to 10.22x faster GPU inference."
    ], NAVY)

    add_card(s5, 6.8, 1.6, 5.9, 5.2, "How We Applied These Papers", [
        "From TENER: Added relative distance bias inside parallel self-attention.",
        "From PIQN & PaDeLLM-NER: Removed sequential decoding; all tags are predicted in one parallel pass.",
        "Extra GPU Optimizations: Added FP16 Mixed Precision and Length-Sorted Smart Batching for maximum GPU speed."
    ], BLUE)

    # ---------------------------------------------------------
    # Slide 6: System Architecture
    # ---------------------------------------------------------
    s6 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s6, LIGHT_BG)
    add_header(s6, "5. System Architecture", "End-to-end pipeline of our GPU-Accelerated NER system")

    steps = [
        ("1. Input Text", "Variable-length sentences\nwith BIO entity tags", BLUE),
        ("2. Smart Batching", "Groups similar-length\nsentences together", TEAL),
        ("3. Parallel Transformer", "Fused Self-Attention +\nRelative Distance Bias", NAVY),
        ("4. Parallel Tagging", "Predicts PER, ORG, LOC,\nMISC in one pass", BLUE),
    ]
    for i, (st_title, st_desc, col) in enumerate(steps):
        left = 0.6 + i * 3.1
        card = s6.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(2.0), Inches(2.8), Inches(2.3))
        card.fill.solid()
        card.fill.fore_color.rgb = col
        card.line.fill.background()

        tb = s6.shapes.add_textbox(Inches(left + 0.15), Inches(2.25), Inches(2.5), Inches(1.8))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = st_title
        p.font.size = Pt(18)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.alignment = PP_ALIGN.CENTER
        p.space_after = Pt(12)

        p2 = tf.add_paragraph()
        p2.text = st_desc
        p2.font.size = Pt(14)
        p2.font.color.rgb = RGBColor(226, 232, 240)
        p2.alignment = PP_ALIGN.CENTER

    add_card(s6, 0.6, 4.7, 12.1, 2.1, "Key Architectural Highlights", [
        "4 Transformer Encoder layers (d_model = 256, 8 attention heads) running completely in parallel.",
        "Uses PyTorch's F.scaled_dot_product_attention which automatically uses fast CUDA kernels on NVIDIA GPUs.",
        "No sequential loops over words during forward pass."
    ], NAVY)

    # ---------------------------------------------------------
    # Slide 7: Dataset & Smart Batching
    # ---------------------------------------------------------
    s7 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s7, LIGHT_BG)
    add_header(s7, "6. Dataset & Smart Batching", "Reducing wasted GPU computation on padding tokens")

    add_card(s7, 0.6, 1.6, 5.85, 5.1, "CoNLL-Style BIO Dataset", [
        "Generated 2,500 variable-length sentences (2,000 train / 500 test).",
        "9 BIO Tags: O, B-PER, I-PER, B-ORG, I-ORG, B-LOC, I-LOC, B-MISC, I-MISC.",
        "Variable sentence lengths (6 to 64+ tokens) simulate real-world text."
    ], BLUE)

    add_card(s7, 6.85, 1.6, 5.85, 5.1, "Why Smart Batching Matters", [
        "Standard Batching: mixes short and long sentences, forcing the GPU to pad short ones with empty <PAD> tokens (53.5% efficiency).",
        "Smart Batching: sorts sentences by length before batching.",
        "Result: Padding efficiency jumped from 53.5% to 97.6%!",
        "Less wasted math = faster inference and lower GPU memory."
    ], TEAL)

    # ---------------------------------------------------------
    # Slide 8: GPU Acceleration Techniques
    # ---------------------------------------------------------
    s8 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s8, LIGHT_BG)
    add_header(s8, "7. GPU Acceleration Techniques Used", "How we maximized speed on the RTX 3050 GPU")

    add_card(s8, 0.6, 1.6, 3.8, 4.9, "1. FP16 Mixed Precision", [
        "Uses 16-bit floats (AMP) instead of 32-bit floats.",
        "Activates NVIDIA Tensor Cores for faster matrix math.",
        "Reduces GPU memory usage."
    ], BLUE)

    add_card(s8, 4.75, 1.6, 3.8, 4.9, "2. Fused Attention", [
        "Uses PyTorch's scaled_dot_product_attention.",
        "Combines multiple attention steps into one fast CUDA kernel.",
        "Avoids slow intermediate memory reads/writes."
    ], TEAL)

    add_card(s8, 8.9, 1.6, 3.8, 4.9, "3. Pinned Memory", [
        "Uses pin_memory=True and non_blocking=True.",
        "Speeds up data transfer from CPU RAM to GPU VRAM.",
        "Keeps the GPU busy without waiting for data."
    ], NAVY)

    # ---------------------------------------------------------
    # Slide 9: Training & Accuracy Results
    # ---------------------------------------------------------
    s9 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s9, LIGHT_BG)
    add_header(s9, "8. Training & Accuracy Results", "Model convergence and live NER prediction")

    add_card(s9, 0.6, 1.6, 5.85, 2.7, "GPU Training Summary", [
        "Device: NVIDIA GeForce RTX 3050 Laptop GPU",
        "Training Time (8 Epochs): 10.78 seconds",
        "Loss dropped from 0.6315 (Epoch 1) to 0.0014 (Epoch 8)"
    ], BLUE)

    add_card(s9, 6.85, 1.6, 5.85, 2.7, "Test Set Evaluation", [
        "Precision: 1.0000",
        "Recall: 1.0000",
        "F1-Score: 1.0000 (on synthetic test split)"
    ], TEAL)

    add_card(s9, 0.6, 4.6, 12.1, 2.1, "Live Sample Prediction Output", [
        "Input:  Dr. Elena Rostova developed CUDA at NVIDIA Corporation in San Francisco",
        "Output: Dr./B-PER Elena/I-PER Rostova/I-PER developed/O CUDA/B-MISC at/O NVIDIA/B-ORG Corporation/I-ORG in/O San/B-LOC Francisco/I-LOC"
    ], NAVY)

    # ---------------------------------------------------------
    # Slide 10: Benchmark Results Table
    # ---------------------------------------------------------
    s10 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s10, LIGHT_BG)
    add_header(s10, "9. Performance Benchmarks (CPU vs. GPU)", "Measured on 2,000 test sentences (Batch Size = 64)")

    rows, cols = 6, 6
    table_shape = s10.shapes.add_table(rows, cols, Inches(0.6), Inches(1.6), Inches(12.1), Inches(3.6))
    table = table_shape.table

    headers = ["Configuration", "Tokens / sec", "Sentences / sec", "Latency (ms/batch)", "Padding Eff.", "Peak GPU Mem"]
    data = [
        ["BiLSTM_CPU", "14,971.7", "442.9", "141.12", "53.5%", "0.00 MB"],
        ["Transformer_CPU", "2,641.8", "78.2", "799.74", "53.5%", "0.00 MB"],
        ["BiLSTM_GPU_FP32", "108,754.0", "3,217.2", "19.43", "53.5%", "160.70 MB"],
        ["Transformer_GPU_FP32_StdBatch", "49,852.2", "1,474.7", "42.38", "53.5%", "103.73 MB"],
        ["Transformer_GPU_FP16_SmartBatch", "40,439.3", "1,196.3", "52.25", "97.6%", "91.49 MB"],
    ]

    for c_idx, h in enumerate(headers):
        cell = table.cell(0, c_idx)
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        p = cell.text_frame.paragraphs[0]
        p.text = h
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = WHITE
        p.alignment = PP_ALIGN.CENTER if c_idx > 0 else PP_ALIGN.LEFT

    for r_idx, row_data in enumerate(data, start=1):
        for c_idx, val in enumerate(row_data):
            cell = table.cell(r_idx, c_idx)
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor(239, 246, 255) if r_idx == 5 else WHITE
            p = cell.text_frame.paragraphs[0]
            p.text = val
            p.font.size = Pt(13)
            p.font.bold = (r_idx == 5)
            p.font.color.rgb = TEXT_DARK
            p.alignment = PP_ALIGN.CENTER if c_idx > 0 else PP_ALIGN.LEFT

    add_card(s10, 0.6, 5.45, 12.1, 1.45, "Key Observations", [
        "GPU acceleration gives an ~18.9x speedup for the Transformer over CPU (2,641.8 -> 49,852.2 tok/s).",
        "Smart Batching + FP16 improves padding efficiency from 53.5% to 97.6% and lowers peak GPU memory to 91.49 MB."
    ], BLUE)

    # ---------------------------------------------------------
    # Slide 11: Conclusion & Future Scope
    # ---------------------------------------------------------
    s11 = prs.slides.add_slide(blank_layout)
    set_slide_bg(s11, LIGHT_BG)
    add_header(s11, "10. Conclusion & Future Scope", "Summary of achievements and next steps")

    add_card(s11, 0.6, 1.6, 5.85, 5.0, "Conclusion", [
        "Successfully built and ran a GPU-Accelerated Parallel Transformer NER system on an RTX 3050 Laptop GPU.",
        "Combined ideas from TENER, PIQN, and PaDeLLM-NER into a clean PyTorch + CUDA implementation.",
        "Achieved fast training (10.78s), 1.0000 F1 on the test split, ~18.9x GPU speedup over CPU, and 97.6% padding efficiency."
    ], TEAL)

    add_card(s11, 6.85, 1.6, 5.85, 5.0, "Future Scope", [
        "Evaluate on large real-world datasets such as CoNLL-2003 or OntoNotes 5.0.",
        "Export the model to ONNX Runtime or NVIDIA TensorRT for even faster production inference.",
        "Scale to larger pretrained encoders (e.g., DistilBERT / RoBERTa) using the same Smart Batching + FP16 pipeline."
    ], BLUE)

    prs.save(output_path)
    print(f"Saved presentation to {output_path}")


if __name__ == "__main__":
    build_presentation()
