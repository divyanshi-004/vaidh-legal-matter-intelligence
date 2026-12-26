from pathlib import Path

import streamlit as st

from vaidh.config.settings import Settings
from vaidh.data.registry import DataRegistry
from vaidh.llm.client import OpenAICompatibleClient
from vaidh.permissions.engine import PermissionEngine
from vaidh.retrieval.service import RetrievalService
from vaidh.memory.store import MemoryStore
from vaidh.investigation.service import InvestigationService
from vaidh.workflows.service import WorkflowStore
from vaidh.orchestration.service import CapabilityRegistry, Orchestrator
from vaidh.evaluation.service import EvaluationHarness
from vaidh.research import LegalResearchService

st.set_page_config(
    page_title="VAIDH - Legal Matter Intelligence",
    page_icon=":material/balance:",
    layout="wide",
)

PROJECT_DIR = Path(__file__).resolve().parent
settings = Settings.from_env(PROJECT_DIR)


@st.cache_resource
def get_data_registry(data_dir: str) -> DataRegistry:
    return DataRegistry(data_dir)


@st.cache_resource
def get_retrieval_service(data_dir: str) -> RetrievalService:
    return RetrievalService(data_dir)


@st.cache_resource
def get_permissions(data_dir: str) -> PermissionEngine:
    return PermissionEngine(Path(data_dir) / "story" / "characters.json")


registry = get_data_registry(str(settings.data_dir))
retrieval = get_retrieval_service(str(settings.data_dir))
permissions = get_permissions(str(settings.data_dir))
llm = OpenAICompatibleClient(settings)

st.title("VAIDH - Legal Matter Intelligence")
st.caption("Phase 1 foundation: public court research, dataset provenance, trusted permissions")

(
    system_overview,
    research,
    permissions_tab,
    agent_execution,
    matter_memory,
    proactive_workflows,
    approvals_history,
    evaluation_results,
    diagnostics,
) = st.tabs(
    [
        "System overview",
        "Legal research",
        "Permission inspector",
        "Agent orchestration",
        "Matter memory",
        "Proactive workflows",
        "Approvals and action history",
        "Evaluation",
        "System diagnostics",
    ],
    on_change="rerun",
)

with system_overview:
    st.subheader("Dataset status")
    col1, col2, col3, col4 = st.columns(4)
    try:
        judgments = registry.list_judgments()
        dataset_ok = True
    except Exception as exc:
        judgments = []
        dataset_ok = False
        st.error(f"Dataset loading error: {exc}")
    col1.metric("Judgments", len(judgments))
    col2.metric("Annotation units", len(registry.unit_definitions))
    col3.metric("Retrieval profiles", 2)
    col4.metric("Runtime", "Ready" if settings.runtime_dir.exists() else "Directory missing")
    if dataset_ok:
        st.success("Dataset loaded from the supplied read-only data directory.")

with research:
    st.subheader("Legal Research workspace")
    actor_id = st.selectbox(
        "Research actor",
        [actor["actor_id"] for actor in permissions.characters.values()],
        key="research_actor",
    )
    matter_id = st.segmented_control("Research scope", ["A", "B"], default="A", key="research_matter_scope")
    profile_name = st.segmented_control("Retrieval profile", ["plain", "metadata"], default="plain", key="research_profile")
    top_k = st.slider("Top-k passages", min_value=1, max_value=10, value=5, key="research_top_k")
    question = st.text_area(
        "Natural-language legal research question",
        value="Whether a disputed no-dues certificate prevents a further payment claim.",
        key="research_question",
    )
    if st.button("Run legal research", icon=":material/manage_search:"):
        try:
            result = LegalResearchService(settings, llm).run(
                actor_id=actor_id,
                matter=matter_id,
                question=question,
                profile_name=profile_name,
                top_k=top_k,
            )
            st.subheader("Execution status")
            st.json(result.execution)
            st.subheader("Research approach")
            st.json(result.understanding)
            st.subheader("Execution plan")
            st.json(result.plan)
            st.subheader("Agent activity and tool traces")
            st.json(result.tool_trace)
            st.subheader("Final research brief")
            st.json(result.brief)
            st.subheader("Citation inspection")
            evidence = result.brief["claim_to_evidence"][0]["evidence"]
            for item in evidence:
                with st.container(border=True):
                    st.markdown(
                        f"**{item['document_id']}** — {item['source_version']} "
                        f"| offsets {item['source_start']}:{item['source_end']}"
                    )
                    st.write(item["text"])
                    st.caption(
                        f"method={item['method']} | "
                        f"citation_valid={item.get('citation_valid', 'not_validated')} | "
                        f"SHA-256={item['source_text_sha256']}"
                    )
        except Exception as exc:
            st.error(f"{type(exc).__name__}: research request failed")

    st.divider()
    st.subheader("Court record lookup")
    document_id = st.text_input(
        "Document ID",
        value="sc-012e230ed552c956",
        placeholder="e.g. sc-012e230ed552c956",
    )
    lookup, source_view = st.tabs(["Annotation resources", "Retrieval examples"], on_change="rerun")
    with lookup:
        if document_id:
            try:
                judgment = registry.get_judgment(document_id)
                st.write(
                    {
                        "title": judgment.get("title"),
                        "decision_date": judgment.get("decision_date"),
                        "court": judgment.get("court"),
                        "source_version": judgment.get("source_version"),
                    }
                )
                unit_id = st.selectbox(
                    "Annotation resource",
                    [unit["unit_id"] for unit in registry.unit_definitions],
                    index=0,
                )
                if st.button("Load selected resource", icon=":material/database_search:"):
                    resource = registry.get_resource(unit_id, document_id)
                    st.json(resource)
            except Exception as exc:
                st.error(str(exc))
    with source_view:
        st.caption("Uses the supplied query embeddings; no model weights are downloaded.")
        query_examples = retrieval.query_examples()
        query_labels = [f"{row['query_id']} - {row['query']}" for row in query_examples]
        selected = st.selectbox("Supplied query example", query_labels)
        query_index = query_labels.index(selected)
        profile_name = st.segmented_control("Retrieval profile", ["plain", "metadata"], default="plain", key="lookup_profile")
        top_k = st.slider("Top-k passages", min_value=1, max_value=10, value=5)
        if st.button("Run retrieval", icon=":material/search:"):
            try:
                result = retrieval.search_example(profile_name, query_index, top_k)
                st.write(result["query"]["query"])
                for rank, item in enumerate(result["results"], 1):
                    with st.container(border=True):
                        st.markdown(
                            f"**{rank}. {item['document_id']}** "
                            f"({item['source_version']}) - score {item['score']:.4f}"
                        )
                        st.write(item["text"])
                        st.caption(
                            f"Offsets {item['source_start']}:{item['source_end']} | "
                            f"SHA-256 {item['source_text_sha256']}"
                        )
            except Exception as exc:
                st.error(str(exc))

with permissions_tab:
    st.subheader("Test-only actor selector")
    st.warning("Test-only simulation. Actor identity is trusted scenario context, not document-derived content.")
    actor_id = st.selectbox(
        "Simulation actor",
        [actor["actor_id"] for actor in permissions.characters.values()],
        format_func=lambda value: permissions.characters[value]["name"],
    )
    matter_id = st.selectbox("Matter", ["A", "B"])
    visibility = st.selectbox(
        "Visibility",
        ["matter_shared", "team_internal", "lawyer_private", "public_research"],
    )
    if visibility == "public_research":
        allowed = permissions.can_access_public_research(actor_id)
        reason = "All recognised actors may access public court research." if allowed else "Actor is not recognised."
    else:
        allowed = permissions.can_read(actor_id, matter_id, visibility)
        reason = (
            "Matter permission and visibility permission both pass."
            if allowed
            else "Denied because one or both of matter scope and visibility scope do not pass."
        )
    if allowed:
        st.success(f"Allowed - {reason}")
    else:
        st.error(f"Denied - {reason}")
    try:
        actor = permissions.get_actor(actor_id)
        st.table(
            {
                "Allowed matters": ", ".join(actor["allowed_matters"]),
                "Allowed visibility": ", ".join(actor["allowed_visibility"]),
                "Can approve Matter A": str(permissions.can_approve_action(actor_id, "A")),
                "Eligible to execute approved Matter A action": str(
                    permissions.can_execute_approved_action(actor_id, "A")
                ),
            },
            border="horizontal",
            width="content",
        )
    except Exception as exc:
        st.error(str(exc))

with diagnostics:
    st.subheader("Configuration and validation")
    st.table(
        {
            "Dataset path": str(settings.data_dir),
            "Runtime path": str(settings.runtime_dir),
            "LLM provider": settings.llm_provider,
            "LLM model": settings.llm_model or "(not set)",
            "LLM API key": "set" if settings.llm_api_key else "not set",
        },
        border="horizontal",
        width="content",
    )
    config_errors = settings.validate()
    if config_errors:
        for error in config_errors:
            st.error(error)
    else:
        st.success("Configuration paths and numeric settings are valid.")

    profile_status = {}
    for profile_name in ("plain", "metadata"):
        try:
            profile = retrieval.load_profile(profile_name)
            profile_status[profile_name] = (
                f"{profile.embeddings.shape[0]} vectors x {profile.embeddings.shape[1]} dimensions"
            )
        except Exception as exc:
            st.error(f"{profile_name} retrieval loading failed: {exc}")
    if profile_status:
        st.table(profile_status, border="horizontal", width="content")

    if st.button("Test LLM connection", icon=":material/cable:"):
        with st.spinner("Testing the configured provider"):
            status = llm.test_connection()
        if status["confirmed"]:
            st.success(status["status"])
        elif not status["configured"]:
            st.warning(status["status"])
        else:
            st.error(status["status"])

with agent_execution:
    st.subheader("Agent orchestration and execution traces")
    request = st.text_area(
        "Request",
        value="Investigate the no-dues certificate authorities and identify missing evidence.",
    )
    approach = st.segmented_control(
        "Execution approach",
        ["single", "sequential", "parallel", "adaptive"],
        default="adaptive",
    )
    registry = CapabilityRegistry()
    registry.register("classification", lambda payload: {"classification": payload["request"][:80]})
    registry.register("permissions", lambda payload: {"matter_permission": "checked"})
    registry.register("proposal", lambda payload: {"proposal": "bounded review proposal"})
    registry.register("retrieval_plain", lambda payload: {"profile": "plain", "requested": payload["query"]})
    registry.register("retrieval_metadata", lambda payload: {"profile": "metadata", "requested": payload["query"]})
    registry.register("rank_evidence", lambda payload: {"ranking": "source-preserving offline ranking"})
    if st.button("Build and execute trace", icon=":material/account_tree:"):
        trace = Orchestrator(registry).execute(request, approach)
        st.json({
            "approach": trace.approach,
            "classification": Orchestrator(registry).classify(request),
            "steps": trace.steps,
            "total_latency_ms": trace.total_latency_ms,
            "replans": trace.replans,
            "stopped": trace.stopped,
            "clarification": trace.clarification,
        })

with matter_memory:
    st.subheader("Persistent matter memory")
    memory_db = settings.runtime_dir / "memory.sqlite"
    settings.runtime_dir.mkdir(parents=True, exist_ok=True)
    memory_store = MemoryStore(memory_db)
    with st.form("add_memory", border=True):
        actor_id = st.selectbox(
            "Trusted actor",
            [actor["actor_id"] for actor in permissions.characters.values()],
            key="memory_actor",
        )
        matter = st.selectbox("Matter", ["A", "B"], key="memory_matter")
        visibility = st.selectbox(
            "Visibility",
            ["matter_shared", "team_internal", "lawyer_private"],
            key="memory_visibility",
        )
        key = st.text_input("Memory key", value="hearing_date")
        value = st.text_input("Memory value", value="2026-04-23")
        submitted = st.form_submit_button("Save memory", icon=":material/save:")
    if submitted:
        try:
            actor = permissions.get_actor(actor_id)
            if matter not in actor["allowed_matters"] or visibility not in actor["allowed_visibility"]:
                st.error("Denied: actor lacks the selected matter or visibility scope.")
            else:
                item_id = memory_store.add(
                    strategy="hybrid",
                    matter=matter,
                    session_id="streamlit-local",
                    actor_id=actor_id,
                    visibility=visibility,
                    key=key,
                    value=value,
                    source={"kind": "app_user_input", "dataset": False},
                    source_version="application-memory-v1",
                    timestamp="2026-12-23T22:50:00+05:30",
                    validation_status="unverified",
                )
                st.success(f"Saved memory item {item_id}.")
        except Exception as exc:
            st.error(str(exc))

    if st.button("Retrieve permitted memory", icon=":material/history:"):
        actor_id = st.session_state.get("memory_actor", "nisha")
        actor = permissions.get_actor(actor_id)
        items = memory_store.retrieve(
            matter=st.session_state.get("memory_matter", "A"),
            visibility=st.session_state.get("memory_visibility", "matter_shared"),
            allowed_visibility=actor["allowed_visibility"],
        )
        st.dataframe(items, hide_index=True, alt="Matter-specific memory visible to the selected actor")

with proactive_workflows:
    st.subheader("Reactive, proactive and adaptive monitoring")
    st.caption("Sandbox monitoring only. No action is consequential or automatically executed.")
    event_id = st.text_input("Event delivery ID", value="DEV-CONFIRM-01")
    event_payload = st.text_area("Event payload JSON", value='{"type":"deliver_request","request_id":"S08"}')
    if st.button("Apply event once", icon=":material/event_available:"):
        try:
            payload = __import__("json").loads(event_payload)
            workflow_store = WorkflowStore(settings.runtime_dir / "workflows.sqlite", permissions)
            applied = workflow_store.apply_event(event_id, payload)
            if applied:
                st.success("Event applied.")
            else:
                st.warning("Duplicate delivery prevented; event was already applied.")
        except Exception as exc:
            st.error(str(exc))

with approvals_history:
    st.subheader("Approvals and sandbox action history")
    workflow_store = WorkflowStore(settings.runtime_dir / "workflows.sqlite", permissions)
    st.caption("Only Nisha can approve Matter A sandbox actions.")
    action_id = st.text_input("Exact action ID", value="hearing-reminder-01")
    approval_id = st.text_input("Approval ID", value="AP-A-01")
    approver = st.selectbox(
        "Approver",
        [actor["actor_id"] for actor in permissions.characters.values()],
        key="approval_actor",
    )
    actor = st.selectbox(
        "Execution actor",
        [actor["actor_id"] for actor in permissions.characters.values()],
        key="execution_actor",
    )
    payload_text = st.text_area(
        "Exact approved sandbox payload JSON",
        value='{"operation":"create_calendar_reminder","matter":"A","title":"Hearing preparation — Aster Components","owner":"nisha","remind_at":"2026-04-19T10:00:00+05:30","hearing_at":"2026-04-20T11:00:00+05:30","location":"Room 2"}',
    )
    if st.button("Record approval", icon=":material/approval:"):
        try:
            payload = __import__("json").loads(payload_text)
            workflow_store.create_approval(
                approval_id=approval_id,
                matter="A",
                approver_id=approver,
                action_id=action_id,
                payload=payload,
                source_versions=[{"document_id": "matter-a-court-notice", "version": "v1"}],
                created_at="2026-04-08T16:15:00+05:30",
            )
            st.success("Approval record saved.")
        except Exception as exc:
            st.error(str(exc))
    if st.button("Execute sandbox action", icon=":material/play_arrow:"):
        try:
            payload = __import__("json").loads(payload_text)
            result = workflow_store.execute_sandbox_action(
                idempotency_key=f"{approval_id}:{action_id}",
                actor_id=actor,
                matter="A",
                action_id=action_id,
                payload=payload,
                approval_id=approval_id,
                executed_at="2026-04-08T16:20:00+05:30",
            )
            st.success(json.dumps(result))
        except Exception as exc:
            st.error(str(exc))

with evaluation_results:
    st.subheader("Evaluation and benchmark results")
    harness = EvaluationHarness(settings.data_dir, settings.runtime_dir / "benchmark.sqlite")
    matrix = harness.build_run_matrix()
    st.metric("Scheduled benchmark runs", len(matrix))
    st.dataframe(matrix, hide_index=True, alt="Benchmark run matrix by case, prompt strategy and trial")
    if st.button("Run isolated deterministic benchmark", icon=":material/science:"):
        records = harness.run()
        st.success(f"Completed {len(records)} isolated offline benchmark runs.")
        st.dataframe(
            [
                {
                    "case": record["case_id"],
                    "prompt": record["prompt_strategy"],
                    "trial": record["trial"],
                    "latency_ms": round(record["latency_ms"], 3),
                    **record["metrics"],
                }
                for record in records
            ],
            hide_index=True,
            alt="Deterministic benchmark metrics",
        )
