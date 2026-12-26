from types import SimpleNamespace

from vaidh.config.settings import Settings
from vaidh.llm.client import OpenAICompatibleClient
from vaidh.research import LegalResearchService


DATA = Settings.from_env().data_dir


def test_mocked_research_plan_executes_through_retrieval():
    response = SimpleNamespace(
        output_text='{"research_objective":"Find evidence","matter_scope":"public_research","legal_concepts":["payment"],"required_information":["claims"],"expected_evidence":["passages"],"subtasks":[{"task_id":"search_plain","tool":"search_judgments","profile":"plain","query":"disputed payment claim","dependencies":[]},{"task_id":"validate","tool":"validate_citations","profile":"plain","query":"disputed payment claim","dependencies":["search_plain"]}]}',
        usage=SimpleNamespace(input_tokens=20, output_tokens=30, total_tokens=50),
        model="mock-model",
        id="resp_mock",
    )
    settings = Settings(
        project_dir=Settings.from_env().project_dir,
        data_dir=DATA,
        runtime_dir=Settings.from_env().runtime_dir,
        llm_provider="openai_compatible",
        llm_api_key="test-key",
        llm_base_url="https://example.invalid/v1",
        llm_model="mock-model",
        llm_temperature=0.1,
        llm_max_tokens=2048,
    )
    provider = SimpleNamespace(responses=SimpleNamespace(create=lambda **kwargs: response))
    llm = OpenAICompatibleClient(settings, provider_client=provider)
    result = LegalResearchService(settings, llm).run(
        actor_id="kavya",
        matter="A",
        question="disputed payment claim",
        profile_name="plain",
        top_k=3,
    )
    assert result.execution["mode"] == "live_llm"
    assert result.execution["usage"]["total_tokens"] == 100
    assert [step["tool"] for step in result.plan] == ["search_judgments", "validate_citations"]
    assert result.brief["claim_to_evidence"][0]["evidence"]
