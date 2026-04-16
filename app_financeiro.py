# =============================
# APP FINANCEIRO (COMPATÍVEL COM OU SEM STREAMLIT)
# =============================

import sqlite3
from datetime import datetime
import pandas as pd

# =============================
# TENTAR IMPORTAR STREAMLIT
# =============================
try:
    import streamlit as st
    STREAMLIT_AVAILABLE = True
except ModuleNotFoundError:
    STREAMLIT_AVAILABLE = False

# =============================
# BANCO DE DADOS
# =============================
conn = sqlite3.connect('finance.db', check_same_thread=False)
c = conn.cursor()

c.execute('''
CREATE TABLE IF NOT EXISTS receitas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pessoa TEXT,
    tipo TEXT,
    valor REAL,
    data TEXT,
    descricao TEXT
)
''')

c.execute('''
CREATE TABLE IF NOT EXISTS despesas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    pessoa TEXT,
    categoria TEXT,
    tipo TEXT,
    valor REAL,
    data TEXT,
    descricao TEXT
)
''')
conn.commit()

# =============================
# FUNÇÕES
# =============================

def add_receita(pessoa, tipo, valor, data, descricao):
    c.execute('INSERT INTO receitas (pessoa, tipo, valor, data, descricao) VALUES (?,?,?,?,?)',
              (pessoa, tipo, valor, data, descricao))
    conn.commit()


def add_despesa(pessoa, categoria, tipo, valor, data, descricao):
    c.execute('INSERT INTO despesas (pessoa, categoria, tipo, valor, data, descricao) VALUES (?,?,?,?,?,?)',
              (pessoa, categoria, tipo, valor, data, descricao))
    conn.commit()


def get_data():
    receitas = pd.read_sql('SELECT * FROM receitas', conn)
    despesas = pd.read_sql('SELECT * FROM despesas', conn)
    return receitas, despesas

# =============================
# MODO STREAMLIT (WEB)
# =============================
if STREAMLIT_AVAILABLE:
    st.set_page_config(page_title="Financeiro do Casal", layout="wide")

    st.title("💰 Sistema Financeiro do Casal")

    menu = st.sidebar.selectbox("Menu", ["Dashboard", "Adicionar Receita", "Adicionar Despesa"]) 

    receitas, despesas = get_data()

    if menu == "Dashboard":
        st.subheader("Visão Geral")

        total_receitas = receitas['valor'].sum() if not receitas.empty else 0
        total_despesas = despesas['valor'].sum() if not despesas.empty else 0
        saldo = total_receitas - total_despesas

        col1, col2, col3 = st.columns(3)
        col1.metric("Receitas", f"R$ {total_receitas:.2f}")
        col2.metric("Despesas", f"R$ {total_despesas:.2f}")
        col3.metric("Saldo", f"R$ {saldo:.2f}")

        if saldo < 0:
            st.error("⚠️ Vocês estão no negativo!")
        elif saldo < total_receitas * 0.2:
            st.warning("⚠️ Baixa sobra financeira")
        else:
            st.success("Situação financeira saudável")

        if not despesas.empty:
            st.subheader("Gastos por Categoria")
            cat = despesas.groupby('categoria')['valor'].sum()
            st.bar_chart(cat)

        st.subheader("Projeção do Mês")
        dias_passados = datetime.now().day
        dias_totais = 30

        if dias_passados > 0 and total_despesas > 0:
            projecao = (total_despesas / dias_passados) * dias_totais
            st.write(f"Projeção de gastos: R$ {projecao:.2f}")

            if projecao > total_receitas:
                st.error("Se continuar assim, fechará negativo")

    elif menu == "Adicionar Receita":
        st.subheader("Nova Receita")

        pessoa = st.selectbox("Pessoa", ["Arthur", "Namorada"])
        tipo = st.selectbox("Tipo", ["CLT", "PJ", "Extra"])
        valor = st.number_input("Valor", min_value=0.0)
        data = st.date_input("Data")
        descricao = st.text_input("Descrição")

        if st.button("Salvar Receita"):
            add_receita(pessoa, tipo, valor, str(data), descricao)
            st.success("Receita adicionada!")

    elif menu == "Adicionar Despesa":
        st.subheader("Nova Despesa")

        pessoa = st.selectbox("Pessoa", ["Arthur", "Namorada"])
        categoria = st.selectbox("Categoria", ["Moradia", "Alimentação", "Transporte", "Lazer", "Outros"])
        tipo = st.selectbox("Tipo", ["Fixa", "Variável", "Projetada"])
        valor = st.number_input("Valor", min_value=0.0)
        data = st.date_input("Data")
        descricao = st.text_input("Descrição")

        if st.button("Salvar Despesa"):
            add_despesa(pessoa, categoria, tipo, valor, str(data), descricao)
            st.success("Despesa adicionada!")

    st.sidebar.subheader("Insights")

    if not despesas.empty:
        top_categoria = despesas.groupby('categoria')['valor'].sum().idxmax()
        st.sidebar.write(f"Maior gasto: {top_categoria}")

        media = despesas['valor'].mean()
        st.sidebar.write(f"Gasto médio: R$ {media:.2f}")

        if media > 1000:
            st.sidebar.warning("Gastos médios altos")

# =============================
# MODO TERMINAL (FALLBACK)
# =============================
else:
    print("⚠️ Streamlit não está instalado. Rodando modo terminal.\n")

    receitas, despesas = get_data()

    total_receitas = receitas['valor'].sum() if not receitas.empty else 0
    total_despesas = despesas['valor'].sum() if not despesas.empty else 0
    saldo = total_receitas - total_despesas

    print("==== RESUMO FINANCEIRO ====")
    print(f"Receitas: R$ {total_receitas:.2f}")
    print(f"Despesas: R$ {total_despesas:.2f}")
    print(f"Saldo: R$ {saldo:.2f}")

    if saldo < 0:
        print("⚠️ NEGATIVO")

# =============================
# TESTES BÁSICOS
# =============================

def _test_insercao():
    add_receita("Teste", "CLT", 1000, "2026-01-01", "teste")
    add_despesa("Teste", "Lazer", "Variável", 200, "2026-01-01", "teste")
    r, d = get_data()
    assert not r.empty, "Erro ao inserir receita"
    assert not d.empty, "Erro ao inserir despesa"

if __name__ == "__main__":
    _test_insercao()
    print("✔️ Testes básicos passaram")