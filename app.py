import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.preprocessing import StandardScaler
from sklearn.cluster import KMeans

feature_cols = ["numero_richieste", "importo_totale_speso", "giorni_ultima_richiesta"]

def prepara_dati(df):
    """Elimina duplicati esatti, completa i valori mancanti con la mediana e verifica i dati."""
    df = df.drop_duplicates().copy()
    if df.empty or df["identificativo"].isna().any() or df["identificativo"].duplicated().any():
        raise ValueError("Il dataset deve contenere clienti con identificativi univoci e non vuoti.")
    for col in feature_cols:
        valori = pd.to_numeric(df[col], errors="coerce").replace([np.inf, -np.inf], np.nan)
        mediana = valori.median()
        if pd.isna(mediana):
            raise ValueError(f"La variabile {col} non contiene valori numerici utilizzabili.")
        if col != "importo_totale_speso":
            mediana = round(mediana)
        df[col] = valori.fillna(mediana)
    if (df[feature_cols] < 0).any().any() or (df["numero_richieste"] < 1).any():
        raise ValueError("Richieste almeno pari a 1; spesa e recenza non possono essere negative.")
    return df

st.set_page_config(page_title="Dashboard Segmentazione Clienti", layout="wide")
st.title("📊 Dashboard Interattiva - Segmentazione Clienti Startup")
st.markdown("Prototipo di analisi comportamentale e clustering della clientela (Corso di Laurea L-31).")

@st.cache_resource
def load_data():
    try:
        df = pd.read_csv("clienti_startup_con_cluster.csv")
    except FileNotFoundError:
        df = pd.read_csv("clienti_startup.csv")
    df = prepara_dati(df)
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(df[feature_cols])
    kmeans_model = KMeans(n_clusters=4, random_state=42, n_init=10)
    df["cluster"] = kmeans_model.fit_predict(X_scaled)
    return df, scaler, kmeans_model

df, scaler, kmeans_model = load_data()

st.sidebar.header("🔍 Filtri Interattivi")
zone_disponibili = ["Tutte"] + list(df['zona'].unique())
zona_selezionata = st.sidebar.selectbox("Seleziona Zona", zone_disponibili)

cat_disponibili = ["Tutte"] + list(df['categoria_servizio_preferita'].unique())
cat_selezionata = st.sidebar.selectbox("Categoria di Servizio Preferita", cat_disponibili)

min_giorni = int(df['giorni_ultima_richiesta'].min())
max_giorni = int(df['giorni_ultima_richiesta'].max())
periodo_selezionato = st.sidebar.slider("Filtra per Periodo (Giorni dall'ultima richiesta)", min_value=min_giorni, max_value=max_giorni, value=(min_giorni, max_giorni))

df_filtrato = df.copy()
if zona_selezionata != "Tutte":
    df_filtrato = df_filtrato[df_filtrato['zona'] == zona_selezionata]
if cat_selezionata != "Tutte":
    df_filtrato = df_filtrato[df_filtrato['categoria_servizio_preferita'] == cat_selezionata]

df_filtrato = df_filtrato[(df_filtrato['giorni_ultima_richiesta'] >= periodo_selezionato[0]) & (df_filtrato['giorni_ultima_richiesta'] <= periodo_selezionato[1])]
st.sidebar.markdown(f"**Clienti visualizzati:** {len(df_filtrato)} su {len(df)}")

st.subheader("👥 Profilo dei Gruppi Individuati")
feature_cols = ["numero_richieste", "importo_totale_speso", "giorni_ultima_richiesta"]
profilo_gruppi = df_filtrato.groupby('cluster')[feature_cols].agg(['mean', 'count']).round(2)
st.dataframe(profilo_gruppi, use_container_width=True)

st.subheader("📈 Analisi Visuale dei Cluster")
col1, col2 = st.columns(2)
with col1:
    fig, ax = plt.subplots(figsize=(7, 5))
    sns.scatterplot(data=df_filtrato, x="numero_richieste", y="importo_totale_speso", hue="cluster", palette="viridis", s=80, ax=ax, alpha=0.8)
    ax.set_title("Richieste vs Importo Speso")
    ax.grid(True, linestyle="--", alpha=0.5)
    st.pyplot(fig)
    plt.close(fig)
with col2:
    fig2, ax2 = plt.subplots(figsize=(7, 5))
    sns.scatterplot(data=df_filtrato, x="giorni_ultima_richiesta", y="importo_totale_speso", hue="cluster", palette="viridis", s=80, ax=ax2, alpha=0.8)
    ax2.set_title("Recenza vs Importo Speso")
    ax2.grid(True, linestyle="--", alpha=0.5)
    st.pyplot(fig2)
    plt.close(fig2)

st.markdown("---")
st.subheader("🔮 Classificazione Automatica di un Nuovo Cliente")
with st.form("form_nuovo_cliente"):
    col_a, col_b, col_c = st.columns(3)
    with col_a:
        nuove_richieste = st.number_input("Numero Richieste", min_value=1, max_value=50, value=12)
    with col_b:
        nuova_spesa = st.number_input("Importo Totale Speso (€)", min_value=10.0, max_value=5000.0, value=750.0)
    with col_c:
        nuovi_giorni = st.number_input("Giorni dall'Ultima Richiesta", min_value=0, max_value=365, value=10)
    submit_btn = st.form_submit_button("Ottieni Gruppo di Appartenenza")

if submit_btn:
    nuovo_record = pd.DataFrame([[nuove_richieste, nuova_spesa, nuovi_giorni]], columns=feature_cols)
    nuovo_scaled = scaler.transform(nuovo_record)
    cluster_predetto = kmeans_model.predict(nuovo_scaled)[0]
    st.success(f"✅ Il nuovo cliente è associato al **Cluster {cluster_predetto}**!")
