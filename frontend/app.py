import streamlit as st
import json
import sys
import tempfile
import uuid

from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

st.set_page_config(
    page_title="PolicyLens AI",
    page_icon="📊",
    layout="wide"
)

DATA_DIR = PROJECT_ROOT / "data"
REPORT_DIR = PROJECT_ROOT / "reports"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

st.title("PolicyLens AI")
st.caption("Multi-Agent Policy Intelligence and Legislative Analysis")

# --------------------------------------------------
# DOCUMENT PROCESSING
# --------------------------------------------------

def extract_uploaded_document(uploaded_file):

    from backend.services.document_processing import process_document

    suffix = Path(uploaded_file.name).suffix.lower()

    with tempfile.NamedTemporaryFile(
        suffix=suffix,
        delete=False
    ) as temp_file:

        temp_file.write(uploaded_file.getvalue())
        temp_path = Path(temp_file.name)

    try:
        processed = process_document(
            str(temp_path),
            ocr=True
        )

        extracted_text = processed.get("full_text", "")

        if not extracted_text.strip():
            raise ValueError(
                f"No readable text extracted from {uploaded_file.name}"
            )

        return extracted_text, processed

    finally:
        temp_path.unlink(missing_ok=True)

# --------------------------------------------------


# DASHBOARD UPLOAD METADATA
def save_dashboard_upload_metadata(uploaded_file, processed):
    from backend.database import record_document_upload
    from backend.logging_config import get_logger

    logger = get_logger(__name__)
    document_id = str(uuid.uuid4())

    try:
        record_document_upload(
            document_id=document_id,
            filename=uploaded_file.name,
            file_type=Path(uploaded_file.name).suffix.lower().lstrip("."),
            file_size_bytes=len(uploaded_file.getvalue()),
            total_words=int(processed.get("total_words", 0)),
            total_chunks=int(processed.get("total_chunks", 0))
        )
        return document_id
    except Exception:
        logger.exception("Dashboard metadata save failed.")
        return None

# EXISTING SAVED DATA
# --------------------------------------------------

def load_json(path):

    if path.exists():
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception as e:
            st.warning(f"Could not read {path.name}: {e}")

    return {}

intelligence = load_json(
    DATA_DIR / "intelligence_outputs" /
    "sample_policy_intelligence.json"
)

evidence = load_json(
    DATA_DIR / "evidence_outputs" /
    "sample_policy_evidence.json"
)

comparison = load_json(
    DATA_DIR / "comparison_outputs" /
    "sample_policy_comparison.json"
)

qa = load_json(
    DATA_DIR / "qa_outputs" /
    "sample_policy_qa.json"
)

# --------------------------------------------------
# SESSION STATE
# --------------------------------------------------

session_defaults = {
    "workflow_result": None,
    "intelligence_result": None,
    "workflow_filename": None,
    "report_paths": {},
    "document_text": "",
    "second_document_text": "",
    "semantic_index": None,
    "qa_result": None,
    "qa_question": "",
    "document_processing_summary": None,
    "external_evidence_result": None
}

for key, value in session_defaults.items():

    if key not in st.session_state:
        st.session_state[key] = value

# --------------------------------------------------
# NAVIGATION
# --------------------------------------------------

page = st.sidebar.radio(
    "Navigation",
    [
        "Overview",
        "Run Analysis",
        "Policy Intelligence",
        "Evidence Verification",
        "Comparative Analysis",
        "Interactive Q&A",
        "Reports"
    ]
)

# --------------------------------------------------
# OVERVIEW
# --------------------------------------------------

if page == "Overview":

    st.header("Project Overview")

    result = st.session_state.workflow_result

    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Intelligence Data",
        "Available" if result or intelligence or st.session_state.get("intelligence_result") else "Missing"
    )

    col2.metric(
        "Evidence Data",
        "Available" if result or evidence else "Missing"
    )

    col3.metric(
        "Comparison Data",
        "Available" if result or comparison else "Missing"
    )

    col4.metric(
        "Q&A Data",
        "Available" if st.session_state.qa_result or qa else "Missing"
    )


    # --------------------------------------------------
    # SPECIALIST INTELLIGENCE DASHBOARD
    # --------------------------------------------------

    st.divider()
    st.subheader("Specialist Intelligence Dashboard")

    specialist_dashboard_fields = [
        ("Executive Summary", "executive_summary"),
        ("Policy Objectives", "policy_objectives"),
        ("Key Provisions", "key_provisions"),
        ("Policy Themes", "policy_themes"),
        ("Economic Impact", "economic_impact"),
        ("Social Impact", "social_impact"),
        ("Strengths and Weaknesses", "strengths_weaknesses"),
        ("Risk Assessment", "risk_assessment"),
        ("Bias Assessment", "bias_assessment"),
        ("SDG Alignment", "sdg_alignment"),
        ("Implementation Challenges", "implementation_challenges"),
        ("Monitoring Indicators", "monitoring_indicators"),
        ("Priority Recommendations", "priority_recommendations")
    ]

    specialist_dashboard_result = st.session_state.get(
        "intelligence_result"
    )

    specialist_results_path = (
        DATA_DIR / "intelligence_outputs"
        / "extended_specialist_results.json"
    )

    if not isinstance(specialist_dashboard_result, dict) or not any(
        str(value).strip()
        for value in specialist_dashboard_result.values()
        if value is not None
    ):
        specialist_dashboard_result = load_json(
            specialist_results_path
        )

        if specialist_dashboard_result:
            st.session_state.intelligence_result = (
                specialist_dashboard_result
            )
            st.success("Saved specialist analysis loaded successfully.")

    if (
        isinstance(specialist_dashboard_result, dict)
        and any(
            str(specialist_dashboard_result.get(field, "")).strip()
            for _, field in specialist_dashboard_fields
        )
    ):
        specialist_dashboard_data = [
            (label, len(str(specialist_dashboard_result.get(field, "")).strip()))
            for label, field in specialist_dashboard_fields
            if str(specialist_dashboard_result.get(field, "")).strip()
        ]

        completed_agents = len(specialist_dashboard_data)
        total_characters = sum(
            count for _, count in specialist_dashboard_data
        )

        metric1, metric2, metric3 = st.columns(3)
        metric1.metric(
            "Completed Specialist Agents",
            f"{completed_agents}/13"
        )
        metric2.metric(
            "Total Analysis Output",
            f"{total_characters:,} characters"
        )
        metric3.metric(
            "Analysis Coverage",
            f"{completed_agents / 13 * 100:.0f}%"
        )

        if specialist_dashboard_data:
            import pandas as pd

            chart_data = pd.DataFrame(
                specialist_dashboard_data,
                columns=["Specialist", "Output Characters"]
            ).set_index("Specialist")

            st.markdown("**Specialist Output Distribution**")
            st.bar_chart(
                chart_data,
                use_container_width=True
            )
            st.caption(
                "Chart compares generated output volume, not analytical quality."
            )
        else:
            st.info("No specialist outputs are available yet.")
    else:
        st.info(
            "Run Extended Policy Intelligence from the Policy Intelligence "
            "page to populate this dashboard."
        )

    st.subheader("System Status")

    try:
        from backend.database import (
            get_database_status,
            get_upload_dashboard_summary
        )

        db_status = get_database_status()
        upload_summary = get_upload_dashboard_summary()

        col_status, col_uploads = st.columns(2)

        with col_status:
            if db_status.get("status") == "connected":
                st.success("Metadata database connected.")
            else:
                st.warning("Metadata database unavailable.")

        with col_uploads:
            st.metric(
                "Recorded Document Uploads",
                upload_summary.get("total_uploads", 0)
            )

        recent = upload_summary.get("recent_uploads", [])

        if recent:
            with st.expander("Recent Upload History"):
                st.dataframe(
                    recent,
                    use_container_width=True,
                    hide_index=True
                )
        else:
            st.caption("No upload history available.")

    except Exception as error:
        st.warning(f"System status unavailable: {type(error).__name__}")

    st.divider()

    st.subheader("PolicyLens AI")

    st.write(
        "An AI-powered policy analysis platform that processes "
        "policy documents, evaluates their provisions, reviews "
        "evidence, compares policies, and generates recommendations."
    )

    if result:

        st.success("Live policy analysis is available.")

        st.write(
            "Current document:",
            st.session_state.workflow_filename
        )

        if st.session_state.semantic_index:

            st.caption(
                f"Semantic search ready: "
                f"{st.session_state.semantic_index['vector_count']} "
                f"document chunks indexed."
            )

    else:

        st.info("Upload a policy document to begin a new analysis.")

# --------------------------------------------------
# RUN ANALYSIS
# --------------------------------------------------

elif page == "Run Analysis":

    st.header("Run Policy Analysis")

    st.write(
        "Upload a primary policy document. You can optionally "
        "upload a second policy for comparative analysis."
    )

    st.info(
        "Supported formats: PDF, DOCX and TXT. "
        "Scanned PDFs are processed using OCR."
    )

    policy_file = st.file_uploader(
        "Upload Primary Policy",
        type=["pdf", "docx", "txt"],
        key="primary_policy"
    )

    second_policy_file = st.file_uploader(
        "Upload Second Policy for Comparison (Optional)",
        type=["pdf", "docx", "txt"],
        key="second_policy"
    )

    if st.button(
        "Run AI Policy Analysis",
        type="primary",
        disabled=policy_file is None
    ):

        try:

            from backend.workflow import build_policy_workflow

            with st.spinner("Extracting primary policy document..."):

                primary_text, primary_metadata = (
                    extract_uploaded_document(policy_file)
                )

            primary_upload_id = save_dashboard_upload_metadata(
                policy_file, primary_metadata
            )

            second_text = ""

            if second_policy_file is not None:

                with st.spinner("Extracting second policy document..."):

                    second_text, second_metadata = (
                        extract_uploaded_document(second_policy_file)
                    )

                second_upload_id = save_dashboard_upload_metadata(
                    second_policy_file, second_metadata
                )

                second_upload_id = save_dashboard_upload_metadata(
                    second_policy_file, second_metadata
                )

            if not primary_text.strip():

                st.error("The primary policy document is empty.")
                st.stop()

            initial_state = {
                "filename": policy_file.name,
                "document_text": primary_text,
                "second_policy_text": second_text,
                "processing_summary": "",
                "policy_analysis": "",
                "stakeholder_impact": "",
                "evidence_review": "",
                "comparative_analysis": "",
                "recommendations": "",
                "report_draft": ""
            }

            with st.spinner(
                "Running the seven AI agents. Please wait..."
            ):

                workflow = build_policy_workflow()
                result = workflow.invoke(initial_state)

            required_fields = [
                "processing_summary",
                "policy_analysis",
                "stakeholder_impact",
                "evidence_review",
                "comparative_analysis",
                "recommendations",
                "report_draft"
            ]

            missing = [
                field for field in required_fields
                if not str(result.get(field, "")).strip()
            ]

            st.session_state.workflow_result = result
            st.session_state.workflow_filename = policy_file.name
            st.session_state.document_text = primary_text
            st.session_state.second_document_text = second_text
            st.session_state.report_paths = {}
            st.session_state.qa_result = None
            st.session_state.qa_question = ""
            st.session_state.semantic_index = None
            st.session_state.external_evidence_result = None
            st.session_state.document_processing_summary = {
                "primary": primary_metadata,
                "secondary": (
                    second_metadata
                    if second_policy_file is not None
                    else None
                )
            }

            st.success("Policy analysis workflow completed!")

            st.metric(
                "Successful Agent Outputs",
                f"{len(required_fields) - len(missing)}/7"
            )

            if missing:

                st.warning(
                    "Some workflow outputs are empty: "
                    + ", ".join(missing)
                )

            # Build semantic index for interactive Q&A.
            with st.spinner(
                "Building semantic search index for policy Q&A..."
            ):

                from backend.services.semantic_retrieval import (
                    build_semantic_index
                )

                semantic_index = build_semantic_index(
                    document_text=primary_text,
                    filename=policy_file.name
                )

                st.session_state.semantic_index = semantic_index

            st.success(
                f"Semantic search ready. "
                f"{semantic_index['vector_count']} chunks indexed."
            )

        except Exception as e:

            st.error(
                f"Policy analysis failed: {type(e).__name__}: {e}"
            )

    result = st.session_state.workflow_result

    if result:

        st.divider()
        st.subheader("Latest Analysis Results")

        st.write(
            "Document:",
            st.session_state.workflow_filename
        )

        st.success("Live workflow results are ready.")

        if st.session_state.semantic_index:

            st.caption(
                "Semantic Q&A index: "
                f"{st.session_state.semantic_index['vector_count']} chunks"
            )

        st.write(
            "You can view the results using the navigation menu."
        )

# --------------------------------------------------
# POLICY INTELLIGENCE
# --------------------------------------------------

elif page == "Policy Intelligence":

    st.header("Policy Intelligence")

    result = st.session_state.workflow_result

    if result:

        st.subheader("Policy Analysis")
        st.markdown(result.get("policy_analysis", ""))

        st.subheader("Stakeholder Impact")
        st.markdown(result.get("stakeholder_impact", ""))

        st.subheader("Recommendations")
        st.markdown(result.get("recommendations", ""))

        with st.expander("Document Processing Summary"):

            st.text(result.get("processing_summary", ""))

        with st.expander("Complete Report Draft"):

            st.markdown(result.get("report_draft", ""))

    elif intelligence:

        st.info("Showing previously saved intelligence results.")
        st.json(intelligence)

    else:

        st.info("No policy intelligence results are available yet.")

    # --------------------------------------------------
    # EXTENDED SPECIALIST POLICY INTELLIGENCE
    # --------------------------------------------------

    st.divider()
    st.subheader("Extended Policy Intelligence")
    st.caption(
        "Run 13 specialist agents for deeper policy analysis."
    )

    document_text = st.session_state.get("document_text", "")
    second_text = st.session_state.get("second_document_text", "")

    if st.button(
        "Run Extended Policy Intelligence",
        type="primary",
        disabled=not bool(document_text.strip()),
        key="run_extended_policy_intelligence"
    ):
        try:
            import importlib
            import backend.agents.policy_intelligence as policy_intelligence_module
            import backend.intelligence_workflow as intelligence_workflow_module

            # Reload agents first, then rebuild workflow imports
            importlib.reload(policy_intelligence_module)
            intelligence_workflow_module = importlib.reload(
                intelligence_workflow_module
            )

            build_intelligence_workflow = (
                intelligence_workflow_module.build_intelligence_workflow
            )

            extended_input = {
                "filename": st.session_state.get(
                    "workflow_filename", "Uploaded policy"
                ),
                "document_text": document_text,
                "second_policy_text": second_text
            }

            with st.spinner(
                "Running the 13 specialist intelligence agents..."
            ):
                extended_result = (
                    build_intelligence_workflow().invoke(extended_input)
                )

            st.session_state.intelligence_result = extended_result

            # Persist specialist results for future dashboard sessions
            specialist_results_path = (
                DATA_DIR / "intelligence_outputs"
                / "extended_specialist_results.json"
            )
            specialist_results_path.parent.mkdir(
                parents=True, exist_ok=True
            )
            with open(
                specialist_results_path, "w", encoding="utf-8"
            ) as result_file:
                json.dump(
                    extended_result,
                    result_file,
                    ensure_ascii=False,
                    indent=2,
                    default=str
                )
            st.success("Extended policy intelligence completed.")
            st.rerun()

        except Exception as error:
            st.error(
                f"Extended analysis failed: "
                f"{type(error).__name__}: {error}"
            )

    extended_result = st.session_state.get("intelligence_result")

    if extended_result:
        st.subheader("Specialist Analysis Results")

        specialist_sections = [
            ("Executive Summary", "executive_summary"),
            ("Policy Objectives", "policy_objectives"),
            ("Key Provisions", "key_provisions"),
            ("Policy Themes", "policy_themes"),
            ("Economic Impact", "economic_impact"),
            ("Social Impact", "social_impact"),
            ("Strengths and Weaknesses", "strengths_weaknesses"),
            ("Risk Assessment", "risk_assessment"),
            ("Bias Assessment", "bias_assessment"),
            ("SDG Alignment", "sdg_alignment"),
            ("Implementation Challenges", "implementation_challenges"),
            ("Monitoring Indicators", "monitoring_indicators"),
            ("Priority Recommendations", "priority_recommendations")
        ]

        for heading, field in specialist_sections:
            content = extended_result.get(field, "")
            if content and str(content).strip():
                with st.expander(
                    heading,
                    expanded=field in (
                        "executive_summary",
                        "policy_themes",
                        "economic_impact",
                        "social_impact"
                    )
                ):
                    st.markdown(str(content))

# --------------------------------------------------
# EVIDENCE VERIFICATION
# --------------------------------------------------

elif page == "Evidence Verification":

    st.header("Evidence Verification")

    result = st.session_state.workflow_result
    document_text = st.session_state.document_text

    st.subheader("Initial AI Evidence Review")

    if result:
        st.markdown(result.get("evidence_review", ""))
    elif evidence:
        st.info("Showing previously saved evidence results.")
        st.json(evidence)
    else:
        st.info("No initial evidence review is available yet.")

    st.divider()
    st.subheader("External Evidence Verification")

    st.write(
        "Search external sources, assess policy claims, "
        "identify evidence gaps and flag claims requiring human review."
    )

    if not document_text:
        st.info("Upload and process a policy document first.")
    else:
        st.caption(
            "Current document: "
            + str(st.session_state.workflow_filename or "Uploaded policy")
        )

        if st.button(
            "Run External Verification",
            type="primary",
            key="run_external_verification"
        ):
            try:
                from backend.evidence_workflow import build_evidence_workflow

                evidence_input = {
                    "filename": (
                        st.session_state.workflow_filename or "Uploaded policy"
                    ),
                    "document_text": document_text,
                    "phase4_analysis": result or {}
                }

                with st.spinner(
                    "Extracting claims, searching external sources "
                    "and verifying evidence. This may take a few minutes..."
                ):
                    external_result = (
                        build_evidence_workflow().invoke(evidence_input)
                    )

                st.session_state.external_evidence_result = external_result
                st.success("External evidence verification completed.")

            except Exception as error:
                st.error(
                    f"External verification failed: "
                    f"{type(error).__name__}: {error}"
                )

        external_result = st.session_state.external_evidence_result

        if external_result:
            claims = external_result.get("claims", [])
            verified = external_result.get("verified_claims", [])
            gaps = external_result.get("evidence_gaps", [])
            search_results = external_result.get("search_results", [])

            statuses = [
                item.get("status", "unverified")
                for item in verified
            ]

            st.divider()
            st.subheader("Verification Overview")

            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Claims Extracted", len(claims))
            col2.metric("Claims Assessed", len(verified))
            col3.metric("Search Results", len(search_results))
            col4.metric("Evidence Gaps", len(gaps))

            st.subheader("Verification Status")

            status_counts = [
                ("Supported", statuses.count("supported")),
                ("Partially Supported", statuses.count("partially_supported")),
                ("Contradicted", statuses.count("contradicted")),
                ("Unverified", statuses.count("unverified"))
            ]

            columns = st.columns(4)
            for column, (label, count) in zip(columns, status_counts):
                column.metric(label, count)

            st.subheader("Verified Claims")

            if verified:
                for index, item in enumerate(verified, 1):
                    status = item.get("status", "unverified")
                    claim = item.get("claim", "Claim unavailable")

                    with st.expander(
                        f"{index}. [{status.replace('_', ' ').title()}] {claim}"
                    ):
                        st.write(
                            item.get("verification_explanation", "")
                        )
                        st.write(
                            "**Human review required:**",
                            "Yes" if item.get("requires_human_review", True)
                            else "No"
                        )
                        st.write(
                            "**Limitations:**",
                            item.get("limitations", "Not specified")
                        )

                        sources = item.get("supporting_evidence", [])

                        st.write("**Supporting external sources**")

                        if sources:
                            for source_item in sources:
                                title = source_item.get(
                                    "source_title", "External source"
                                )
                                url = source_item.get("source_url", "")

                                st.markdown(f"**{title}**")

                                if url and url.startswith(("https://", "http://")):
                                    st.markdown(f"[Open source]({url})")

                                excerpt = source_item.get("evidence_excerpt", "")
                                if excerpt:
                                    st.write(excerpt)

                                st.divider()
                        else:
                            st.info("No supporting sources were returned.")

            else:
                st.info("No verified claims were returned.")

            st.subheader("Evidence Gaps")

            if gaps:
                for index, gap in enumerate(gaps, 1):
                    with st.expander(
                        f"{index}. {gap.get('claim', 'Unspecified claim')}"
                    ):
                        st.write(
                            "**Verification status:**",
                            gap.get("verification_status", "Unknown")
                        )
                        st.write(
                            "**Gap:**",
                            gap.get("gap", "Not specified")
                        )
                        st.write(
                            "**Recommended action:**",
                            gap.get("recommended_action", "Manual review")
                        )
                        st.write(
                            "**Limitations:**",
                            gap.get("limitations", "Not specified")
                        )
            else:
                st.success("No evidence gaps were identified.")

            st.subheader("External Evidence Summary")
            st.markdown(
                external_result.get(
                    "evidence_summary",
                    "No evidence summary was generated."
                )
            )

            st.caption(
                "Verification timestamp: "
                + str(external_result.get("verification_timestamp", ""))
            )

            errors = external_result.get("errors", [])
            if errors:
                with st.expander("Search and processing warnings"):
                    st.json(errors)

            st.warning(
                "Automated verification is not definitive proof. "
                "Review source quality and claims manually, especially "
                "where human review is flagged."
            )

        else:
            st.info(
                "External verification has not been run for this document yet."
            )

# COMPARATIVE ANALYSIS
# --------------------------------------------------

elif page == "Comparative Analysis":

    st.header("Comparative Policy Analysis")

    result = st.session_state.workflow_result

    if result:

        if result.get("comparative_analysis"):

            st.markdown(result["comparative_analysis"])

        else:

            st.info(
                "No second policy was provided for this analysis."
            )

    elif comparison:

        st.info("Showing previously saved comparison results.")
        st.json(comparison)

    else:

        st.info("No comparison results are available yet.")

# --------------------------------------------------
# INTERACTIVE Q&A
# --------------------------------------------------

elif page == "Interactive Q&A":

    st.header("Policy Questions and Answers")

    document_text = st.session_state.document_text
    semantic_index = st.session_state.semantic_index

    if not document_text:

        st.info(
            "Upload and process a policy document first "
            "using the Run Analysis page."
        )

    else:

        st.write(
            "Ask questions about your uploaded policy. "
            "Answers are grounded in retrieved document passages."
        )

        st.caption(
            f"Current document: "
            f"{st.session_state.workflow_filename}"
        )

        if semantic_index:

            st.success(
                f"Semantic search active: "
                f"{semantic_index['vector_count']} indexed chunks."
            )

        else:

            st.warning(
                "Semantic index unavailable. "
                "The Q&A system will use lexical retrieval."
            )

        with st.form("policy_qa_form"):

            question = st.text_area(
                "Enter your policy question",
                placeholder=(
                    "Example: What financial support does "
                    "the policy provide to low-income families?"
                ),
                height=100
            )

            submitted = st.form_submit_button(
                "Ask PolicyLens AI",
                type="primary"
            )

        if submitted:

            if not question.strip():

                st.warning("Please enter a question.")

            else:

                try:

                    from backend.qa_workflow import build_qa_workflow

                    qa_input = {
                        "filename": (
                            st.session_state.workflow_filename
                            or "Uploaded policy"
                        ),
                        "document_text": document_text,
                        "question": question.strip(),
                        "semantic_index": semantic_index
                    }

                    with st.spinner(
                        "Searching policy passages and generating an answer..."
                    ):

                        workflow = build_qa_workflow()
                        qa_result = workflow.invoke(qa_input)

                    st.session_state.qa_result = qa_result
                    st.session_state.qa_question = question.strip()

                except Exception as e:

                    st.error(
                        f"Q&A failed: {type(e).__name__}: {e}"
                    )

        qa_result = st.session_state.qa_result

        if qa_result:

            st.divider()

            st.subheader("AI Answer")

            st.markdown(qa_result.get("answer", ""))

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Confidence",
                str(qa_result.get("confidence", "Unknown")).title()
            )

            col2.metric(
                "Retrieval Method",
                qa_result.get("retrieval_method", "Unknown")
            )

            col3.metric(
                "Insufficient Evidence",
                "Yes" if qa_result.get(
                    "insufficient_evidence", True
                ) else "No"
            )

            st.subheader("Source References")

            references = qa_result.get("source_references", [])

            if references:

                for source in references:

                    with st.expander(
                        f"Source: {source.get('chunk_id', 'Unknown')}"
                    ):

                        st.write(source.get("reason", ""))

            else:

                st.info("No source references were returned.")

            st.subheader("Retrieved Policy Passages")

            for chunk in qa_result.get("retrieved_chunks", []):

                with st.expander(
                    f"{chunk.get('chunk_id', 'Unknown')} "
                    f"• Score: "
                    f"{chunk.get('retrieval_score', 0):.4f}"
                ):

                    st.write(chunk.get("text", ""))

            st.caption(
                f"Generated: {qa_result.get('qa_timestamp', '')}"
            )

        elif qa:

            st.divider()
            st.subheader("Previously Saved Q&A")
            st.json(qa)

# --------------------------------------------------
# REPORTS
# --------------------------------------------------

elif page == "Reports":

    st.header("Policy Reports")

    st.write(
        "Generate downloadable PDF and DOCX reports from "
        "your latest live policy analysis."
    )

    result = st.session_state.workflow_result

    if result:

        st.success(
            f"Live analysis available: "
            f"{st.session_state.workflow_filename}"
        )

        if st.button("Generate Live PDF and DOCX Reports"):

            try:

                from backend.services.report_generation import (
                    generate_pdf_report,
                    generate_docx_report
                )

                report_results = {
                    "intelligence": {
                        "filename": result.get("filename", ""),
                        "processing_summary": result.get(
                            "processing_summary", ""
                        ),
                        "policy_analysis": result.get(
                            "policy_analysis", ""
                        ),
                        "stakeholder_impact": result.get(
                            "stakeholder_impact", ""
                        ),
                        "recommendations": result.get(
                            "recommendations", ""
                        ),
                        "report_draft": result.get(
                            "report_draft", ""
                        )
                    },
                    "evidence": {
                        "initial_evidence_review": result.get(
                            "evidence_review", ""
                        ),
                        "external_verification": (
                            {
                                "evidence_summary": (
                                    st.session_state.external_evidence_result.get(
                                        "evidence_summary", ""
                                    )
                                ),
                                "verified_claims": (
                                    st.session_state.external_evidence_result.get(
                                        "verified_claims", []
                                    )
                                ),
                                "evidence_gaps": (
                                    st.session_state.external_evidence_result.get(
                                        "evidence_gaps", []
                                    )
                                ),
                                "verification_timestamp": (
                                    st.session_state.external_evidence_result.get(
                                        "verification_timestamp", ""
                                    )
                                )
                            }
                            if st.session_state.external_evidence_result
                            else {
                                "status": "External verification not run"
                            }
                        )
                    },
                    "comparison": {
                        "comparative_analysis": result.get(
                            "comparative_analysis", ""
                        )
                    },
                    "qa": (
                        {
                            "question": st.session_state.qa_result.get(
                                "question",
                                st.session_state.qa_question
                            ),
                            "answer": st.session_state.qa_result.get(
                                "answer", ""
                            ),
                            "confidence": st.session_state.qa_result.get(
                                "confidence", ""
                            ),
                            "retrieval_method": st.session_state.qa_result.get(
                                "retrieval_method", ""
                            ),
                            "source_references": st.session_state.qa_result.get(
                                "source_references", []
                            ),
                            "insufficient_evidence": st.session_state.qa_result.get(
                                "insufficient_evidence", False
                            ),
                            "qa_timestamp": st.session_state.qa_result.get(
                                "qa_timestamp", ""
                            )
                        }
                        if st.session_state.qa_result
                        else {"status": "No live Q&A available"}
                    )
                }

                pdf_path = (
                    REPORT_DIR / "policylens_live_report.pdf"
                )

                docx_path = (
                    REPORT_DIR / "policylens_live_report.docx"
                )

                with st.spinner(
                    "Generating PDF and DOCX reports..."
                ):

                    generated_pdf = generate_pdf_report(
                        report_results,
                        output_path=pdf_path
                    )

                    generated_docx = generate_docx_report(
                        report_results,
                        output_path=docx_path
                    )

                st.session_state.report_paths = {
                    "PDF": str(generated_pdf),
                    "DOCX": str(generated_docx)
                }

                st.success(
                    "Both reports generated successfully."
                )

            except Exception as e:

                st.error(
                    f"Report generation failed: "
                    f"{type(e).__name__}: {e}"
                )

        for label, path_string in (
            st.session_state.report_paths.items()
        ):

            path = Path(path_string)

            if path.exists():

                with open(path, "rb") as file:

                    st.download_button(
                        label=f"Download {label} Report",
                        data=file.read(),
                        file_name=path.name,
                        mime=(
                            "application/pdf"
                            if label == "PDF"
                            else (
                                "application/vnd.openxmlformats-officedocument."
                                "wordprocessingml.document"
                            )
                        ),
                        key=f"download_{label}"
                    )

    else:

        st.info(
            "Run a policy analysis first to generate reports "
            "from live AI results."
        )

        st.write(
            "Previously saved reports can still be accessed below."
        )

        existing_reports = [
            REPORT_DIR / "policylens_policy_report.pdf",
            REPORT_DIR / "policylens_policy_report.docx"
        ]

        for path in existing_reports:

            if path.exists():

                with open(path, "rb") as file:

                    st.download_button(
                        label=f"Download {path.suffix.upper()}",
                        data=file.read(),
                        file_name=path.name,
                        key=f"existing_{path.suffix}"
                    )
