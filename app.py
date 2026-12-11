
from locale_ui import english as _english, catalog_text
from io import BytesIO
import logging
from html import escape
from urllib.parse import quote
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

st.set_page_config(page_title="DealCraft AI", page_icon=str(BASE / "DOCS/assets/dealcraft-ai-icon.png"), layout="wide", initial_sidebar_state="expanded")
st.sidebar.radio("Idioma / Language", ["PT", "EN"], horizontal=True, key="cc_language")


def display_label(value, english=_english()):
    labels = {
        "Erro funcional": "Functional error", "Navegação": "Navigation",
        "Responsividade": "Responsiveness", "Desempenho": "Performance",
        "Visualização": "Display", "Sugestão": "Suggestion", "Outro": "Other",
        "Validação comercial": "Commercial validation", "Proposta": "Proposal",
        "Geral": "General", "Não informado": "Not specified",
        "Exemplo completo": "Complete example", "Exemplo incompleto": "Incomplete example",
        "BAIXA COMPLETUDE": "LOW COMPLETENESS", "COMPLETUDE PARCIAL": "PARTIALLY COMPLETE",
        "BOA COMPLETUDE": "MOSTLY COMPLETE", "COMPLETUDE TOTAL": "COMPLETE",
        "REQUER INFORMAÇÕES": "MORE INFORMATION REQUIRED", "BLOQUEADO": "BLOCKED",
        "BLOQUEIO": "BLOCKED", "ALERTA": "WARNING", "SIM": "YES", "NÃO": "NO",
        "PENDENTE": "PENDING", "REQUER VALIDAÇÃO HUMANA": "HUMAN REVIEW REQUIRED",
        "Cliente": "Client", "Problema": "Problem", "Objetivo": "Objective", "Impacto": "Impact",
        "Decisor": "Decision maker", "Orçamento": "Budget", "Prazo": "Deadline", "Solução": "Solution",
        "Razão social": "Legal name", "Setor": "Sector", "Contato principal": "Primary contact",
        "Cargo": "Job title", "E-mail": "Email", "Cenário atual": "Current situation",
        "Principal problema/dor": "Main problem", "Objetivo do projeto": "Project objective",
        "Urgência": "Urgency", "Serviço(s) recomendado(s)": "Recommended services",
        "Escopo": "Scope", "Investimento por serviço": "Investment per service",
        "Número da proposta": "Proposal number", "Consultor responsável": "Lead consultant",
        "E-mail do consultor": "Consultant email", "Data de emissão": "Issue date",
        APPROVED: "APPROVED FOR EXECUTIVE SUMMARY",
    }
    return labels.get(value, value) if english else value


st.markdown("""
<style>
.stApp {background:#f1f5fa;color:#14213d}
.block-container {max-width:1440px;padding:2.5rem 3rem 4rem}
[data-testid="stSidebar"] {background:#101d35;border-right:1px solid #263c59}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],[data-testid="stSidebar"] h3 {color:#e2e8f0}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {color:#a9bed7}
[data-testid="stSidebar"] a {color:#b9dcff!important;text-decoration:none!important;display:block;padding:8px 10px;border-radius:8px;background:#ffffff0d}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {color:#c1d1e5!important}
.dc-step.active {border:2px solid #2563eb;background:#eff6ff}
.dc-step.done .dc-num {background:#dcfce7;color:#166534}
.dc-detail {display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin-bottom:16px}
.dc-field {background:white;border:1px solid #dbe4ef;border-radius:12px;padding:16px;overflow-wrap:anywhere}
.dc-field small {display:block;color:#64748b;font-weight:650;margin-bottom:6px}
.dc-field strong {color:#14213d;font-size:15px}
@media(max-width:640px){.dc-detail{grid-template-columns:1fr}}
.dc-hero {background:linear-gradient(115deg,#101d35,#193c70 72%,#12647a);color:white;border-radius:20px;padding:32px 36px;margin-bottom:12px;box-shadow:0 12px 30px #14213d18}
.dc-hero h1 {color:white;font-size:clamp(1.8rem,3vw,2.8rem);margin:8px 0;padding:0;letter-spacing:-.045em}
.dc-hero p {color:#d6e5f7;margin:8px 0 0;max-width:760px}
.dc-kicker {font-size:11px;letter-spacing:.16em;font-weight:750;color:#67e8f9}
.dc-flow {display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:8px 0 20px}
.dc-step {background:#fff;border:1px solid #dbe4ef;border-radius:14px;padding:15px;min-width:0}
.dc-step b {display:block;color:#14213d;font-size:15px}
.dc-step small {color:#64748b;font-size:12px}
.dc-num {display:inline-block;background:#eaf1ff;color:#2459c5;border-radius:8px;padding:4px 9px;font-size:12px;font-weight:750;margin-bottom:8px}
[data-testid="stMetric"] {background:white;border:1px solid #dbe4ef;border-radius:16px;padding:20px;min-width:0;box-shadow:0 4px 14px #14213d08}
[data-testid="stMetricValue"] {font-size:clamp(1.2rem,3vw,2rem);font-weight:750}
[data-testid="stVerticalBlockBorderWrapper"] {border-radius:16px}
[data-testid="stTextArea"] textarea {background:#fff;border-radius:12px;font-size:14px;line-height:1.65}
.stButton button,.stDownloadButton button {border-radius:10px;font-weight:650;min-height:44px}
[data-testid="stMarkdownContainer"] {overflow-wrap:anywhere}
[data-testid="stHorizontalBlock"] > div {min-width:0}
.dc-panel {background:white;border:1px solid #dbe4ef;border-radius:16px;padding:20px;margin:0 0 12px}
.dc-feedback {border-left:4px solid #2563eb;padding:12px 18px;background:#eff6ff;border-radius:12px;margin-bottom:12px}.dc-feedback h3{color:#14213d;margin:6px 0}.dc-feedback p{color:#475569;margin:4px 0;font-size:14px}
.dc-panel p {font-size:14px;color:#475569;margin:8px 0}
.dc-rule {display:flex;justify-content:space-between;gap:12px;align-items:center;font-weight:700}
.dc-tag {font-size:11px;color:#2459c5;background:#eaf1ff;padding:5px 9px;border-radius:20px;overflow-wrap:anywhere}
@media(max-width:800px){.block-container{padding:1.5rem 1rem 3rem}.dc-hero{padding:24px}.dc-flow{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(max-width:640px){[data-testid="stHorizontalBlock"]{flex-wrap:wrap}[data-testid="stHorizontalBlock"]>div{flex:1 1 100%!important;width:100%!important}.dc-hero{padding:20px}.dc-step{padding:12px}}
</style>
""", unsafe_allow_html=True)
sidebar_slot = st.sidebar.empty()
hero_slot = st.empty()

def rule_message(key, message):
    if not _english():
        return message
    if key == "service":
        return "Service not found in the catalog." if message == "Serviço não encontrado no catálogo." else message
    translations = {
        "Investimento não informado ou inválido.": "Investment missing or invalid.",
        "Prazo não informado ou inválido.": "Deadline missing or invalid.",
        "Desconto informado em formato não reconhecido.": "Unrecognized discount format.",
        "Sem desconto aplicado.": "No discount applied.",
        "Desconto não permitido para uma proposta com apenas um serviço.": "Single-service proposals do not qualify for a discount.",
        "Parcelas 30% / 40% / 30% fecham exatamente o valor final.": "The 30% / 40% / 30% installments match the final amount.",
        "A soma das parcelas não corresponde ao valor final.": "The installments do not match the final amount.",
        "Valor final igual ou superior a ": "Final amount at or above ",
        "Valor final abaixo de ": "Final amount below ",
        "Desconto de ": "Discount of ", "abaixo da faixa autorizada": "below the authorized range",
        "acima do limite autorizado": "above the authorized limit", "dentro da política": "within policy",
        "fora da faixa de ": "outside the range of ", "dentro da faixa de ": "within the range of ",
        "dentro da faixa ": "within the range of ", "abaixo da faixa ": "below the range of ",
        "acima da faixa ": "above the range of ", " dias": " days", " a ": " to ",
    }
    for pt, en in translations.items():
        message = message.replace(pt, en)
    return message


def render_navigation(saved):
    with sidebar_slot.container():
        st.image(str(BASE / "DOCS/assets/dealcraft-ai-icon.png"), width=64)
        st.markdown("### DealCraft AI")
        st.caption(('COMMERCIAL INTELLIGENCE' if _english() else "COMMERCIAL INTELLIGENCE"))
        st.markdown("---")
        st.markdown(('**COMMERCIAL WORKSPACE**' if _english() else "**WORKSPACE COMERCIAL**"))
        st.markdown("[01 · Briefing](#briefing-comercial)")
        current = st.session_state.get("result")
        if current and current[0] == st.session_state.get("briefing"):
            st.markdown("[02 · Readiness](#opportunity-readiness)")
            st.markdown("[03 · Validation](#validacao-comercial)" if _english() else "[03 · Validação](#validacao-comercial)")
            if current[1][-1] == APPROVED:
                st.markdown("[04 · Proposal](#05-aprovacao-e-proposta)" if _english() else "[04 · Proposta](#05-aprovacao-e-proposta)")
        else:
            st.caption(('02 · Readiness — after analysis' if _english() else "02 · Readiness — após análise"))
            st.caption(('03 · Validation — after analysis' if _english() else "03 · Validação — após análise"))
        if not current or current[0] != st.session_state.get("briefing") or current[1][-1] != APPROVED:
            st.caption(('04 · Proposal — after validation' if _english() else "04 · Proposta — após validação"))
        st.markdown("---")
        st.caption(('NEXORA CONSULTING · Demonstration environment. Use fictitious data.' if _english() else "NEXORA CONSULTING · Ambiente demonstrativo. Utilize dados fictícios."))
    phase = 1
    if saved:
        phase = 4 if saved[1][-1] == APPROVED else 3
        if st.session_state.get("document"):
            phase = 5
    steps = [("Briefing",('Background and need' if _english() else "Contexto e necessidade")),("Readiness",('Completeness and gaps' if _english() else "Completude e lacunas")),(('Validation' if _english() else "Validação"),('Commercial conditions' if _english() else "Condições comerciais")),(('Proposal' if _english() else "Proposta"),('Human approval' if _english() else "Aprovação humana"))]
    cards = "".join(f'<div class="dc-step {"done" if i < phase else "active" if i == phase else ""}"><span class="dc-num">{i:02d}</span><b>{title}</b><small>{detail}</small></div>' for i,(title,detail) in enumerate(steps,1))
    hero_slot.markdown(('<div class="dc-hero"><div class="dc-kicker">DEALCRAFT AI / COMMERCIAL INTELLIGENCE</div><h1>From opportunity to proposal.</h1><p>Qualify opportunities, identify gaps and validate commercial conditions before approving a proposal.</p></div><div class="dc-flow">' if _english() else '<div class="dc-hero"><div class="dc-kicker">DEALCRAFT AI / COMMERCIAL INTELLIGENCE</div><h1>Da oportunidade à proposta.</h1><p>Qualifique oportunidades, identifique lacunas e valide condições comerciais antes de aprovar uma proposta.</p></div><div class="dc-flow">')+cards+'</div>',unsafe_allow_html=True)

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
    proposal.add_scope_section(document, opportunity)
    proposal.add_timeline_section(document, opportunity, commercial)
    proposal.add_investment_section(document, commercial)
    proposal.add_next_steps_section(document, opportunity)
    output = BytesIO()
    document.save(output)
    return output.getvalue()

st.header(('Commercial briefing' if _english() else "Briefing comercial"), anchor="briefing-comercial")
st.caption(('Use an example to explore the flow or paste your structured briefing. Do not enter real data.' if _english() else "Use um exemplo para explorar o fluxo ou cole seu briefing estruturado. Não insira dados reais."))
editor, guide = st.columns([2, 1], gap="large")
with guide:
    st.markdown(('\n<div class="dc-panel"><div class="dc-kicker" style="color:#2563eb">QUALIFICATION GUIDE</div><h3>What will be analyzed</h3><p><b>Background</b> · Client, problem and objective</p><p><b>Viability</b> · Impact, budget and deadline</p><p><b>Decision</b> · Decision maker and solution</p><hr><p>The index measures the completeness of information, not the probability of sale.</p><p>The proposal requires human approval.</p></div>\n' if _english() else """
<div class="dc-panel"><div class="dc-kicker" style="color:#2563eb">GUIA DE QUALIFICAÇÃO</div><h3>O que será analisado</h3><p><b>Contexto</b> · Cliente, problema e objetivo</p><p><b>Viabilidade</b> · Impacto, orçamento e prazo</p><p><b>Decisão</b> · Decisor e solução</p><hr><p>O índice mede a completude das informações, não a probabilidade de venda.</p><p>A proposta exige aprovação humana.</p></div>
"""), unsafe_allow_html=True)
with editor:
    a, b = st.columns(2)
    for col, name, label in [(a, "briefing-completo.txt", "Exemplo completo"), (b, "briefing-incompleto.txt", "Exemplo incompleto")]:
        if col.button(display_label(label), use_container_width=True):
            st.session_state["briefing"] = (BASE / "examples" / name).read_text(encoding="utf-8-sig")
            st.session_state.pop("result", None)
            st.session_state.pop("document", None)
    briefing = st.text_area(('Structured briefing' if _english() else "Briefing estruturado"), key="briefing", height=240,
        placeholder=('Paste the briefing in the format of the available examples.' if _english() else "Cole o briefing no formato dos exemplos disponíveis."))
    if st.button(('Analyze opportunity' if _english() else "Analisar oportunidade"), type="primary", use_container_width=True):
        st.session_state.pop("result", None)
        st.session_state.pop("document", None)
        if not briefing.strip():
            st.warning(('Enter a briefing.' if _english() else "Informe um briefing."))
        else:
            try:
                st.session_state["result"] = (briefing, analyze(briefing))
            except Exception:
                st.error(('Could not parse brief. Check the format and catalog.' if _english() else "Não foi possível analisar o briefing. Verifique o formato e o catálogo."))
saved = st.session_state.get("result")
if saved and saved[0] != briefing:
    st.session_state.pop("result", None)
    st.session_state.pop("document", None)
    st.info(('Briefing changed. Run the analysis again.' if _english() else "Briefing alterado. Execute uma nova análise."))
    saved = None

if saved:
    opportunity, dimensions, available, total, percentage, missing, commercial, status = saved[1]
    st.header("Opportunity Readiness", anchor="opportunity-readiness")
    c1, c2, c3 = st.columns(3)
    c1.metric(('Completeness' if _english() else "Completude"), f"{percentage:.1f}%")
    c2.metric(('Available dimensions' if _english() else "Dimensões disponíveis"), f"{available}/{total}")
    c3.metric(('Required fields' if _english() else "Campos obrigatórios"), f"{len(MANDATORY_FIELDS)-len(missing)}/{len(MANDATORY_FIELDS)}")
    st.markdown((f'<div class="dc-panel"><div class="dc-rule">Completeness of the opportunity<span class="dc-tag">{percentage:.1f}%</span></div><div style="height:12px;background:#e2e8f0;border-radius:20px;margin-top:16px;overflow:hidden"><div style="height:100%;width:{max(0, min(100, float(percentage)))}%;background:linear-gradient(90deg,#2563eb,#06b6d4);border-radius:20px"></div></div></div>' if _english() else f'<div class="dc-panel"><div class="dc-rule">Completude da oportunidade<span class="dc-tag">{percentage:.1f}%</span></div><div style="height:12px;background:#e2e8f0;border-radius:20px;margin-top:16px;overflow:hidden"><div style="height:100%;width:{max(0,min(100,float(percentage)))}%;background:linear-gradient(90deg,#2563eb,#06b6d4);border-radius:20px"></div></div></div>'), unsafe_allow_html=True)
    st.caption(display_label(readiness_classification(percentage)) + (' · Completeness, not probability of sale.' if _english() else " · Completude, não probabilidade de venda."))
    if status == APPROVED:
        st.success(display_label(status))
    else:
        st.warning(display_label(status))
    with st.expander(('Dimensions and gaps' if _english() else "Dimensões e lacunas"), expanded=bool(missing)):
        for name, present in dimensions.items():
            st.write(f"{'✓' if present else '—'} {display_label(name)}")
        for item in missing:
            st.write(f"{item['field']} — {display_label(item['description'])}")
    st.header(('Commercial validation' if _english() else "Validação comercial"), anchor="validacao-comercial")
    rules = [("service",('Service' if _english() else "Serviço")),("price",('Price' if _english() else "Preço")),("deadline",('Deadline' if _english() else "Prazo")),("discount",('Discount' if _english() else "Desconto")),("payment",('Payment' if _english() else "Pagamento")),("review",('Commercial Review' if _english() else "Revisão comercial"))]
    for offset in range(0, len(rules), 2):
        for col, (key, label) in zip(st.columns(2), rules[offset:offset+2]):
            col.markdown(f'<div class="dc-panel"><div class="dc-rule">{escape(label)}<span class="dc-tag">{escape(display_label(str(commercial[key+"_status"])))}</span></div><p>{escape(rule_message(key, str(commercial[key+"_message"])))}</p></div>', unsafe_allow_html=True)
    if status == APPROVED:
        st.header(('04 · Executive summary' if _english() else "04 · Resumo executivo"))
        summary = build_executive_summary(opportunity, commercial)
        if _english():
            # Localize the display copy only. Keep proposal inputs and identifiers intact.
            summary = {k: ("NOT PROVIDED" if v == "NÃO INFORMADO" else v) for k, v in summary.items()}
            summary["commercial_review"] = display_label(summary["commercial_review"])
            summary["installments"] = [
                {**item, "event": catalog_text(item["event"])} for item in summary["installments"]
            ]
        st.markdown((f"""<div class="dc-panel"><div class="dc-kicker" style="color:#2563eb">QUALIFIED OPPORTUNITY</div><h3>{escape(str(summary['client']))}</h3><p>{escape(str(summary['sector']))} · {escape(str(summary['service']))}</p></div>""" if _english() else f'<div class="dc-panel"><div class="dc-kicker" style="color:#2563eb">OPORTUNIDADE QUALIFICADA</div><h3>{escape(str(summary["client"]))}</h3><p>{escape(str(summary["sector"]))} · {escape(str(summary["service"]))}</p></div>'),unsafe_allow_html=True)
        v1,v2,v3 = st.columns(3)
        v1.metric(('Gross investment' if _english() else "Investimento bruto"),str(summary["gross_value"]))
        v2.metric(('Discount' if _english() else "Desconto"),str(summary["discount"]))
        v3.metric(('Final investment' if _english() else "Investimento final"),str(summary["final_value"]))
        fields = [("problem",('Problem' if _english() else "Problema")),("objective",('Objective' if _english() else "Objetivo")),("scope",('Scope' if _english() else "Escopo")),("deadline",('Deadline' if _english() else "Prazo")),("next_step",('Next step' if _english() else "Próximo passo"))]
        details = "".join(f'<div class="dc-field"><small>{label}</small><strong>{escape(str(summary[key]))}</strong></div>' for key,label in fields)
        st.markdown('<div class="dc-detail">'+details+'</div>',unsafe_allow_html=True)
        with st.expander(('Full summary' if _english() else "Resumo completo")):
            st.json(summary, expanded=False)
        st.header(('Approval and proposal' if _english() else "Aprovação e proposta"), anchor="05-aprovacao-e-proposta")
        st.caption(('The proposal maintains the fictional identity NEXORA CONSULTING.' if _english() else "A proposta mantém a identidade fictícia NEXORA CONSULTING."))
        if st.button(('APPROVE and generate proposal' if _english() else "APROVAR e gerar proposta"), type="primary", use_container_width=True):
            try:
                st.session_state["document"] = (briefing, document_bytes(opportunity, commercial), proposal.build_filename(opportunity))
                st.session_state["document_language"] = st.session_state["cc_language"]
            except Exception:
                logging.exception("Proposal generation failed")
                st.session_state.pop("document", None)
                st.error(('Could not generate proposal.' if _english() else "Não foi possível gerar a proposta."))
        generated = st.session_state.get("document")
        if generated and generated[0] == briefing:
            # An approved briefing keeps its original file and approval on locale changes.
            download = generated[1]
            if st.session_state.get("document_language", "PT") != st.session_state["cc_language"]:
                try:
                    download = document_bytes(opportunity, commercial)
                except Exception:
                    st.error("Could not generate proposal." if _english() else "Não foi possível gerar a proposta.")
                    download = None
            if download is not None:
                st.success(('Proposal generated after human approval.' if _english() else "Proposta gerada após aprovação humana."))
                st.download_button(('Download DOCX Proposal' if _english() else "Baixar proposta DOCX"), download, file_name=generated[2],
                    mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document", use_container_width=True)
    else:
        st.info(('Proposal generation is unavailable. Resolve outstanding issues and run the analysis again.' if _english() else "Geração de proposta não autorizada. Resolva as pendências e analise novamente."))

render_navigation(saved)

st.markdown('<div id="feedback-dealcraft"></div>', unsafe_allow_html=True)
with st.container(border=True):
    st.markdown(('<div class="dc-feedback"><div class="dc-kicker" style="color:#2563eb">FEEDBACK &amp; SUPPORT</div><h3>Help us improve DealCraft AI</h3><p>Found a problem or have a suggestion? Your feedback helps us improve the platform.</p></div>' if _english() else '<div class="dc-feedback"><div class="dc-kicker" style="color:#2563eb">FEEDBACK &amp; SUPPORT</div><h3>Ajude-nos a evoluir o DealCraft AI</h3><p>Encontrou algum problema ou tem uma sugestão? Sua experiência contribui para o aprimoramento contínuo da plataforma.</p></div>'), unsafe_allow_html=True)
    with st.expander(('Send feedback' if _english() else "Enviar feedback")):
        st.caption(('Send your report to the Prime Performance team. Do not include customer data, briefings or confidential information.' if _english() else "Envie seu relato à equipe Prime Performance. Não inclua dados de clientes, briefings ou informações confidenciais."))
        category = st.selectbox(('Category' if _english() else "Categoria"), ["Erro funcional", "Navegação", "Responsividade", "Desempenho", "Visualização", "Sugestão", "Outro"], format_func=display_label, key="feedback_category")
        stage = st.selectbox(('Step' if _english() else "Etapa"), ["Briefing", "Readiness", "Validação comercial", "Proposta", "Geral"], format_func=display_label, key="feedback_stage")
        device = st.selectbox(('Device' if _english() else "Dispositivo"), ["Desktop", "Tablet", "Smartphone", "Não informado"], format_func=display_label, key="feedback_device")
        description = st.text_area(('Description' if _english() else "Descrição"), max_chars=1500, key="feedback_description")
        contact = st.text_input(('Reply email (optional)' if _english() else "E-mail para retorno (opcional)"), max_chars=254, key="feedback_contact")
        consent = st.checkbox(('I authorize the use of this report for product support and improvement.' if _english() else "Autorizo o uso deste relato para suporte e melhoria do produto."), key="feedback_consent")
        if description.strip() and consent:
            body = f"Produto: DealCraft AI\nCategoria: {category}\nEtapa: {stage}\nDispositivo: {device}\nDescrição: {description.strip()}\nContato: {contact.strip() or 'Não informado'}"
            if _english():
                body = f"Product: DealCraft AI\nCategory: {display_label(category)}\nStage: {display_label(stage)}\nDevice: {display_label(device)}\nDescription: {description.strip()}\nContact: {contact.strip() or 'Not provided'}"
            url = "mailto:contato@primeperformancedigital.com.br?subject=" + quote("[DealCraft AI] Feedback") + "&body=" + quote(body)
            st.link_button(('Open Email to Send' if _english() else "Abrir e-mail para enviar"), url, use_container_width=True)
            st.caption(('Finish sending in your email app. DealCraft does not store this report.' if _english() else "O envio será concluído no seu aplicativo de e-mail. O DealCraft não armazena este relato."))
        else:
            st.caption(('Fill out the description and authorize the use of the report to enable sending.' if _english() else "Preencha a descrição e autorize o uso do relato para habilitar o envio."))
