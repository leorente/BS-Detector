# Skill: Create Agent

## Description
Create a new agent class for the BS Detector pipeline with proper structure, Pydantic models, and integration with the orchestrator.

## When to Use
- When adding a new specialized agent to the pipeline (e.g., new fact checker, citation analyzer)
- When implementing a new verification step in the legal document analysis workflow
- When extending the multi-agent architecture with additional capabilities

## Steps
1. **Define the Agent's Responsibility**: Clearly specify what the agent does (single responsibility principle)
2. **Create Pydantic Models**: Add input/output schemas in `models/schemas.py`
3. **Implement Agent Class**: Create `agents/new_agent.py` with LLM integration
4. **Update Orchestrator**: Add the agent to `pipeline/orchestrator.py` and expose as tool
5. **Add Tests**: Create unit tests in `tests/test_new_agent.py`
6. **Update Eval Harness**: If needed, extend `evals/` for new agent evaluation

## Template Structure

### Agent Class Template
```python
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from llm import call_llm_json, get_model
from models.schemas import InputModel, OutputModel

SYSTEM_PROMPT = """[Detailed system prompt for the agent]"""

class NewAgent:
    def run(self, input_data: InputModel) -> OutputModel:
        # Implementation using call_llm_json
        pass
```

### Orchestrator Integration
- Add agent instance to Pipeline.__init__
- Add tool definition to TOOLS list
- Add dispatch case in _dispatch method

## Best Practices
- Use structured JSON outputs via Pydantic
- Include validation criteria in orchestrator prompts
- Follow existing naming conventions
- Test with both valid and edge-case inputs