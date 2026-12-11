"""Read the current Streamlit session only when rendering localized copy."""


def english():
    try:
        from streamlit import session_state
    except ImportError:
        return False
    return session_state.get("cc_language", "PT") == "EN"


CATALOG_EN = {
    "Diagnóstico dos processos, sistemas, dados e nível de maturidade digital da organização, identificando gargalos, riscos e oportunidades de transformação.": "Assess organizational processes, systems, data and digital maturity to identify bottlenecks, risks and opportunities for transformation.",
    "Diagnóstico do cenário atual (AS-IS)": "Current state assessment (AS-IS)",
    "Identificação de gaps": "Gap analysis",
    "Mapa de oportunidades": "Opportunity map",
    "Matriz de priorização por impacto e esforço": "Impact and effort prioritization matrix",
    "Recomendações de melhoria": "Improvement recommendations",
    "Roadmap de transformação digital": "Digital transformation roadmap",
    "Estruturação ou evolução do processo comercial utilizando CRM e automação para melhorar a gestão de leads, oportunidades, clientes e atividades da equipe comercial.": "Build or improve sales processes using CRM and automation to manage leads, opportunities, customers and sales team activities.",
    "Diagnóstico do processo comercial": "Sales process assessment",
    "Desenho do pipeline de vendas": "Sales pipeline design",
    "Configuração ou otimização do CRM": "CRM setup or optimization",
    "Estruturação das etapas comerciais": "Sales stage definition",
    "Automação de tarefas e follow-ups": "Task and follow-up automation",
    "Dashboards e indicadores comerciais": "Sales dashboards and metrics",
    "Treinamento da equipe": "Team training",
    "Estruturação de marketing orientado a dados para aquisição, conversão, retenção e crescimento.": "Build a data-driven marketing process for acquisition, conversion, retention and growth.",
    "Diagnóstico de marketing": "Marketing assessment",
    "Definição de KPIs": "KPI definition",
    "Estruturação do funil": "Funnel design",
    "Plano de aquisição": "Acquisition plan",
    "Estratégia de Growth": "Growth strategy",
    "Modelo de acompanhamento de performance": "Performance monitoring model",
    "Dashboard de marketing": "Marketing dashboard",
    "Implementação de soluções analíticas para transformar dados operacionais, comerciais e de marketing em informações para tomada de decisão.": "Implement analytics solutions that turn operational, sales and marketing data into information for decision-making.",
    "Mapeamento das fontes de dados": "Data source mapping",
    "Modelagem e tratamento dos dados": "Data modeling and preparation",
    "Dashboards executivos": "Executive dashboards",
    "Automação de relatórios": "Automated reporting",
    "Documentação da solução": "Solution documentation",
    "Capacitação dos usuários": "User training",
    "Automação de processos empresariais utilizando inteligência artificial generativa e tecnologias de automação.": "Automate business processes using generative AI and automation technologies.",
    "Mapeamento do processo atual": "Current process mapping",
    "Identificação de oportunidades de automação": "Automation opportunity assessment",
    "Desenho da solução": "Solution design",
    "Desenvolvimento e configuração": "Development and configuration",
    "Integração com sistemas existentes": "Integration with existing systems",
    "Testes e validação": "Testing and validation",
    "Documentação": "Documentation",
    "Treinamento dos usuários": "User training",
    "Desenvolvimento de agentes de inteligência artificial especializados em processos empresariais e conectados às bases de conhecimento e regras de negócio da organização.": "Develop AI agents for specific business processes, connected to the organization’s knowledge bases and business rules.",
    "Diagnóstico do caso de uso": "Use case assessment",
    "Arquitetura funcional do agente": "Functional agent architecture",
    "Estruturação da base de conhecimento": "Knowledge base design",
    "Definição das regras de negócio": "Business rule definition",
    "Integração de plataformas empresariais para eliminar silos de informação, reduzir atividades manuais e melhorar o fluxo de dados entre sistemas.": "Integrate enterprise platforms to eliminate information silos, reduce manual work and improve data flow across systems.",
    "Mapeamento das integrações": "Integration mapping",
    "Arquitetura da solução": "Solution architecture",
    "Desenvolvimento dos conectores": "Connector development",
    "Testes de integração": "Integration testing",
    "Monitoramento": "Monitoring",
    "Documentação técnica": "Technical documentation",
    "Capacitação de equipes para utilização produtiva, segura e responsável de inteligência artificial, dados e automação.": "Train teams to use AI, data and automation productively, safely and responsibly.",
    "Diagnóstico das necessidades de capacitação": "Training needs assessment",
    "Plano de treinamento": "Training plan",
    "Workshops ou sessões práticas": "Workshops or practical sessions",
    "Material de apoio": "Supporting materials",
    "Exercícios aplicados ao negócio": "Applied business exercises",
    "Recomendações de continuidade": "Recommendations for continued learning",
    "contratação": "Contract signing",
    "marco intermediário": "Interim milestone",
    "entrega": "Delivery",
    "NÃO INFORMADO": "NOT PROVIDED"
}


def catalog_text(value):
    return CATALOG_EN.get(value, value) if english() else value
