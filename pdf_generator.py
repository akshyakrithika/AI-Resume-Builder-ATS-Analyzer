"""ATS-friendly PDF resume generation with safer pagination and Unicode support."""
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, HRFlowable,
    KeepTogether
)


def create_resume_pdf(data, compact=False):
    """Create a readable PDF. Long content may flow to another page, but
    headings stay with their content and short entries are kept together.
    """
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=25 if compact else 40,
        leftMargin=25 if compact else 40,
        topMargin=24 if compact else 32,
        bottomMargin=24 if compact else 32,
        title=f"{data.get('name', 'Resume')} - Resume",
        author=str(data.get('name', '')),
        allowSplitting=1,
    )

    styles = getSampleStyleSheet()
    navy = colors.HexColor('#17365D')
    dark = colors.HexColor('#30343B')
    grey = colors.HexColor('#5B6573')

    name_style = ParagraphStyle(
        'ResumeName', parent=styles['Title'], fontName='Helvetica-Bold',
        fontSize=19 if compact else 21, leading=22 if compact else 25, textColor=navy, alignment=TA_CENTER,
        spaceAfter=3, keepWithNext=True,
    )
    title_style = ParagraphStyle(
        'ResumeTitle', parent=styles['Normal'], fontName='Helvetica',
        fontSize=10, leading=13, textColor=grey, alignment=TA_CENTER,
        spaceAfter=5, keepWithNext=True,
    )
    contact_style = ParagraphStyle(
        'ResumeContact', parent=styles['Normal'], fontName='Helvetica',
        fontSize=7.5 if compact else 8, leading=9 if compact else 11, textColor=grey, alignment=TA_CENTER,
        spaceAfter=8, splitLongWords=1,
    )
    heading_style = ParagraphStyle(
        'ResumeSectionHeading', parent=styles['Heading2'],
        fontName='Helvetica-Bold', fontSize=9.3 if compact else 10, leading=10.2 if compact else 11.5,
        textColor=navy, spaceBefore=4 if compact else 7, spaceAfter=1 if compact else 2,
        keepWithNext=True, keepTogether=True,
    )
    body_style = ParagraphStyle(
        'ResumeBody', parent=styles['BodyText'], fontName='Helvetica',
        fontSize=8 if compact else 8.6, leading=9.3 if compact else 10.5, textColor=dark,
        spaceAfter=1.2 if compact else 2, allowWidows=0, allowOrphans=0,
        splitLongWords=1,
    )
    small_style = ParagraphStyle(
        'ResumeSmall', parent=body_style, fontSize=7.7 if compact else 8.1, leading=8.9 if compact else 9.8,
        textColor=grey, spaceAfter=2,
    )
    subheading_style = ParagraphStyle(
        'ResumeSubheading', parent=body_style, fontName='Helvetica-Bold',
        fontSize=8.3 if compact else 8.8, leading=9.4 if compact else 10.3, textColor=dark,
        spaceBefore=2 if compact else 3, spaceAfter=0.5, keepWithNext=True,
    )
    bullet_style = ParagraphStyle(
        'ResumeBullet', parent=body_style, leftIndent=11,
        firstLineIndent=-7, bulletIndent=0, spaceAfter=2,
    )

    story = []

    def safe(value):
        if value is None:
            return ''
        return escape(str(value)).replace('\n', '<br/>')

    def add_section(title):
        # Heading and divider are kept with the first following paragraph.
        story.append(Paragraph(safe(title).upper(), heading_style))
        rule = HRFlowable(
            width='100%', thickness=0.65, color=navy,
            spaceBefore=0, spaceAfter=4,
        )
        rule.keepWithNext = 1
        story.append(rule)

    def add_bullets(points):
        if isinstance(points, str):
            points = [points]
        for point in points or []:
            if str(point).strip():
                story.append(Paragraph('•&nbsp; ' + safe(point), bullet_style))

    def add_text_section(title, content):
        if not content:
            return
        if isinstance(content, (list, tuple)):
            blocks = [Paragraph('•&nbsp; ' + safe(item), bullet_style)
                      for item in content if str(item).strip()]
        else:
            blocks = [Paragraph(safe(content), body_style)]
        if not blocks:
            return
        # Keep the section title, rule and first content block together so
        # the title cannot be stranded at the foot of a page.
        heading = Paragraph(safe(title).upper(), heading_style)
        rule = HRFlowable(width='100%', thickness=0.65, color=navy,
                          spaceBefore=0, spaceAfter=4)
        rule.keepWithNext = 1
        story.append(KeepTogether([heading, rule, blocks[0]]))
        story.extend(blocks[1:])

    # Header
    if data.get('name'):
        story.append(Paragraph(safe(data.get('name')), name_style))
    if data.get('professional_title'):
        story.append(Paragraph(safe(data.get('professional_title')), title_style))

    contact = data.get('contact') or {}
    # Use ordinary, embedded Base-14-font text labels instead of emoji glyphs.
    labels = [
        ('Email', 'email'), ('Phone', 'phone'), ('Location', 'location'),
        ('LinkedIn', 'linkedin'), ('GitHub', 'github'), ('Portfolio', 'portfolio'),
    ]
    contact_parts = [f'<b>{label}:</b> {safe(contact.get(key))}'
                     for label, key in labels if contact.get(key)]
    if contact_parts:
        story.append(Paragraph(' &nbsp; | &nbsp; '.join(contact_parts), contact_style))

    add_text_section('Professional Summary', data.get('summary'))

    skills = data.get('skills') or []
    if skills:
        add_section('Technical Skills')
        for skill in skills:
            if isinstance(skill, dict):
                category = safe(skill.get('category', 'Skills'))
                items = skill.get('items', [])
                if isinstance(items, str):
                    items = [items]
                value = ', '.join(safe(x) for x in items if str(x).strip())
                if value:
                    story.append(Paragraph(f'<b>{category}:</b> {value}', body_style))
            elif str(skill).strip():
                story.append(Paragraph(safe(skill), body_style))

    education = data.get('education') or []
    if education:
        add_section('Education')
        for item in education:
            if not isinstance(item, dict):
                story.append(Paragraph(safe(item), body_style))
                continue
            block = []
            if item.get('degree'):
                block.append(Paragraph(safe(item['degree']), subheading_style))
            meta = ' | '.join(safe(x) for x in [item.get('institution'), item.get('year')] if x)
            if meta:
                block.append(Paragraph(meta, small_style))
            if item.get('details'):
                block.append(Paragraph(safe(item['details']), body_style))
            if block:
                story.append(KeepTogether(block))

    experience = data.get('experience') or []
    if experience:
        add_section('Experience')
        for item in experience:
            if not isinstance(item, dict):
                story.append(Paragraph(safe(item), body_style))
                continue
            head = []
            if item.get('role'):
                head.append(Paragraph(safe(item['role']), subheading_style))
            meta = ' | '.join(safe(x) for x in [item.get('company'), item.get('duration')] if x)
            if meta:
                head.append(Paragraph(meta, small_style))
            if head:
                story.append(KeepTogether(head))
            add_bullets(item.get('points'))

    projects = data.get('projects') or []
    if projects:
        add_section('Projects')
        for item in projects:
            if not isinstance(item, dict):
                story.append(Paragraph(safe(item), body_style))
                continue
            head = []
            if item.get('title'):
                head.append(Paragraph(safe(item['title']), subheading_style))
            technologies = item.get('technologies') or []
            if isinstance(technologies, str):
                technologies = [technologies]
            if technologies:
                head.append(Paragraph('<b>Technologies:</b> ' + ', '.join(safe(x) for x in technologies), small_style))
            if head:
                story.append(KeepTogether(head))
            add_bullets(item.get('points'))

    add_text_section('Certifications', data.get('certifications'))
    add_text_section('Relevant Coursework', data.get('coursework'))
    add_text_section('Achievements and Awards', data.get('achievements'))
    add_text_section('Languages', data.get('languages'))
    add_text_section('Workshops and Training', data.get('workshops'))
    add_text_section('Interests and Hobbies', data.get('interests'))
    add_text_section('Positions of Responsibility', data.get('positions_of_responsibility'))
    add_text_section('Volunteer Experience', data.get('volunteer_experience'))
    add_text_section('Publications', data.get('publications'))
    add_text_section('References', data.get('references'))

    # User-defined sections. Each can contain paragraphs or newline-separated points.
    for section in data.get('custom_sections') or []:
        if not isinstance(section, dict):
            continue
        title = str(section.get('title', '')).strip()
        content = section.get('content', '')
        if title and content:
            add_text_section(title, content)

    doc.build(story)
    buffer.seek(0)

    # If the final page contains only a small spillover, rebuild once with
    # tighter spacing and slightly smaller type. Substantial resumes remain
    # multi-page; we never force unreadably tiny text just to hit one page.
    if not compact:
        try:
            import fitz
            check = fitz.open(stream=buffer.getvalue(), filetype='pdf')
            if len(check) > 1 and len(check[-1].get_text().split()) < 60:
                check.close()
                return create_resume_pdf(data, compact=True)
            check.close()
        except Exception:
            pass

    return buffer
