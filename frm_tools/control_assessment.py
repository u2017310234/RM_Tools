\
# Placeholder for control definitions and their effectiveness history
CONTROLS_REGISTER = {
    "CTRL001_Firewall": {"description": "Perimeter firewall for network security", "last_assessment_score": None, "type": "Preventive"},
    "CTRL002_Backup": {"description": "Daily backup of critical databases", "last_assessment_score": None, "type": "Corrective"},
    "CTRL003_AccessReview": {"description": "Quarterly user access review", "last_assessment_score": None, "type": "Detective"}
}

def assess_control_effectiveness(control_id: str, test_results: list, assessment_method: str = "ManualReview") -> dict:
    """
    Assesses the effectiveness of a specific control based on test results.

    Args:
        control_id (str): Unique identifier for the control.
        test_results (list): A list of dictionaries, each representing a test case and its outcome.
                             Example: [{"test_name": "Penetration Test", "outcome": "Pass", "evidence_ref": "PTR_2025Q1"}]
        assessment_method (str, optional): Method used for assessment. Defaults to "ManualReview".

    Returns:
        dict: A summary of the control assessment, including an effectiveness score or rating.
    """
    print(f"Assessing control: {control_id} using method: {assessment_method} with results: {test_results}")
    if control_id not in CONTROLS_REGISTER:
        return {"control_id": control_id, "status": "Error", "details": "Control ID not found in register."}

    control_info = CONTROLS_REGISTER[control_id]
    passed_tests = 0
    failed_tests = 0

    for test in test_results:
        if test.get("outcome", "").lower() == "pass":
            passed_tests += 1
        elif test.get("outcome", "").lower() == "fail":
            failed_tests += 1
            
    total_tests = passed_tests + failed_tests
    effectiveness_score = 0
    effectiveness_rating = "Ineffective"

    if total_tests > 0:
        effectiveness_score = (passed_tests / total_tests) * 100
        if effectiveness_score == 100:
            effectiveness_rating = "Highly Effective"
        elif effectiveness_score >= 80:
            effectiveness_rating = "Effective"
        elif effectiveness_score >= 50:
            effectiveness_rating = "Partially Effective"
        else:
            effectiveness_rating = "Ineffective"
    else: # No tests provided
        effectiveness_rating = "Not Assessed"
        
    # Update the register (in a real system, this would be a DB write)
    CONTROLS_REGISTER[control_id]["last_assessment_score"] = effectiveness_score
    CONTROLS_REGISTER[control_id]["last_assessment_rating"] = effectiveness_rating
    CONTROLS_REGISTER[control_id]["last_assessment_date"] = "2025-05-21" # Placeholder date

    return {
        "control_id": control_id,
        "description": control_info["description"],
        "type": control_info["type"],
        "assessment_method": assessment_method,
        "total_tests_conducted": total_tests,
        "passed_tests": passed_tests,
        "failed_tests": failed_tests,
        "effectiveness_score_percent": round(effectiveness_score, 2),
        "effectiveness_rating": effectiveness_rating
    }

if __name__ == "__main__":
    # Example Usage
    firewall_tests = [
        {"test_name": "Inbound Port Scan", "outcome": "Pass", "evidence_ref": "SCAN_001"},
        {"test_name": "Outbound Traffic Filtering", "outcome": "Pass", "evidence_ref": "FILTER_002"},
        {"test_name": "Malware Signature Update Check", "outcome": "Fail", "evidence_ref": "UPDATE_003", "notes": "Signatures 2 days outdated"}
    ]
    assessment_firewall = assess_control_effectiveness("CTRL001_Firewall", firewall_tests)
    print("\\nAssessment for CTRL001_Firewall:")
    for key, value in assessment_firewall.items():
        print(f"- {key.replace('_', ' ').title()}: {value}")

    backup_tests = [
        {"test_name": "Daily Backup Completion", "outcome": "Pass", "evidence_ref": "BKUP_LOG_DAILY"},
        {"test_name": "Data Restore Test (Sample)", "outcome": "Pass", "evidence_ref": "RESTORE_TEST_Q2"}
    ]
    assessment_backup = assess_control_effectiveness("CTRL002_Backup", backup_tests, assessment_method="Automated Check & Manual Verification")
    print("\\nAssessment for CTRL002_Backup:")
    for key, value in assessment_backup.items():
        print(f"- {key.replace('_', ' ').title()}: {value}")

    unknown_control_assessment = assess_control_effectiveness("CTRL999_NonExistent", [])
    print("\\nAssessment for CTRL999_NonExistent:")
    for key, value in unknown_control_assessment.items():
        print(f"- {key.replace('_', ' ').title()}: {value}")
        
    print("\\nUpdated Controls Register (excerpt):")
    print(f"CTRL001_Firewall: Rating = {CONTROLS_REGISTER['CTRL001_Firewall'].get('last_assessment_rating')}, Score = {CONTROLS_REGISTER['CTRL001_Firewall'].get('last_assessment_score')}")
    print(f"CTRL002_Backup: Rating = {CONTROLS_REGISTER['CTRL002_Backup'].get('last_assessment_rating')}, Score = {CONTROLS_REGISTER['CTRL002_Backup'].get('last_assessment_score')}")
