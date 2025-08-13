#!/usr/bin/env python3
"""
Enhanced LaTeX to DOCX Converter with Better Formatting
Creates a well-formatted DOCX file with proper styles and formatting
"""

from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.style import WD_STYLE_TYPE
import re
import os

def create_styled_docx():
    """Create a well-formatted DOCX document from the LaTeX content"""
    
    # Read the LaTeX file
    with open('Chapters_4_and_5.tex', 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Create a new document
    doc = Document()
    
    # Set up document margins
    sections = doc.sections
    for section in sections:
        section.top_margin = Inches(1)
        section.bottom_margin = Inches(1)
        section.left_margin = Inches(1)
        section.right_margin = Inches(1)
    
    # Add title
    title = doc.add_heading('Emergency Department Bed Allocation Optimization', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    subtitle = doc.add_paragraph('Chapters 4 & 5: Results, Discussion, Conclusion and Recommendations')
    subtitle.alignment = WD_ALIGN_PARAGRAPH.CENTER
    subtitle_format = subtitle.runs[0].font
    subtitle_format.size = Pt(14)
    subtitle_format.italic = True
    
    author = doc.add_paragraph('Sanusi Barakat Bolaji')
    author.alignment = WD_ALIGN_PARAGRAPH.CENTER
    author_format = author.runs[0].font
    author_format.size = Pt(12)
    
    date = doc.add_paragraph('October 2024')
    date.alignment = WD_ALIGN_PARAGRAPH.CENTER
    date_format = date.runs[0].font
    date_format.size = Pt(12)
    
    # Add page break
    doc.add_page_break()
    
    # Process the content
    lines = content.split('\n')
    
    # State variables
    in_table = False
    table_content = []
    in_figure = False
    figure_caption = ""
    
    for line in lines:
        line = line.strip()
        
        if not line:
            continue
            
        # Handle chapters
        if 'CHAPTER 4' in line and '\\textbf{' in line:
            doc.add_heading('CHAPTER 4', level=1)
            continue
        elif 'CHAPTER 5' in line and '\\textbf{' in line:
            doc.add_heading('CHAPTER 5', level=1)
            continue
            
        # Handle main sections
        elif '\\textbf{RESULTS AND DISCUSSION}' in line:
            doc.add_heading('RESULTS AND DISCUSSION', level=2)
            continue
        elif '\\textbf{CONCLUSION AND RECOMMENDATIONS}' in line:
            doc.add_heading('CONCLUSION AND RECOMMENDATIONS', level=2)
            continue
            
        # Handle subsections (4.1, 4.2, etc.)
        elif re.match(r'\\textbf\{[0-9]+\.[0-9]+ ', line):
            section_text = extract_textbf_content(line)
            doc.add_heading(section_text, level=3)
            continue
            
        # Handle subsubsections (4.1.1, 4.2.1, etc.)
        elif re.match(r'\\textbf\{[0-9]+\.[0-9]+\.[0-9]+ ', line):
            subsection_text = extract_textbf_content(line)
            doc.add_heading(subsection_text, level=4)
            continue
            
        # Handle tables
        elif '\\begin{table}' in line:
            in_table = True
            table_content = []
            continue
        elif '\\end{table}' in line:
            in_table = False
            if table_content:
                create_table_from_content(doc, table_content)
            continue
        elif in_table:
            table_content.append(line)
            continue
            
        # Handle figures
        elif '\\begin{figure}' in line:
            in_figure = True
            continue
        elif '\\end{figure}' in line:
            in_figure = False
            if figure_caption:
                p = doc.add_paragraph()
                p.add_run('[Figure: ').italic = True
                p.add_run(figure_caption).italic = True
                p.add_run(']').italic = True
                figure_caption = ""
            continue
        elif '\\caption{' in line and in_figure:
            figure_caption = extract_caption_content(line)
            continue
        elif '\\includegraphics' in line:
            continue  # Skip image includes for now
            
        # Handle regular paragraphs
        elif line and not line.startswith('\\'):
            # Clean up LaTeX formatting
            clean_text = clean_latex_text(line)
            if clean_text:
                p = doc.add_paragraph(clean_text)
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    
    return doc

def extract_textbf_content(line):
    """Extract content from \\textbf{} commands"""
    match = re.search(r'\\textbf\{([^}]+)\}', line)
    return match.group(1) if match else line

def extract_caption_content(line):
    """Extract content from \\caption{} commands"""
    match = re.search(r'\\caption\{([^}]+)\}', line)
    return match.group(1) if match else ""

def clean_latex_text(text):
    """Clean LaTeX formatting from text"""
    # Remove LaTeX commands
    text = re.sub(r'\\textbf\{([^}]+)\}', r'\1', text)  # Bold text
    text = re.sub(r'\\emph\{([^}]+)\}', r'\1', text)   # Emphasis
    text = re.sub(r'\\[a-zA-Z]+\{([^}]+)\}', r'\1', text)  # Other commands
    text = re.sub(r'\\[a-zA-Z]+', '', text)  # Remove remaining commands
    text = text.replace('\\', '')
    text = text.replace('{', '').replace('}', '')
    
    # Clean up extra spaces
    text = ' '.join(text.split())
    
    return text.strip()

def create_table_from_content(doc, table_content):
    """Create a table from LaTeX table content"""
    # Find table data
    table_rows = []
    for line in table_content:
        if '&' in line and '\\\\' in line:
            # This is a table row
            row_data = line.replace('\\\\', '').replace('\\hline', '').strip()
            cells = [cell.strip() for cell in row_data.split('&')]
            table_rows.append(cells)
    
    if table_rows:
        # Create table
        max_cols = max(len(row) for row in table_rows)
        table = doc.add_table(rows=len(table_rows), cols=max_cols)
        table.style = 'Table Grid'
        
        for i, row_data in enumerate(table_rows):
            row = table.rows[i]
            for j, cell_data in enumerate(row_data):
                if j < max_cols:
                    cell = row.cells[j]
                    cell.text = clean_latex_text(cell_data)
                    # Make first row bold (header)
                    if i == 0:
                        cell.paragraphs[0].runs[0].font.bold = True

def install_python_docx():
    """Install python-docx if not available"""
    try:
        import subprocess
        subprocess.check_call(['pip3', 'install', 'python-docx'])
        print("✅ python-docx installed successfully")
        return True
    except:
        print("❌ Failed to install python-docx")
        return False

def main():
    """Main function"""
    print("📄 Enhanced LaTeX to DOCX Converter")
    print("=" * 40)
    
    # Check if python-docx is available
    try:
        from docx import Document
        print("✅ python-docx is available")
    except ImportError:
        print("📦 Installing python-docx...")
        if not install_python_docx():
            print("❌ Please install python-docx manually: pip3 install python-docx")
            return False
        from docx import Document
    
    # Check if input file exists
    if not os.path.exists('Chapters_4_and_5.tex'):
        print("❌ Input file 'Chapters_4_and_5.tex' not found!")
        return False
    
    print("🔄 Creating enhanced DOCX document...")
    
    try:
        doc = create_styled_docx()
        output_file = 'Chapters_4_and_5_Enhanced.docx'
        doc.save(output_file)
        
        print(f"✅ Enhanced DOCX created: {output_file}")
        
        # Check file size
        file_size = os.path.getsize(output_file)
        print(f"📊 File size: {file_size:,} bytes ({file_size/1024:.1f} KB)")
        
        return True
        
    except Exception as e:
        print(f"❌ Error creating enhanced DOCX: {e}")
        return False

if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 Enhanced DOCX document created successfully!")
        print("📖 You now have two versions:")
        print("   1. Chapters_4_and_5.docx (pandoc conversion)")
        print("   2. Chapters_4_and_5_Enhanced.docx (python-docx with styling)")
    else:
        print("\n💡 If enhanced conversion failed, use the pandoc version:")
        print("   Chapters_4_and_5.docx")
