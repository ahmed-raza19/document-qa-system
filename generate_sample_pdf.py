"""
Generate a sample PDF document for testing the Document QA system.
"""

from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas


def create_sample_pdf(filename="sample_document.pdf"):
    c = canvas.Canvas(filename, pagesize=letter)
    width, height = letter

    # Title
    c.setFont("Helvetica-Bold", 24)
    c.drawString(50, height - 50, "Company Annual Report 2024")

    # Content
    c.setFont("Helvetica", 12)
    y = height - 100
    line_height = 16

    content = [
        "EXECUTIVE SUMMARY",
        "",
        "This annual report outlines the key achievements and financial performance",
        "of our organization for the fiscal year 2024. Our company has experienced",
        "significant growth with a 35% increase in revenue compared to 2023.",
        "",
        "KEY ACHIEVEMENTS",
        "",
        "- Expanded operations to 15 new markets across Asia and Europe",
        "- Launched 8 new product lines with strong customer adoption",
        "- Increased employee headcount by 250 staff members",
        "- Achieved carbon neutrality across all facilities",
        "- Invested $50 million in research and development",
        "",
        "FINANCIAL HIGHLIGHTS",
        "",
        "Total Revenue: $450 million (up 35% from prior year)",
        "Net Income: $85 million (19% profit margin)",
        "Operating Expenses: $312 million",
        "R&D Investment: $50 million",
        "Capital Expenditure: $30 million",
        "",
        "SUBMISSION DEADLINE",
        "",
        "All quarterly reports must be submitted by the 15th of each month.",
        "Annual reports are due by March 31st of the following year.",
        "Late submissions will incur a penalty of $5000 per day.",
        "",
        "MANAGEMENT TEAM",
        "",
        "Chief Executive Officer: John Smith",
        "Chief Financial Officer: Sarah Johnson",
        "Chief Technology Officer: Michael Chen",
        "Chief Marketing Officer: Emma Williams",
        "",
        "CONTACT INFORMATION",
        "",
        "For inquiries, please contact our investor relations team:",
        "Email: investors@company.com",
        "Phone: +1-800-555-0123",
        "Office: 123 Business Park Ave, San Francisco, CA 94102",
    ]

    for line in content:
        if y < 50:
            c.showPage()
            y = height - 50
            c.setFont("Helvetica", 12)

        if line.isupper() and line:
            c.setFont("Helvetica-Bold", 13)
        else:
            c.setFont("Helvetica", 12)

        c.drawString(50, y, line)
        y -= line_height

    c.save()
    print(f"Sample PDF created: {filename}")


if __name__ == "__main__":
    create_sample_pdf()
