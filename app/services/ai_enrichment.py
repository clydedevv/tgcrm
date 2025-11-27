import json
from typing import Optional
from app.config import settings
from app.telegram.parsing import ParsedLeadData

def enrich_lead_with_ai(
    message_text: str,
    note: str,
    parsed: ParsedLeadData
) -> ParsedLeadData:
    """
    Enriches the parsed lead data using an LLM if enabled.
    """
    if not settings.ENABLE_AI_ENRICHMENT or not settings.AI_API_KEY:
        return parsed

    # Stub for actual API call logic
    # In a real implementation, you'd use openai or anthropic client here.
    
    # Construct prompt
    prompt = f"""
    Extract CRM fields from the following texts.
    
    Message:
    "{message_text}"
    
    Note:
    "{note}"
    
    Current extracted info:
    Company: {parsed.company}
    Met: {parsed.where_met}
    Role: {parsed.relationship_role}
    Collab: {parsed.collab_idea}
    Handles: {parsed.contact_handles}
    Tags: {parsed.tags}
    
    Return STRICT JSON with keys: company, where_met, collab_idea, relationship_role, contact_handles (list), tags (list).
    Only fill missing or clearly better info.
    """

    # Here we would call the API. 
    # For the sake of this MVP repo, we will print to log and return unchanged
    # or simulate a response if you want to test "mock" AI.
    
    print(f"[AI Enrichment] Calling {settings.AI_PROVIDER} (model: {settings.AI_MODEL}) with prompt length {len(prompt)}")
    
    # SIMULATION:
    # response_json_str = call_llm(prompt)
    # response_data = json.loads(response_json_str)
    
    # Merging logic (stubbed):
    # if not parsed.company and response_data.get("company"):
    #     parsed.company = response_data["company"]
    # ... merge lists ...
    
    return parsed

