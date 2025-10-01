\
# filepath: /workspaces/RM_Tools/frm_tools_granular/check_sox_specific_compliance.py

def check_sox_specific_compliance(current_practices: dict, sox_requirements_list: list) -> tuple[list, int]:
    """
    Checks an organization's current practices against specific SOX requirements.

    Args:
        current_practices (dict): A dictionary of the organization's current practices.
                                  Example: {"icfr_documented": True, ...}
        sox_requirements_list (list): A list of SOX requirement strings (for informational purposes).

    Returns:
        tuple[list, int]: A tuple containing a list of identified compliance gaps (strings)
                          and the count of compliant checks.
    """
    gaps = []
    compliant_checks = 0
    
    print(f"Checking SOX specific compliance for practices: {current_practices}")

    # Check 1: ICFR Documented
    if not current_practices.get("icfr_documented", False):
        gaps.append("SOX Gap: Internal Controls for Financial Reporting (ICFR) not documented.")
    else:
        compliant_checks += 1

    # Check 2: CEO/CFO Certification
    if not current_practices.get("financials_certified_by_ceo_cfo", False):
        gaps.append("SOX Gap: Financial statements not certified by CEO/CFO.")
    else:
        compliant_checks += 1

    # Check 3: Independent Audit Committee Members (example threshold: 3)
    if current_practices.get("audit_committee_independent_members", 0) < 3:
        gaps.append(f"SOX Gap: Insufficient independent members in audit committee (Found: {current_practices.get('audit_committee_independent_members', 0)}, Required: 3).")
    else:
        compliant_checks += 1
        
    print(f"SOX compliant checks: {compliant_checks}, Gaps found: {len(gaps)}")
    return gaps, compliant_checks

if __name__ == "__main__":
    # Example Usage
    sample_practices_compliant_sox = {
        "icfr_documented": True,
        "financials_certified_by_ceo_cfo": True,
        "audit_committee_independent_members": 3
    }
    sox_reqs = [
        "Internal controls over financial reporting (ICFR)",
        "CEO/CFO certification of financial statements",
        "Independent audit committee (min 3 members)"
    ]

    gaps_sox, checks_sox = check_sox_specific_compliance(sample_practices_compliant_sox, sox_reqs)
    print("\\nSOX Check (Compliant Scenario):")
    print(f"- Compliant Checks: {checks_sox}")
    if gaps_sox:
        print("- Identified Gaps:")
        for gap in gaps_sox:
            print(f"  - {gap}")
    else:
        print("- No Gaps Identified.")

    sample_practices_gaps_sox = {
        "icfr_documented": False,
        "financials_certified_by_ceo_cfo": True,
        "audit_committee_independent_members": 1
    }
    gaps_sox_2, checks_sox_2 = check_sox_specific_compliance(sample_practices_gaps_sox, sox_reqs)
    print("\\nSOX Check (Scenario with Gaps):")
    print(f"- Compliant Checks: {checks_sox_2}")
    if gaps_sox_2:
        print("- Identified Gaps:")
        for gap in gaps_sox_2:
            print(f"  - {gap}")
    else:
        print("- No Gaps Identified.")
