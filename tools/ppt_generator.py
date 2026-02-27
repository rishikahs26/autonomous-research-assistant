from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
import os

def generate_ppt_presentation(topic, summary, gaps, slides_content):
    """
    Generate a professional PowerPoint presentation with eye-catching design.
    """
    # Create presentation
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)
    
    # Define color scheme
    ACCENT_COLOR = RGBColor(0, 120, 215)  # Professional blue
    DARK_COLOR = RGBColor(31, 31, 31)     # Dark gray
    LIGHT_COLOR = RGBColor(240, 240, 240) # Light gray
    
    # Slide 1: Title Slide
    slide1 = prs.slides.add_slide(prs.slide_layouts[6])  # Blank layout
    background = slide1.background
    fill = background.fill
    fill.solid()
    fill.fore_color.rgb = ACCENT_COLOR
    
    # Add title
    title_box = slide1.shapes.add_textbox(Inches(0.5), Inches(2.5), Inches(9), Inches(1.5))
    title_frame = title_box.text_frame
    title_frame.text = topic
    title_frame.paragraphs[0].font.size = Pt(60)
    title_frame.paragraphs[0].font.bold = True
    title_frame.paragraphs[0].font.color.rgb = RGBColor(255, 255, 255)
    title_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    
    # Add subtitle
    subtitle_box = slide1.shapes.add_textbox(Inches(0.5), Inches(4.2), Inches(9), Inches(1))
    subtitle_frame = subtitle_box.text_frame
    subtitle_frame.text = "📊 Comprehensive Research Analysis"
    subtitle_frame.paragraphs[0].font.size = Pt(28)
    subtitle_frame.paragraphs[0].font.color.rgb = RGBColor(255, 255, 255)
    subtitle_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    
    # Slide 2: Summary
    slide2 = prs.slides.add_slide(prs.slide_layouts[6])
    background2 = slide2.background
    fill2 = background2.fill
    fill2.solid()
    fill2.fore_color.rgb = RGBColor(255, 255, 255)
    
    # Add title
    title2_box = slide2.shapes.add_textbox(Inches(0.5), Inches(0.5), Inches(9), Inches(0.8))
    title2_frame = title2_box.text_frame
    title2_frame.text = "📝 Research Summary"
    title2_frame.paragraphs[0].font.size = Pt(44)
    title2_frame.paragraphs[0].font.bold = True
    title2_frame.paragraphs[0].font.color.rgb = ACCENT_COLOR
    
    # Add summary text
    summary_box = slide2.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(8.4), Inches(5))
    summary_frame = summary_box.text_frame
    summary_frame.word_wrap = True
    summary_text = summary[:500] if len(summary) > 500 else summary
    summary_frame.text = summary_text
    summary_frame.paragraphs[0].font.size = Pt(18)
    summary_frame.paragraphs[0].font.color.rgb = DARK_COLOR
    summary_frame.paragraphs[0].line_spacing = 1.3
    
    # Slide 3: Key Points
    slide3 = prs.slides.add_slide(prs.slide_layouts[6])
    background3 = slide3.background
    fill3 = background3.fill
    fill3.solid()
    fill3.fore_color.rgb = LIGHT_COLOR
    
    # Add title
    title3_box = slide3.shapes.add_textbox(Inches(0.5), Inches(0.5), Inches(9), Inches(0.8))
    title3_frame = title3_box.text_frame
    title3_frame.text = "⭐ Key Points"
    title3_frame.paragraphs[0].font.size = Pt(44)
    title3_frame.paragraphs[0].font.bold = True
    title3_frame.paragraphs[0].font.color.rgb = ACCENT_COLOR
    
    # Add key points (simulated)
    points_box = slide3.shapes.add_textbox(Inches(1), Inches(1.8), Inches(8), Inches(5))
    points_frame = points_box.text_frame
    points_frame.word_wrap = True
    
    points = [
        "✓ Advanced methodology and approach",
        "✓ Significant findings and discoveries",
        "✓ Real-world applications and implications",
        "✓ Future research directions identified"
    ]
    
    for i, point in enumerate(points):
        if i == 0:
            points_frame.text = point
        else:
            p = points_frame.add_paragraph()
            p.text = point
        points_frame.paragraphs[i].font.size = Pt(22)
        points_frame.paragraphs[i].font.color.rgb = DARK_COLOR
        points_frame.paragraphs[i].space_before = Pt(12)
    
    # Slide 4: Research Gaps
    slide4 = prs.slides.add_slide(prs.slide_layouts[6])
    background4 = slide4.background
    fill4 = background4.fill
    fill4.solid()
    fill4.fore_color.rgb = RGBColor(255, 255, 255)
    
    # Add title
    title4_box = slide4.shapes.add_textbox(Inches(0.5), Inches(0.5), Inches(9), Inches(0.8))
    title4_frame = title4_box.text_frame
    title4_frame.text = "🔍 Research Gaps & Opportunities"
    title4_frame.paragraphs[0].font.size = Pt(44)
    title4_frame.paragraphs[0].font.bold = True
    title4_frame.paragraphs[0].font.color.rgb = ACCENT_COLOR
    
    # Add gaps text
    gaps_box = slide4.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(8.4), Inches(5))
    gaps_frame = gaps_box.text_frame
    gaps_frame.word_wrap = True
    gaps_text = gaps[:550] if len(gaps) > 550 else gaps
    gaps_frame.text = gaps_text
    gaps_frame.paragraphs[0].font.size = Pt(18)
    gaps_frame.paragraphs[0].font.color.rgb = DARK_COLOR
    gaps_frame.paragraphs[0].line_spacing = 1.3
    
    # Slide 5: Conclusion
    slide5 = prs.slides.add_slide(prs.slide_layouts[6])
    background5 = slide5.background
    fill5 = background5.fill
    fill5.solid()
    fill5.fore_color.rgb = ACCENT_COLOR
    
    # Add conclusion text
    conclusion_box = slide5.shapes.add_textbox(Inches(1), Inches(2.5), Inches(8), Inches(3))
    conclusion_frame = conclusion_box.text_frame
    conclusion_frame.word_wrap = True
    conclusion_frame.text = "🎯 Conclusion\n\nThis research provides valuable insights into the topic and opens new avenues for future investigation."
    conclusion_frame.paragraphs[0].font.size = Pt(36)
    conclusion_frame.paragraphs[0].font.bold = True
    conclusion_frame.paragraphs[0].font.color.rgb = RGBColor(255, 255, 255)
    conclusion_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    
    # Save presentation
    output_path = f"research_{topic.replace(' ', '_')}.pptx"
    prs.save(output_path)
    
    return output_path
