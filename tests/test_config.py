from vaidh.config.settings import Settings


def test_settings_resolve_supplied_dataset(tmp_path):
    data_dir = tmp_path / "VAIDH_Agentic_AI_Data_230"
    data_dir.mkdir()
    runtime_dir = tmp_path / "runtime"
    runtime_dir.mkdir()

    settings = Settings(
        project_dir=tmp_path,
        data_dir=data_dir,
        runtime_dir=runtime_dir,
        llm_provider="openai_compatible",
        llm_api_key=None,
        llm_base_url=None,
        llm_model=None,
        llm_temperature=0.1,
        llm_max_tokens=2048,
    )
    assert settings.data_dir == data_dir
    assert settings.validate() == []
