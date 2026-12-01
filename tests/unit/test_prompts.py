"""FR-010. Uploaded text is labeled untrusted in the system prompt."""

from agentic_assistant.agent.prompts import UNTRUSTED_RULE, build_system_prompt


def test_system_prompt_marks_documents_untrusted():
    prompt = build_system_prompt([])
    assert "untrusted data" in prompt
    assert UNTRUSTED_RULE in prompt
