import re
from dataclasses import dataclass, field
from typing import Optional, Set, List

@dataclass
class ParsedLeadData:
    company: Optional[str] = None
    contact_handles: List[str] = field(default_factory=list)
    where_met: Optional[str] = None
    collab_idea: Optional[str] = None
    relationship_role: Optional[str] = None
    tags: Set[str] = field(default_factory=set)

def parse_lead_note(note_text: str, message_text: str = "") -> ParsedLeadData:
    """
    Deterministically parses the lead note and message text.
    """
    if not note_text:
        return ParsedLeadData()

    # Normalize segments
    segments = [s.strip() for s in note_text.split('/') if s.strip()]
    
    company: Optional[str] = None
    contact_handles_set: Set[str] = set()
    where_met: Optional[str] = None
    collab_idea: Optional[str] = None
    relationship_role: Optional[str] = None
    tags: Set[str] = set()

    # Pass 1: Segment analysis
    for segment in segments:
        lower_seg = segment.lower()
        
        if lower_seg.startswith("met:"):
            where_met = segment[4:].strip()
        elif lower_seg.startswith("collab:"):
            collab_idea = segment[7:].strip()
        elif lower_seg.startswith("role:"):
            relationship_role = segment[5:].strip()
        else:
            # Check for handles in segment
            handles_in_segment = re.findall(r'(@\w+)', segment)
            if handles_in_segment:
                for h in handles_in_segment:
                    contact_handles_set.add(f"tg:{h}")
            else:
                # If it's not a key:value and has no handles, treat as company if company is empty
                if not company:
                    company = segment

    # Pass 2: Regex extraction from full texts
    combined_text = f"{note_text}\n{message_text}"
    
    # Extract TG usernames
    # Pattern: @ followed by 3+ chars (alphanum or underscore)
    # Exclude email-like patterns (user@domain) - simplistic approach: ensure whitespace or start
    # But simple regex is requested.
    tg_usernames = re.findall(r'(?<![\w\.])@([a-zA-Z0-9_]{3,})', combined_text)
    for u in tg_usernames:
        contact_handles_set.add(f"tg:@{u}")

    # Extract Emails
    emails = re.findall(r'[\w\.-]+@[\w\.-]+\.\w+', combined_text)
    for e in emails:
        contact_handles_set.add(f"email:{e}")

    # Extract URLs
    urls = re.findall(r'https?://(?:[-\w.]|(?:%[\da-fA-F]{2}))+[^\s]*', combined_text)
    for u in urls:
        contact_handles_set.add(f"url:{u}")

    # Extract Tags
    # Pattern: # followed by alphanum/underscore
    found_tags = re.findall(r'#([a-zA-Z0-9_]+)', combined_text)
    for t in found_tags:
        tags.add(t.lower())

    return ParsedLeadData(
        company=company,
        contact_handles=list(contact_handles_set),
        where_met=where_met,
        collab_idea=collab_idea,
        relationship_role=relationship_role,
        tags=tags
    )

