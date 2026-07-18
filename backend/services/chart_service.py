import json
import re
from typing import Tuple, List, Dict, Any

def extract_charts_from_text(text: str) -> Tuple[str, List[Dict[str, Any]]]:
    """
    Finds and extracts any ```json { "chart": ... } ``` blocks in the text response.
    Cleans up the text by removing the raw JSON code blocks and returns:
    - cleaned_text (str): The text without the JSON code blocks.
    - charts (list): List of parsed chart dictionaries.
    """
    charts = []
    
    # Pattern to match ```json ... ``` blocks
    pattern = r"```json\s*(\{[\s\S]*?\})\s*```"
    matches = re.finditer(pattern, text)
    
    # We will reconstruct the text excluding the json blocks
    cleaned_text = ""
    last_idx = 0
    
    for match in matches:
        # Append text up to this block
        cleaned_text += text[last_idx:match.start()]
        last_idx = match.end()
        
        json_str = match.group(1)
        try:
            parsed = json.loads(json_str)
            # Support both direct chart object or nested in "chart" key
            if "chart" in parsed:
                charts.append(parsed["chart"])
            elif "type" in parsed and "data" in parsed:
                charts.append(parsed)
        except Exception as e:
            # If it's invalid JSON, keep it in the text so user can see it or debug
            cleaned_text += match.group(0)
            print(f"Failed to parse chart JSON: {e}")
            
    # Append remaining text
    cleaned_text += text[last_idx:]
    
    # Secondary check: what if the agent outputs chart JSON without the markdown code blocks?
    # Usually the agent puts it in markdown. The regex above covers that.
    
    # Clean up empty lines or double spaces left behind
    cleaned_text = re.sub(r'\n{3,}', '\n\n', cleaned_text).strip()
    
    return cleaned_text, charts
