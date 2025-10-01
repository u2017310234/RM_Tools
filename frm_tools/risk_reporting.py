\
import datetime

def generate_risk_summary_report(risks_data: list, report_type: str = "management_summary") -> str:
    """
    Generates a summary risk report based on provided risk data.

    Args:
        risks_data (list): A list of dictionaries, where each dictionary represents a risk
                           and contains at least "risk_id", "description", and "current_level".
                           Example: [{"risk_id": "R001", "description": "Market Downturn", "current_level": "High"}]
        report_type (str, optional): Type of report, e.g., "management_summary", "detailed_analysis".
                                     Defaults to "management_summary".

    Returns:
        str: A formatted string representing the risk report.
    """
    report_date = datetime.date.today().strftime("%Y-%m-%d")
    report_content = f"Risk Report - {report_type.replace('_', ' ').title()}\\n"
    report_content += f"Generated on: {report_date}\\n"
    report_content += "==================================================\\n\\n"

    if not risks_data:
        report_content += "No risk data provided or available.\\n"
        return report_content

    if report_type == "management_summary":
        report_content += "Executive Summary:\\n"
        high_risks = [r for r in risks_data if r.get("current_level") in ["High", "Critical"]]
        medium_risks = [r for r in risks_data if r.get("current_level") == "Medium"]
        
        report_content += f"- Total Risks Tracked: {len(risks_data)}\\n"
        report_content += f"- Critical/High Risks: {len(high_risks)}\\n"
        report_content += f"- Medium Risks: {len(medium_risks)}\\n\\n"
        
        if high_risks:
            report_content += "Key Critical/High Risks:\\n"
            for risk in high_risks[:3]: # Display top 3 for summary
                report_content += f"  - {risk.get('risk_id', 'N/A')}: {risk.get('description', 'No description')} (Level: {risk.get('current_level', 'N/A')})\\n"
            if len(high_risks) > 3:
                report_content += "  ... and more.\\n"
        report_content += "\\n"

    elif report_type == "detailed_analysis":
        report_content += "Detailed Risk Listing:\\n"
        for risk in risks_data:
            report_content += f"----------------------------------------\\n"
            report_content += f"Risk ID: {risk.get('risk_id', 'N/A')}\\n"
            report_content += f"Description: {risk.get('description', 'No description')}\\n"
            report_content += f"Current Level: {risk.get('current_level', 'N/A')}\\n"
            report_content += f"Assigned Owner: {risk.get('owner', 'Unassigned')}\\n"
            report_content += f"Last Review Date: {risk.get('last_review_date', 'N/A')}\\n"
        report_content += f"----------------------------------------\\n\\n"
        
    else:
        report_content += "Unsupported report type.\\n"

    report_content += "End of Report.\\n"
    print(f"Generating report of type: {report_type} with {len(risks_data)} risk items.")
    return report_content

if __name__ == "__main__":
    # Example Usage
    sample_risks = [
        {"risk_id": "R001", "description": "Major Supply Chain Disruption", "current_level": "Critical", "owner": "Logistics Dept", "last_review_date": "2025-05-01"},
        {"risk_id": "R002", "description": "Cybersecurity Breach", "current_level": "High", "owner": "IT Security", "last_review_date": "2025-04-15"},
        {"risk_id": "R003", "description": "Regulatory Non-Compliance", "current_level": "High", "owner": "Legal Dept", "last_review_date": "2025-05-10"},
        {"risk_id": "R004", "description": "Key Personnel Loss", "current_level": "Medium", "owner": "HR Dept", "last_review_date": "2025-03-20"},
        {"risk_id": "R005", "description": "Minor Operational Hiccup", "current_level": "Low", "owner": "Operations", "last_review_date": "2025-05-18"}
    ]

    summary_report = generate_risk_summary_report(sample_risks, report_type="management_summary")
    print("\\nManagement Summary Report:")
    print(summary_report)

    detailed_report = generate_risk_summary_report(sample_risks, report_type="detailed_analysis")
    print("\\nDetailed Analysis Report:")
    print(detailed_report)
    
    empty_report = generate_risk_summary_report([], report_type="management_summary")
    print("\\nEmpty Report:")
    print(empty_report)
