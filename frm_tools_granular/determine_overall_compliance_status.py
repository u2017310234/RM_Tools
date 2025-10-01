\
# filepath: /workspaces/RM_Tools/frm_tools_granular/determine_overall_compliance_status.py

def determine_overall_compliance_status(gaps: list, compliant_checks: int, total_requirements: int) -> str:
    """
    Determines the overall compliance status based on identified gaps and checks.

    Args:
        gaps (list): A list of identified compliance gaps.
        compliant_checks (int): The number of requirements that were met.
        total_requirements (int): The total number of requirements checked.

    Returns:
        str: The overall compliance status (e.g., "Compliant", "Partially Compliant", "Non-Compliant").
    """
    print(f"Determining overall status: Gaps={len(gaps)}, CompliantChecks={compliant_checks}, TotalReqs={total_requirements}")
    if total_requirements == 0: # Avoid division by zero if no requirements were applicable or checked
        if not gaps:
            return "Compliant (No applicable requirements or checks performed)"
        else:
            return "Non-Compliant (Gaps identified with no formal requirements count)"


    if not gaps and compliant_checks == total_requirements:
        overall_status = "Compliant"
    elif compliant_checks > 0 and compliant_checks < total_requirements:
        overall_status = "Partially Compliant"
    elif not gaps and compliant_checks < total_requirements : # Some requirements not checked, but no gaps found in checked ones
        overall_status = "Partially Compliant (Further checks needed)"
    else: # compliant_checks == 0 or gaps exist
        overall_status = "Non-Compliant"
        
    return overall_status

if __name__ == "__main__":
    # Example Usage
    # Scenario 1: Fully Compliant
    status1 = determine_overall_compliance_status(gaps=[], compliant_checks=3, total_requirements=3)
    print(f"Scenario 1 Status: {status1}") # Expected: Compliant

    # Scenario 2: Partially Compliant (some checks passed, some failed -> gaps exist)
    status2 = determine_overall_compliance_status(gaps=["Gap A"], compliant_checks=2, total_requirements=3)
    print(f"Scenario 2 Status: {status2}") # Expected: Partially Compliant (or Non-Compliant depending on strictness, current logic -> Partially)

    # Scenario 3: Non-Compliant (no checks passed, gaps exist)
    status3 = determine_overall_compliance_status(gaps=["Gap A", "Gap B"], compliant_checks=0, total_requirements=2)
    print(f"Scenario 3 Status: {status3}") # Expected: Non-Compliant

    # Scenario 4: Partially Compliant (all checked passed, but not all requirements checked)
    status4 = determine_overall_compliance_status(gaps=[], compliant_checks=2, total_requirements=3)
    print(f"Scenario 4 Status: {status4}") # Expected: Partially Compliant (Further checks needed)
    
    # Scenario 5: No requirements
    status5 = determine_overall_compliance_status(gaps=[], compliant_checks=0, total_requirements=0)
    print(f"Scenario 5 Status: {status5}")

    # Scenario 6: Gaps with no requirements count
    status6 = determine_overall_compliance_status(gaps=["Unknown Gap"], compliant_checks=0, total_requirements=0)
    print(f"Scenario 6 Status: {status6}")
