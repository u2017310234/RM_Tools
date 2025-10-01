\
# filepath: /workspaces/RM_Tools/frm_tools_granular/get_regulation_definition.py

# Sample database, in a real scenario, this would be more extensive or external
REGULATIONS_DATABASE_SAMPLE = {
    "GDPR": {
        "name": "General Data Protection Regulation",
        "requirements": [
            "Data minimization principle",
            "Consent for data processing",
            "Data breach notification within 72 hours",
            "Right to be forgotten"
        ],
        "source": "EU Legislation"
    },
    "SOX": {
        "name": "Sarbanes-Oxley Act",
        "requirements": [
            "Internal controls over financial reporting (ICFR)",
            "CEO/CFO certification of financial statements",
            "Independent audit committee"
        ],
        "source": "US Legislation"
    }
}

def get_regulation_definition(regulation_id: str, regulations_db: dict) -> dict:
    """
    Retrieves the definition and requirements for a specific regulation from a given database.

    Args:
        regulation_id (str): The ID of the regulation (e.g., "GDPR", "SOX").
        regulations_db (dict): A dictionary containing regulation details.

    Returns:
        dict: The details of the regulation if found, otherwise an error dictionary.
    """
    print(f"Fetching definition for regulation ID: {regulation_id}")
    if regulation_id in regulations_db:
        return regulations_db[regulation_id]
    else:
        return {"error": f"Regulation ID '{regulation_id}' not found in the database."}

if __name__ == "__main__":
    # Example Usage
    gdpr_def = get_regulation_definition("GDPR", REGULATIONS_DATABASE_SAMPLE)
    print("\\nGDPR Definition:")
    if "error" in gdpr_def:
        print(gdpr_def["error"])
    else:
        for key, value in gdpr_def.items():
            print(f"- {key.replace('_', ' ').title()}: {value}")

    sox_def = get_regulation_definition("SOX", REGULATIONS_DATABASE_SAMPLE)
    print("\\nSOX Definition:")
    if "error" in sox_def:
        print(sox_def["error"])
    else:
        for key, value in sox_def.items():
            print(f"- {key.replace('_', ' ').title()}: {value}")
    
    unknown_def = get_regulation_definition("HIPAA", REGULATIONS_DATABASE_SAMPLE)
    print("\\nHIPAA Definition:")
    if "error" in unknown_def:
        print(unknown_def["error"])
    else:
        for key, value in unknown_def.items():
            print(f"- {key.replace('_', ' ').title()}: {value}")
