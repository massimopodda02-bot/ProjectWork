# Project Work L-31 - Segmentazione della clientela

Prototipo con 450 clienti sintetici, StandardScaler, K-Means e dashboard Streamlit.
Configurazione finale: K=4, random_state=42, n_init=10; generatore NumPy con seed=42.

## Esecuzione in Google Colab

1. Aprire un notebook in Google Colab.
2. Aprire `main.py` con un editor che supporti UTF-8 e copiare tutto il contenuto in un'unica cella del notebook.
3. Eseguire la cella: installa le librerie, genera i CSV, stampa le statistiche descrittive, la silhouette e i profili per K=3, 4 e 5, scrive `app.py` e avvia Streamlit.
4. Aprire il link stampato. La dashboard rimane disponibile durante la sessione Colab.

Il file `main.py` usa il proxy di Google Colab: l'avvio completo va eseguito in tale ambiente.
Per una nuova esecuzione, lo script chiude il precedente processo Streamlit del runtime e rigenera i file con gli stessi nomi.

## Consultazione della dashboard in locale

I CSV e `app.py` sono inclusi per consentire anche la consultazione senza Colab.
Aprire un terminale nella cartella del progetto ed eseguire:

```text
python -m pip install streamlit pandas numpy scikit-learn seaborn matplotlib
python -m streamlit run app.py
```

## Dati e periodo di riferimento

La data di riferimento è il 1° novembre 2026. Numero di richieste e importo totale speso sono cumulativi dall'iscrizione di ciascun cliente fino a tale data, all'interno dell'orizzonte simulato 2 novembre 2025 - 1° novembre 2026. Non sono conteggi mensili. La recenza misura i giorni dall'ultima richiesta alla data di riferimento e non può superare i giorni dall'iscrizione.

I CSV forniti contengono 450 identificativi univoci e nessun valore mancante. La preparazione elimina duplicati esatti, converte le tre variabili del modello in valori numerici e sostituisce eventuali valori mancanti/non numerici/non finiti con la mediana della variabile (arrotondata per richieste e giorni). Colonne prive di dati validi, identificativi mancanti o duplicati, valori negativi o un numero di richieste inferiore a uno producono un errore esplicito.

All'avvio della dashboard, dati, StandardScaler e K-Means vengono preparati insieme e conservati in memoria tramite `st.cache_resource`. L'inserimento di un cliente riutilizza scaler e modello senza riaddestrarli e non aggiunge il cliente al CSV. I filtri agiscono solo sulla visualizzazione. Dopo aver sostituito i CSV, riavviare Streamlit per aggiornare la cache.

## Risultati attesi

| K | Silhouette |
|---|---:|
| 3 | 0,6221 |
| 4 | 0,5535 |
| 5 | 0,5549 |

Con K=4 le numerosità sono: cluster 0 = 165, cluster 1 = 96, cluster 2 = 88, cluster 3 = 101. La recenza media del cluster 3 è 8,38 giorni. Il profilo con 14 richieste, spesa di 750 euro e recenza di 10 giorni è assegnato al cluster 0.

K=3 ha la silhouette più elevata; K=4 è scelto per distinguere i profili con poche richieste e interazioni recenti dai clienti con attività moderata. Le etichette numeriche dei cluster non indicano un ordine di valore.

Versioni usate per i risultati riportati: Python 3.13.7, NumPy 2.3.4, pandas 2.3.3 e scikit-learn 1.9.1. In ambienti o versioni diversi verificare nuovamente metriche ed etichette.

## File

- `projectwork.docx`: elaborato modificabile.
- `projectwork.pdf`: elaborato da caricare in piattaforma.
- `main.py`: generatore, analisi e avvio Colab.
- `app.py`: dashboard generata da main.py, utilizzabile anche in locale.
- `clienti_startup.csv`: dataset sintetico.
- `clienti_startup_con_cluster.csv`: stesso dataset con il cluster finale.

I risultati riguardano dati simulati: i possibili effetti su fidelizzazione, costi e ROI non sono stati misurati.
