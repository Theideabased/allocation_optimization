#!/usr/bin/env python3
"""
LaTeX to DOCX Converter
Converts the Chapters 4 and 5 LaTeX file to Microsoft Word DOCX format
"""

import subprocess
import os
import sys
from pathlib import Path

def check_pandoc():
    """Check if pandoc is installed"""
    try:
        result = subprocess.run(['pandoc', '--version'], 
                               capture_output=True, text=True, check=True)
        print("✅ Pandoc is installed")
        print(f"   Version: {result.stdout.split()[1]}")
        return True
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("❌ Pandoc is not installed")
        return False

def install_pandoc():
    """Install pandoc using apt"""
    print("📦 Installing pandoc...")
    try:
        subprocess.run(['sudo', 'apt', 'update'], check=True)
        subprocess.run(['sudo', 'apt', 'install', '-y', 'pandoc'], check=True)
        print("✅ Pandoc installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Failed to install pandoc: {e}")
        return False

def convert_tex_to_docx(tex_file, output_file):
    """Convert LaTeX file to DOCX using pandoc"""
    print(f"🔄 Converting {tex_file} to {output_file}...")
    
    # Basic pandoc command
    cmd = [
        'pandoc',
        tex_file,
        '-o', output_file,
        '--from=latex',
        '--to=docx',
        '--standalone'
    ]
    
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, check=True)
        print(f"✅ Successfully converted to {output_file}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Conversion failed: {e}")
        print(f"Error output: {e.stderr}")
        return False

def create_clean_tex_file():
    """Create a cleaned version of the LaTeX file for better conversion"""
    input_file = 'Chapters_4_and_5.tex'
    clean_file = 'Chapters_4_and_5_clean.tex'
    
    print(f"🧹 Creating clean LaTeX file: {clean_file}")
    
    with open(input_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Add document class and basic packages for standalone conversion
    clean_content = """\\documentclass[12pt,a4paper]{article}
\\usepackage[utf8]{inputenc}
\\usepackage[T1]{fontenc}
\\usepackage{graphicx}
\\usepackage{booktabs}
\\usepackage{array}
\\usepackage{longtable}
\\usepackage{geometry}
\\geometry{margin=1in}
\\usepackage{amsmath}
\\usepackage{amsfonts}
\\usepackage{amssymb}

\\title{Emergency Department Bed Allocation Optimization}
\\author{Sanusi Barakat Bolaji}
\\date{October 2024}

\\begin{document}

\\maketitle

""" + content + """

\\end{document}
"""
    
    # Clean up problematic LaTeX commands for pandoc
    replacements = [
        # Fix table formatting
        ('\\begin{table}[h]', '\\begin{table}'),
        ('\\begin{figure}[h]', '\\begin{figure}'),
        # Simplify textbf usage
        ('\\textbf{CHAPTER 4}', '\\section{CHAPTER 4}'),
        ('\\textbf{CHAPTER 5}', '\\section{CHAPTER 5}'),
        # Fix subsection formatting
        ('\\textbf{4.1 Introduction}', '\\subsection{Introduction}'),
        ('\\textbf{4.2 Nigerian Emergency Department Patient Demographics}', '\\subsection{Nigerian Emergency Department Patient Demographics}'),
        ('\\textbf{4.2.1 Patient Population Characteristics}', '\\subsubsection{Patient Population Characteristics}'),
        ('\\textbf{4.2.2 Disease Burden Analysis}', '\\subsubsection{Disease Burden Analysis}'),
        ('\\textbf{4.2.3 Healthcare Access and Economic Factors}', '\\subsubsection{Healthcare Access and Economic Factors}'),
        ('\\textbf{4.3 Simulation Scenario Results}', '\\subsection{Simulation Scenario Results}'),
        ('\\textbf{4.3.1 Scenario Configuration}', '\\subsubsection{Scenario Configuration}'),
        ('\\textbf{4.3.2 Performance Analysis}', '\\subsubsection{Performance Analysis}'),
        ('\\textbf{4.3.3 Optimization Benefits}', '\\subsubsection{Optimization Benefits}'),
        ('\\textbf{4.4 Nigerian Hospital-Specific Analysis}', '\\subsection{Nigerian Hospital-Specific Analysis}'),
        ('\\textbf{4.4.1 Hospital Type Comparison}', '\\subsubsection{Hospital Type Comparison}'),
        ('\\textbf{4.4.2 Regional Variations}', '\\subsubsection{Regional Variations}'),
        ('\\textbf{4.5 Economic Impact Analysis}', '\\subsection{Economic Impact Analysis}'),
        ('\\textbf{4.5.1 Cost-Effectiveness}', '\\subsubsection{Cost-Effectiveness}'),
        ('\\textbf{4.5.2 Resource Utilization}', '\\subsubsection{Resource Utilization}'),
        ('\\textbf{4.6 Discussion of Results}', '\\subsection{Discussion of Results}'),
        ('\\textbf{4.6.1 Clinical Implications}', '\\subsubsection{Clinical Implications}'),
        ('\\textbf{4.6.2 System Performance}', '\\subsubsection{System Performance}'),
        ('\\textbf{4.6.3 Nigerian Healthcare Context}', '\\subsubsection{Nigerian Healthcare Context}'),
        ('\\textbf{4.6.4 Limitations and Considerations}', '\\subsubsection{Limitations and Considerations}'),
        ('\\textbf{4.7 Validation and Reliability}', '\\subsection{Validation and Reliability}'),
        # Chapter 5 sections
        ('\\textbf{5.1 Introduction}', '\\subsection{Introduction}'),
        ('\\textbf{5.2 Summary of Findings}', '\\subsection{Summary of Findings}'),
        ('\\textbf{5.2.1 Primary Research Outcomes}', '\\subsubsection{Primary Research Outcomes}'),
        ('\\textbf{5.2.2 Quantitative Performance Metrics}', '\\subsubsection{Quantitative Performance Metrics}'),
        ('\\textbf{5.3 Contribution to Knowledge}', '\\subsection{Contribution to Knowledge}'),
        ('\\textbf{5.3.1 Methodological Contributions}', '\\subsubsection{Methodological Contributions}'),
        ('\\textbf{5.3.2 Clinical and Policy Implications}', '\\subsubsection{Clinical and Policy Implications}'),
        ('\\textbf{5.4 Practical Implications}', '\\subsection{Practical Implications}'),
        ('\\textbf{5.4.1 Implementation Considerations}', '\\subsubsection{Implementation Considerations}'),
        ('\\textbf{5.4.2 Expected Benefits}', '\\subsubsection{Expected Benefits}'),
        ('\\textbf{5.5 Recommendations}', '\\subsection{Recommendations}'),
        ('\\textbf{5.5.1 For Healthcare Providers}', '\\subsubsection{For Healthcare Providers}'),
        ('\\textbf{5.5.2 For Healthcare Policymakers}', '\\subsubsection{For Healthcare Policymakers}'),
        ('\\textbf{5.5.3 For Future Research}', '\\subsubsection{For Future Research}'),
        ('\\textbf{5.6 Study Limitations}', '\\subsection{Study Limitations}'),
        ('\\textbf{5.6.1 Methodological Limitations}', '\\subsubsection{Methodological Limitations}'),
        ('\\textbf{5.6.2 Data Limitations}', '\\subsubsection{Data Limitations}'),
        ('\\textbf{5.7 Future Research Directions}', '\\subsection{Future Research Directions}'),
        ('\\textbf{5.7.1 Immediate Research Priorities}', '\\subsubsection{Immediate Research Priorities}'),
        ('\\textbf{5.7.2 Long-term Research Goals}', '\\subsubsection{Long-term Research Goals}'),
        ('\\textbf{5.8 Final Conclusions}', '\\subsection{Final Conclusions}'),
        # Replace remaining textbf with emph for emphasis
        ('\\textbf{', '\\emph{'),
        # Fix image paths - comment out for now since images may not exist
        ('\\includegraphics[width=0.8\\textwidth]{thesis_outputs/figure_4_2_nigerian_demographics.png}', '% \\includegraphics[width=0.8\\textwidth]{thesis_outputs/figure_4_2_nigerian_demographics.png}'),
        ('\\includegraphics[width=0.9\\textwidth]{thesis_outputs/figure_4_1_waiting_time_comparison.png}', '% \\includegraphics[width=0.9\\textwidth]{thesis_outputs/figure_4_1_waiting_time_comparison.png}'),
    ]
    
    for old, new in replacements:
        clean_content = clean_content.replace(old, new)
    
    with open(clean_file, 'w', encoding='utf-8') as f:
        f.write(clean_content)
    
    print(f"✅ Clean LaTeX file created: {clean_file}")
    return clean_file

def main():
    """Main conversion function"""
    print("📄 LaTeX to DOCX Converter for Chapters 4 & 5")
    print("=" * 50)
    
    # Check if input file exists
    if not os.path.exists('Chapters_4_and_5.tex'):
        print("❌ Input file 'Chapters_4_and_5.tex' not found!")
        return False
    
    # Check if pandoc is installed
    if not check_pandoc():
        print("📦 Attempting to install pandoc...")
        if not install_pandoc():
            print("❌ Please install pandoc manually:")
            print("   Ubuntu/Debian: sudo apt install pandoc")
            print("   macOS: brew install pandoc")
            print("   Windows: Download from https://pandoc.org/installing.html")
            return False
    
    # Create clean LaTeX file
    clean_tex_file = create_clean_tex_file()
    
    # Convert to DOCX
    output_file = 'Chapters_4_and_5.docx'
    if convert_tex_to_docx(clean_tex_file, output_file):
        print(f"\n✅ Conversion completed successfully!")
        print(f"📁 Output file: {os.path.abspath(output_file)}")
        
        # Check file size
        file_size = os.path.getsize(output_file)
        print(f"📊 File size: {file_size:,} bytes ({file_size/1024:.1f} KB)")
        
        # Clean up temporary file
        if os.path.exists(clean_tex_file):
            os.remove(clean_tex_file)
            print(f"🧹 Cleaned up temporary file: {clean_tex_file}")
        
        return True
    else:
        print("❌ Conversion failed!")
        return False

if __name__ == "__main__":
    success = main()
    if success:
        print("\n🎉 Your Chapters 4 & 5 have been converted to DOCX format!")
        print("📖 You can now open 'Chapters_4_and_5.docx' in Microsoft Word")
    else:
        print("\n💡 If conversion failed, you can try:")
        print("   1. Online converters like pandoc.org/try")
        print("   2. Copy-paste the text into Word manually")
        print("   3. Use LaTeX to PDF, then PDF to DOCX conversion")
