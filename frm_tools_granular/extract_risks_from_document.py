import re

DEFAULT_RISK_KEYWORDS = [
    "failure", "breach", "loss", "vulnerability", "threat",
    "outage", "non-compliance", "incident", "disruption", "error",
    "fraud", "attack", "damage", "shortage", "default",
    "bankruptcy", "litigation", "violation", "exposure", "hazard"
]

def extract_risks_from_document_text(document_text: str, keywords: list = None) -> list:
    """
    Extracts potential risk statements from a document text based on keywords.
    This is a basic implementation using simple keyword matching.

    Args:
        document_text (str): The text content of the document.
        keywords (list, optional): A list of keywords to search for. 
                                   Defaults to DEFAULT_RISK_KEYWORDS.

    Returns:
        list: A list of dictionaries containing identified risk statements and their context.
    """
    if keywords is None:
        keywords = DEFAULT_RISK_KEYWORDS
    
    identified_risk_statements = []
    # Simple sentence splitting, can be improved with NLP libraries
    sentences = re.split(r'(?<!\w\.\w.)(?<![A-Z][a-z]\.)(?<=\.|\?|\!)\s', document_text)
    
    for idx, sentence in enumerate(sentences):
        sentence_clean = sentence.strip()
        if not sentence_clean:
            continue
            
        for keyword in keywords:
            if keyword.lower() in sentence_clean.lower():
                identified_risk_statements.append({
                    "sentence_index": idx + 1,
                    "matched_keyword": keyword,
                    "statement": sentence_clean,
                    "sentence_length": len(sentence_clean)
                })
                break # Move to next sentence once a keyword is found
                
    print(f"✓ Scanned document. Found {len(identified_risk_statements)} potential risk statements based on {len(keywords)} keywords.")
    return identified_risk_statements

if __name__ == "__main__":
    print("=== Risk Extraction from Document Tool ===\n")
    
    # Example 1: Sample document
    print("--- Extracting Risks from Document Text ---")
    sample_document = """
    Project Alpha experienced a significant system failure last quarter. This led to data loss for several clients.
    We must address this vulnerability immediately. There is also a threat of non-compliance with new regulations.
    The recent server outage caused major disruption to our operations. An internal audit found an error in reporting.
    Overall project success is good and customer satisfaction remains high.
    The company faces exposure to market volatility. A potential data breach could damage our reputation.
    """
    
    risks = extract_risks_from_document_text(sample_document)
    if risks:
        print(f"\nPotential Risk Statements Found ({len(risks)} items):")
        for i, risk_info in enumerate(risks, 1):
            print(f"\n  {i}. [Keyword: '{risk_info['matched_keyword']}']")
            print(f"     Statement: {risk_info['statement']}")
            print(f"     Position: Sentence #{risk_info['sentence_index']}")
    
    # Example 2: Custom keywords
    print("\n\n--- Using Custom Keywords ---")
    custom_keywords = ["budget overrun", "delay", "cost increase", "timeline"]
    sample_report = """
    The project is facing a potential budget overrun of 15%. 
    Any further delay will impact delivery to the client.
    We need to monitor cost increase carefully.
    Overall, the team is performing well.
    The timeline needs to be revised.
    """
    
    risks_custom = extract_risks_from_document_text(sample_report, custom_keywords)
    if risks_custom:
        print(f"\nPotential Risk Statements Found (custom keywords) ({len(risks_custom)} items):")
        for i, risk_info in enumerate(risks_custom, 1):
            print(f"\n  {i}. [Keyword: '{risk_info['matched_keyword']}']")
            print(f"     {risk_info['statement']}")
    
    # Example 3: Empty document
    print("\n\n--- Testing with Empty Document ---")
    empty_risks = extract_risks_from_document_text("")
    print(f"Risks found in empty document: {len(empty_risks)}")
    
    # Example 4: Document with no risks
    print("\n--- Testing with Document Without Risk Keywords ---")
    clean_document = "The project is progressing smoothly. All milestones have been achieved. Team morale is high."
    no_risks = extract_risks_from_document_text(clean_document)
    if not no_risks:
        print("✓ No risk indicators found in this document.")
    else:
        print(f"Found {len(no_risks)} potential risk statements.")
