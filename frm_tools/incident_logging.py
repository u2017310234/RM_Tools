\
import datetime
import uuid

# Placeholder for incident log storage. In a real system, this would be a database.
INCIDENT_LOG_DATABASE = []

def log_risk_incident(
    incident_type: str, 
    description: str, 
    severity: str, 
    financial_impact: float = 0.0, 
    affected_systems: list = None,
    reporter: str = "System"
) -> str:
    """
    Logs a new risk incident into the system.

    Args:
        incident_type (str): Type of incident (e.g., "DataBreach", "SystemOutage", "Fraud").
        description (str): Detailed description of the incident.
        severity (str): Severity level (e.g., "Low", "Medium", "High", "Critical").
        financial_impact (float, optional): Estimated financial impact. Defaults to 0.0.
        affected_systems (list, optional): List of affected systems or assets. Defaults to None.
        reporter (str, optional): Who reported the incident. Defaults to "System".

    Returns:
        str: The unique ID assigned to the logged incident.
    """
    incident_id = str(uuid.uuid4()) # Generate a unique ID for the incident
    timestamp = datetime.datetime.now().isoformat()

    if affected_systems is None:
        affected_systems = []

    incident_record = {
        "incident_id": incident_id,
        "timestamp": timestamp,
        "incident_type": incident_type,
        "description": description,
        "severity": severity,
        "financial_impact_usd": financial_impact,
        "affected_systems": affected_systems,
        "status": "Open", # Initial status
        "reporter": reporter
    }
    
    INCIDENT_LOG_DATABASE.append(incident_record)
    print(f"Logging incident: Type='{incident_type}', Severity='{severity}', Reporter='{reporter}'")
    return incident_id

def get_incident_details(incident_id: str) -> dict:
    """
    Retrieves details for a specific logged incident.
    """
    print(f"Fetching details for incident ID: {incident_id}")
    for record in INCIDENT_LOG_DATABASE:
        if record["incident_id"] == incident_id:
            return record
    return {"error": f"Incident with ID '{incident_id}' not found."}

if __name__ == "__main__":
    # Example Usage
    incident1_id = log_risk_incident(
        incident_type="SystemOutage",
        description="Main trading platform offline due to hardware failure.",
        severity="Critical",
        financial_impact=50000.00,
        affected_systems=["TradingPlatform", "OrderManagementSystem"],
        reporter="OpsTeamLead"
    )
    print(f"Logged Incident ID: {incident1_id}")

    incident2_id = log_risk_incident(
        incident_type="MinorDataLeak",
        description="Non-sensitive customer email list inadvertently exposed.",
        severity="Medium",
        financial_impact=1000.00,
        affected_systems=["MarketingDB"],
        reporter="MarketingAnalyst"
    )
    print(f"Logged Incident ID: {incident2_id}")

    print("\\nDetails for Incident 1:")
    details1 = get_incident_details(incident1_id)
    if "error" not in details1:
        for key, value in details1.items():
            print(f"- {key.replace('_', ' ').title()}: {value}")
    else:
        print(details1["error"])
        
    print(f"\\nCurrent Incident Log Count: {len(INCIDENT_LOG_DATABASE)}")
