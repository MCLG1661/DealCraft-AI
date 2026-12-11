from io import BytesIO
import logging
from pathlib import Path

import streamlit as st
from docx import Document

import dealcraft_proposal as proposal
from dealcraft_summary import build_executive_summary
from dealcraft_validator import (
    MANDATORY_FIELDS, extract_opportunity, load_catalog,
    calculate_readiness, readiness_classification, find_missing_mandatory,
    validate_commercial_rules, determine_status,
)

BASE = Path(__file__).resolve().parent
APPROVED = "APROVADO PARA RESUMO EXECUTIVO"

st.set_page_config(page_title="DealCraft AI", page_icon="📊", layout="wide")
st.markdown("""
<style>
.block-container {max-width: 1100px; padding-top: 2rem; padding-bottom: 3rem;}
[data-testid="stMetric"] {background: #ffffff; border: 1px solid #e2e8f0;
border-radius: 14px; padding: 1rem; min-width: 0;}
[data-testid="stMetricValue"] {font-size: clamp(1.25rem, 3vw, 2rem);}
[data-testid="stMarkdownContainer"] {overflow-wrap: anywhere;}
[data-testid="stHorizontalBlock"] > div {min-width: 0;}
@media (max-width: 640px) {
.block-container {padding: 1rem 0.8rem 2rem;}
[data-testid="stHorizontalBlock"] {flex-wrap: wrap;}
[data-testid="stHorizontalBlock"] > div {flex: 1 1 100% !important; width: 100% !important;}
}
</style>
""", unsafe_allow_html=True)

st.title("DealCraft AI")
st.caption("COMMERCIAL INTELLIGENCE · NEXORA CONSULTING")
st.write("Estruture oportunidades, valide condições comerciais e prepare propostas com aprovação humana.")
st.info("Ambiente demonstrativo. Utilize dados fictícios. O indicador mede completude, não probabilidade de venda.")

def analyze(text):
    opportunity = extract_opportunity(text)
    dimensions, available, total, percentage = calculate_readiness(opportunity)
    missing = find_missing_mandatory(opportunity)
    commercial = validate_commercial_rules(opportunity, load_catalog())
    return opportunity, dimensions, available, total, percentage, missing, commercial, determine_status(missing, commercial)

def document_bytes(opportunity, commercial):
    # Reuse existing document sections without writing customer files to disk.
    document = Document()
    proposal.configure_document(document)
    proposal.add_cover(document, opportunity, commercial)
    proposal.add_context_section(document, opportunity)
    proposal.add_solution_section(document, opportunity, commercial)
    proposal.add_scope_section(document, opportunity, commercial)
    proposal.add_timeline_section(document, opportunity, commercial)
    proposal.add_investment_section(document, commercial)
    proposal.add_next_steps_section(document, opportunity)
    output = BytesIO()
    document.save(output)
    return output.getvalue()

st.header("01 · Briefing comercial")
a, b = st.columns(2)
for col, name, label in [(a, "briefing-completo.txt", "Exemplo completo"), (b, "briefing-incompleto.txt", "Exemplo incompleto")]:
    if col.button(label, use_container_width=True):
        st.session_state["briefing"] = (BASE / "examples" / name).read_text(encoding="utf-8-sig")
        st.session_state.pop("result", None)
        st.session_state.pop("document", None)
briefing = st.text_area("Briefing estruturado", key="briefing", height=280,
    placeholder="Cole o briefing no formato dos exemplos disponíveis.")
if st.button("Analisar oportunidade", type="primary", use_container_width=True):
    st.session_state.pop("result", None)
    st.session_state.pop("document", None)
    if not briefing.strip():
        st.warning("Informe um briefing.")
    else:
        try:
            st.session_state["result"] = (briefing, analyze(briefing))
        except Exception:
            st.error("Não foi possível analisar o briefing. Verifique o formato e o catálogo.")
saved = st.session_state.get("result")
if saved and saved[0] != briefing:
    st.session_state.pop("result", None)
    st.session_state.pop("document", None)
    st.info("Briefing alterado. Execute uma nova análise.")
    saved = None

if saved:
    opportunity, dimensions, available, total, percentage, missing, commercial, status = saved[1]
    st.header("02 · Opportunity Readiness")
    c1, c2, c3 = st.columns(3)
    c1.metric("Completude", f"{percentage:.1f}%")
    c2.metric("Dimensões disponíveis", f"{available}/{total}")
    c3.metric("Campos obrigatórios", f"{len(MANDATORY_FIELDS)-len(missing)}/{len(MANDATORY_FIELDS)}")
    st.progress(float(percentage)/100)
    st.caption(readiness_classification(percentage))
    if status == APPROVED:
        st.success(status)
    else:
        st.warning(status)
    with st.expander("Dimensões e lacunas", expanded=bool(missing)):
        for name, present in dimensions.items():
            st.write(f"{'✓' if present else '—'} {name}")
        for item in missing:
            st.write(f"{item['field']} — {item['description']}")
    st.header("03 · Validação comercial")
    for key, label in [("service","Serviço"),("price","Preço"),("deadline","Prazo"),("discount","Desconto"),("payment","Pagamento"),("review","Revisão comercial")]:
        with st.container(border=True):
            st.text(f"{label} · {commercial[key+'_status']}")
            st.write(str(commercial[key+'_message']))
    if status == APPROVED:
        st.header("04 · Resumo executivo")
        summary = build_executive_summary(opportunity, commercial)
        for key, label in [("client","Cliente"),("sector","Setor"),("problem","Problema"),("objective","Objetivo"),("service","Serviço"),("scope","Escopo"),("deadline","Prazo"),("gross_value","Investimento bruto"),("discount","Desconto"),("final_value","Investimento final"),("next_step","Próximo passo")]:
            st.caption(label)
            st.write(str(summary[key]))
        with st.expander("Resumo completo"):
            st.json(summary, expanded=False)
        st.header("05 · Aprovação e proposta")
        st.caption("A proposta mantém a identidade fictícia NEXORA CONSULTING.")
        if st.button("APROVAR e gerar proposta", type="primary", use_container_width=True):
            try:
                st.session_state["document"] = (briefing, document_bytes(opportunity, commercial), proposal.build_filename(opportunity))
            except Exception:
                logging.exception("Proposal generation failed")
                st.session_state.pop("document", None)
                st.error("Não foi possível gerar a proposta.")
        generated = st.session_state.get("document")
        if generated and generated[0] == briefing:
            st.success("Proposta gerada após aprovação humana.")
            st.download_button("Baixar proposta DOCX", generated[1], file_name=generated[2],
                mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document", use_container_width=True)
    else:
        st.info("Geração de proposta não autorizada. Resolva as pendências e analise novamente.")
