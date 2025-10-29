import streamlit as st
import pandas as pd

# --- Pequeno CSS para aparência (cores e alinhamento) ---
st.markdown(
    """
    <style>
    /* Cor do título e ícone */
    .css-1d391kg { color: #0b5cff; } /* seletor pode variar entre versões do streamlit */
    /* Largura da sidebar */
    .css-1d391kg + .css-1v3fvcr { min-width: 290px; }
    /* Ajuste do botão e inputs na sidebar */
    .stSidebar .stButton > button { width: 100%; padding: 10px 12px; }
    /* Pequeno espaçamento no corpo */
    .block-container { padding-top: 2rem; padding-left: 3rem; padding-right: 3rem; }
    /* Forçar alinhamento da tabela e métricas */
    .stDataFrame table { width: 100% !important; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.set_page_config(page_title="Controle Financeiro", page_icon="💰", layout="wide")

# Título
st.title("💰 Controle Financeiro Simples")

# Inicializa DataFrame no estado da sessão (persistente enquanto a sessão do navegador estiver aberta)
if "dados" not in st.session_state:
    st.session_state.dados = pd.DataFrame(columns=["Tipo", "Descrição", "Valor"])

# Sidebar de entrada de nova transação
with st.sidebar:
    st.header("Adicionar Transação")
    # Forçar opções explícitas (sem texto estranho)
    tipo = st.selectbox("Tipo", options=["Entrada", "Saída"], index=1 if False else 0)
    descricao = st.text_input("Descrição")
    # number_input sempre retorna float (garantido)
    valor = st.number_input("Valor (R$)", min_value=0.0, format="%.2f", step=0.50)
    st.write("")  # espaçamento
    if st.button("Adicionar"):
        if valor <= 0:
            st.error("O valor deve ser maior que zero.")
        else:
            # Garantir que 'Valor' armazene número float
            nova_linha = {"Tipo": tipo, "Descrição": descricao.strip(), "Valor": float(valor)}
            st.session_state.dados = pd.concat(
                [st.session_state.dados, pd.DataFrame([nova_linha])],
                ignore_index=True
            )
            st.success("Transação adicionada com sucesso!")

# Corpo principal: extrato
st.subheader("📋 Extrato")

df = st.session_state.dados.copy()

if df.empty:
    st.info("Nenhuma transação registrada ainda.")
else:
    # Forçar o tipo de 'Valor' para numérico (proteção caso haja strings)
    df["Valor"] = pd.to_numeric(df["Valor"], errors="coerce").fillna(0.0)
    # Mostrar tabela limpa (sem o índice grande)
    st.dataframe(df.reset_index(drop=True), use_container_width=True, height=280)

    # Cálculos corretos (sempre com floats)
    total_entradas = float(df.loc[df["Tipo"] == "Entrada", "Valor"].sum())
    total_saidas = float(df.loc[df["Tipo"] == "Saída", "Valor"].sum())
    saldo = total_entradas - total_saidas

    st.markdown("---")
    # Exibir métricas lado a lado para ficar alinhado
    col1, col2, col3 = st.columns(3)
    col1.metric("Total de Entradas", f"R$ {total_entradas:,.2f}")
    col2.metric("Total de Saídas", f"R$ {total_saidas:,.2f}")
    col3.metric("💵 Saldo Atual", f"R$ {saldo:,.2f}")

# Botão para limpar (opcional)
st.write("")
if st.button("Limpar todas transações (apaga tudo)"):
    st.session_state.dados = pd.DataFrame(columns=["Tipo", "Descrição", "Valor"])
    st.experimental_rerun()