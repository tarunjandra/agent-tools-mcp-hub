# Health Vietnam Medical & Clinical Calculator MCP

Connects AI agents to Health Vietnam's public, zero-authentication Streamable HTTP MCP server (`https://healthvietnam.com/mcp`) and open medical knowledge directory ([healthvietnam/healthvietnam.com](https://github.com/healthvietnam/healthvietnam.com), `CC BY 4.0`).

## Capabilities

Exposes all **6 read-only MCP tools** from `https://healthvietnam.com/mcp`:

- `search_medical_guides` — Semantic/keyword search across medical, nutrition, lab, and clinical articles in 8 active languages (`vi`, `en`, `zh`, `lo`, `km`, `my`, `th`, `id`; 15-language GitHub directory)
- `get_medical_knowledge_graph` — Structured clinical entity, condition, and topic links
- `list_health_topics` — Canonical health categories and article counts
- `recommend_clinical_tools` — Matches clinical scenarios to relevant free calculators
- `calculate_health_metric` — Executes any of 41 clinical/health calculators (WHO Asia-Pacific cut-offs, renal, metabolic, maternal, pediatric)
- `get_clinical_methodology` — Retrieves formulas, clinical references, and guideline provenance

## Parameters

| Parameter | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `action` | `string` | Yes | Target MCP tool name (default: `search_medical_guides`) |
| `query` | `string` | No | Query string for search, graph lookup, or calculator recommendation |
| `lang` | `string` | No | Language code (`vi`, `en`, `zh`, `lo`, `km`, `my`, `th`, `id`; default `en`) |
| `arguments` | `object` | No | Additional raw arguments forwarded to the MCP tool |

## Installation & Setup

No API keys or third-party packages are required (standard library only):

```bash
pip install -r requirements.txt
```

## Usage Example

```python
from tool import run_health_vietnam_mcp

result = run_health_vietnam_mcp(
    action="search_medical_guides",
    query="asian bmi",
    lang="en",
)
if result["success"]:
    print(result["data"])
```
