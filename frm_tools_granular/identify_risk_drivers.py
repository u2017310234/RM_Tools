
# Example: A very simple database of known risk-driver relationships
# In a real system, this would be more complex, possibly using graph databases or ontologies.
KNOWN_RISK_DRIVER_PATTERNS = {
    "IT001": ["aging hardware", "lack of maintenance", "power surge", "cooling system failure"], 
    "IT002": ["unpatched software", "weak passwords", "phishing attacks", "insider threat", "outdated antivirus"], 
    "FIN001": ["economic downturn", "borrower's poor financial health", "industry decline", "geopolitical instability"],
    "FIN002": ["geopolitical events", "interest rate changes", "inflation surprises", "market speculation"],
    "HR001": ["inadequate compensation", "poor work-life balance", "lack of career development", "management issues"],
    "LEG001": ["unclear regulations", "insufficient training", "lack of oversight", "changing legal landscape"]
}

# Example: Historical incident data that might imply drivers
HISTORICAL_INCIDENTS_DB = [
    {"incident_id": "INC001", "risk_id_triggered": "IT001", "observed_factors": ["power surge", "old server"]},
    {"incident_id": "INC002", "risk_id_triggered": "IT002", "observed_factors": ["phishing email clicked", "outdated antivirus"]},
    {"incident_id": "INC003", "risk_id_triggered": "IT001", "observed_factors": ["cooling system failure", "old server"]},
    {"incident_id": "INC004", "risk_id_triggered": "FIN001", "observed_factors": ["economic recession", "client bankruptcy"]},
    {"incident_id": "INC005", "risk_id_triggered": "HR001", "observed_factors": ["better job offer", "lack of recognition"]},
]

def identify_risk_drivers(risk_id: str, 
                          known_driver_patterns: dict = None, 
                          historical_incidents: list = None) -> list:
    """
    Identifies potential drivers for a given risk ID based on known patterns and historical data.

    Args:
        risk_id (str): The unique identifier of the risk.
        known_driver_patterns (dict, optional): A dictionary where keys are risk_ids and 
                                                values are lists of known driver descriptions.
                                                Defaults to KNOWN_RISK_DRIVER_PATTERNS.
        historical_incidents (list, optional): A list of dictionaries, where each dictionary
                                               represents a past incident and includes 'risk_id_triggered'
                                               and 'observed_factors'. Defaults to HISTORICAL_INCIDENTS_DB.

    Returns:
        list: A list of unique potential driver descriptions for the specified risk.
    """
    if known_driver_patterns is None:
        known_driver_patterns = KNOWN_RISK_DRIVER_PATTERNS
    if historical_incidents is None:
        historical_incidents = HISTORICAL_INCIDENTS_DB
        
    potential_drivers = set()

    # 1. Check known driver patterns
    pattern_count = 0
    if risk_id in known_driver_patterns:
        for driver in known_driver_patterns[risk_id]:
            potential_drivers.add(driver)
            pattern_count += 1
        print(f"✓ Found {pattern_count} drivers from known patterns for risk '{risk_id}'.")

    # 2. Analyze historical incidents for this risk_id
    historical_drivers_found = 0
    incident_count = 0
    if historical_incidents:
        for incident in historical_incidents:
            if incident.get("risk_id_triggered") == risk_id:
                incident_count += 1
                factors = incident.get("observed_factors", [])
                for factor in factors:
                    if factor not in potential_drivers:
                        historical_drivers_found += 1
                    potential_drivers.add(factor)
                    
    if incident_count > 0:
         print(f"✓ Analyzed {incident_count} historical incident(s), found {historical_drivers_found} additional unique driver(s) for risk '{risk_id}'.")

    if not potential_drivers:
        print(f"⚠ No specific drivers identified for risk '{risk_id}' from provided sources.")
        return []
        
    print(f"✓ Total unique potential drivers identified for risk '{risk_id}': {len(potential_drivers)}")
    return sorted(list(potential_drivers))

if __name__ == "__main__":
    print("=== Risk Driver Identification Tool ===\n")
    
    # Example 1: IT001 - System outage
    print("--- Identifying Risk Drivers for IT001 (System Outage) ---")
    drivers_it001 = identify_risk_drivers("IT001")
    if drivers_it001:
        print(f"\nPotential drivers for IT001 ({len(drivers_it001)} items):")
        for i, driver in enumerate(drivers_it001, 1):
            print(f"  {i}. {driver}")
    
    # Example 2: IT002 - Data breach
    print("\n\n--- Identifying Risk Drivers for IT002 (Data Breach) ---")
    drivers_it002 = identify_risk_drivers("IT002")
    if drivers_it002:
        print(f"\nPotential drivers for IT002 ({len(drivers_it002)} items):")
        for i, driver in enumerate(drivers_it002, 1):
            print(f"  {i}. {driver}")
    
    # Example 3: FIN001 - Credit default
    print("\n\n--- Identifying Risk Drivers for FIN001 (Credit Default) ---")
    drivers_fin001 = identify_risk_drivers("FIN001")
    if drivers_fin001:
        print(f"\nPotential drivers for FIN001 ({len(drivers_fin001)} items):")
        for i, driver in enumerate(drivers_fin001, 1):
            print(f"  {i}. {driver}")
    
    # Example 4: Unknown risk
    print("\n\n--- Identifying Risk Drivers for RISK_XYZ (Unknown Risk) ---")
    drivers_unknown_risk = identify_risk_drivers("RISK_XYZ")
    if not drivers_unknown_risk:
        print("No drivers found for unknown risk ID.")
    
    # Example 5: Custom data sources
    print("\n\n--- Using Custom Data Sources ---")
    custom_patterns = {
        "CUSTOM_RISK_001": ["factor A", "factor B", "factor C"]
    }
    custom_history = [
        {"incident_id": "INCX", "risk_id_triggered": "CUSTOM_RISK_001", "observed_factors": ["factor C", "factor D"]},
        {"incident_id": "INCY", "risk_id_triggered": "CUSTOM_RISK_001", "observed_factors": ["factor E"]},
    ]
    drivers_custom = identify_risk_drivers("CUSTOM_RISK_001", 
                                          known_driver_patterns=custom_patterns, 
                                          historical_incidents=custom_history)
    if drivers_custom:
        print(f"\nPotential drivers for CUSTOM_RISK_001 ({len(drivers_custom)} items):")
        for i, driver in enumerate(drivers_custom, 1):
            print(f"  {i}. {driver}")
