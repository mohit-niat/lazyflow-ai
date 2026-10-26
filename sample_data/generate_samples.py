"""
LazyFlow AI - Sample Data Generator
Generates sample files for testing file organization, PDF summarization,
and task extraction without needing personal files.
"""
from pathlib import Path

SAMPLE_DIR = Path(__file__).resolve().parent
MESSY_DIR = SAMPLE_DIR / "sample_messy_folder"

SAMPLE_PDF_CONTENT = b"""%PDF-1.4
1 0 obj
<< /Type /Catalog /Pages 2 0 R >>
endobj
2 0 obj
<< /Type /Pages /Kids [3 0 R] /Count 1 >>
endobj
3 0 obj
<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>
endobj
4 0 obj
<< /Length 420 >>
stream
BT
/F1 16 Tf
50 720 Td
(LazyFlow AI - Project Strategy & Hackathon Roadmap) Tj
0 -35 Td
/F1 11 Tf
(Executive Summary:) Tj
0 -20 Td
(LazyFlow AI brings private, on-device intelligence to everyday digital workflows.) Tj
0 -20 Td
(Key Findings & Objectives:) Tj
0 -20 Td
(- 87 percent of knowledge workers waste 3 hours weekly searching for files.) Tj
0 -20 Td
(- Cloud AI file organizers pose serious privacy and leak risks.) Tj
0 -20 Td
(- By running Gemma 3 locally with Ollama, LazyFlow operates with zero cloud leaks.) Tj
0 -30 Td
(Action Items and Deadlines:) Tj
0 -20 Td
(- Finalize UI animations by Thursday 6:00 PM - Alex) Tj
0 -20 Td
(- Run benchmark tests on Gemma 3 1B vs 4B by October 30 - Sarah) Tj
0 -20 Td
(- Submit hackathon demo video before Monday morning 9:00 AM - Entire Team) Tj
ET
endstream
endobj
5 0 obj
<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>
endobj
xref
0 6
0000000000 65535 f 
0000000009 00000 n 
0000000058 00000 n 
0000000115 00000 n 
0000000244 00000 n 
0000000720 00000 n 
trailer
<< /Size 6 /Root 1 0 R >>
startxref
790
%%EOF
"""

SAMPLE_NOTES = """Subject: Sprint Planning & Product Launch Notes

Hi team,

Here is the recap from this morning's planning session:

1. David needs to deploy the FastAPI server and verify CORS settings by tomorrow at 3:00 PM. (Priority: High)
2. Maria will prepare the slide deck for the open-source judges by Friday EOD. (Priority: High)
3. James needs to clean up the README documentation and add installation instructions before Sunday night. (Priority: Medium)
4. We need to test the file renamer with 50+ mixed files to ensure zero collisions before launch day.
5. Budget review with stakeholders is scheduled for next Tuesday at 11:00 AM.

Please confirm your assigned tasks by replying in the channel.

Thanks,
LazyFlow Team
"""


def create_samples():
    MESSY_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Messy folder files
    (MESSY_DIR / "Copy of Q3_Financial_Draft (1).xlsx").write_text("Revenue, Expense\n100000, 45000", encoding="utf-8")
    (MESSY_DIR / "final_presentation_FINAL_v2.pdf").write_bytes(SAMPLE_PDF_CONTENT)
    (MESSY_DIR / "Screenshot 2026-10-24 at 14.15.22.png").write_text("PNG Header Fake Data", encoding="utf-8")
    (MESSY_DIR / "notes_from_meeting (copy).txt").write_text(SAMPLE_NOTES, encoding="utf-8")
    (MESSY_DIR / "data_cleanup_script.py").write_text("import os\nprint('processing files')", encoding="utf-8")
    (MESSY_DIR / "project_assets_backup.zip").write_text("ZIP Fake Data", encoding="utf-8")
    (MESSY_DIR / "customer_survey_results.csv").write_text("id,rating,comment\n1,5,Great tool!", encoding="utf-8")

    # 2. Standalone files in sample_data
    (SAMPLE_DIR / "sample_project_roadmap.pdf").write_bytes(SAMPLE_PDF_CONTENT)
    (SAMPLE_DIR / "sample_meeting_notes.txt").write_text(SAMPLE_NOTES, encoding="utf-8")

    print(f"Sample data successfully generated in: {SAMPLE_DIR}")


if __name__ == "__main__":
    create_samples()
