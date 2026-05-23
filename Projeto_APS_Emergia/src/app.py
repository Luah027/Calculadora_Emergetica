import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go 

# Título do sistema
st.title("Sistema de Cálculo de Emergia (SCALE Simplificado)")

st.write("Bem-vindo ao sistema da nossa APS! Use a barra lateral para carregar os dados.")

# Barra lateral para upload de arquivos
st.sidebar.header("1. Entrada de Dados")
arquivo_lci = st.sidebar.file_uploader("Carregue o Inventário (LCI) em CSV", type=["csv"])
arquivo_uev = st.sidebar.file_uploader("Carregue os Fatores (UEV) em CSV", type=["csv"])

# Lógica principal se os arquivos forem carregados
if arquivo_lci is not None and arquivo_uev is not None:
    st.success("Arquivos carregados com sucesso!")
    
    # Lendo os dados
    df_lci = pd.read_csv(arquivo_lci)
    df_uev = pd.read_csv(arquivo_uev)
    
    st.subheader("Pré-visualização do Inventário")
    st.dataframe(df_lci.head())
    
    # Botão para calcular
    if st.button("Calcular Emergia Total"):
        
        # VALIDAÇÃO DE DUPLA CONTAGEM (RNF02)
        if df_lci["Recurso"].duplicated().any():
            st.error("⚠️ Erro de Integridade (RNF02): Foi detectada uma possível dupla contagem!")
            st.write("O sistema bloqueou o cálculo porque existem recursos listados mais do que uma vez no Inventário.")
            recursos_duplicados = df_lci[df_lci["Recurso"].duplicated()]["Recurso"].unique()
            st.warning(f"Verifique os seguintes recursos no seu arquivo CSV: {', '.join(recursos_duplicados)}")
            
        else:
            st.success("Verificação de integridade concluída: Nenhuma dupla contagem detectada. Calculando...")
            
            # Cálculo
            df_calculo = pd.merge(df_lci, df_uev, on="Recurso")
            df_calculo["Emergia_Final (sej)"] = df_calculo["Quantidade"] * df_calculo["UEV"]
            total_emergia = df_calculo["Emergia_Final (sej)"].sum()
            
            st.subheader("Resultados")
            st.write(f"**A Emergia Total Calculada é:** {total_emergia:,.2f} sej")
            st.dataframe(df_calculo)
            
            # Gráficos
            st.subheader("Visualização Gráfica")
            
            # Gráfico de Barras
            fig_barras = px.bar(
                df_calculo, x="Recurso", y="Emergia_Final (sej)", 
                title="Contribuição de Emergia por Recurso",
                color="Recurso", text_auto='.2s'
            )
            st.plotly_chart(fig_barras)
            
            st.subheader("Fluxos de Emergia (Diagrama de Sankey)")
            
            fontes = df_calculo["Recurso"].tolist()
            valores = df_calculo["Emergia_Final (sej)"].tolist()
            
            fig_sankey = go.Figure(data=[go.Sankey(
                node = dict(
                    pad = 15,
                    thickness = 20,
                    line = dict(color = "black", width = 0.5),
                    label = fontes + ["Produto Final (Emergia Total)"],
                    color = "lightblue"
                ),
                link = dict(
                    source = list(range(len(fontes))),
                    target = [len(fontes)] * len(fontes),
                    value = valores
                )
            )])
            
            fig_sankey.update_layout(title_text="Mapeamento de Fluxos do Inventário", font_size=12)
            st.plotly_chart(fig_sankey)

else:
    st.warning("Por favor, carregue os dois arquivos CSV na barra lateral para iniciar.")