# SocialDex — Content Integrity Lab (v2.0.0)

[English](README.md)

Laboratorio didattico multiutente Django per pubblicare contenuti, verificarne l'integrità SHA-256 e associare facoltativamente evidenze Ethereum Sepolia. Un hash locale **non** è una firma, prova di identità, marca temporale affidabile o certificazione legale. Nessuna transazione automatica, wallet o servizio a pagamento richiesto. I post sono leggibili da tutti gli utenti registrati: usare solo contenuti sintetici.

## Funzionalità e architettura
- Registrazione, login e logout POST, token CSRF in sessione, CSS locale e autorizzazione lato server delle statistiche amministrative.
- `API/proof.py`: impronta versionata di titolo, corpo e nonce casuale a 256 bit. Array JSON `["socialdex-content-v2", title, content, nonce]`, UTF-8, senza spazi aggiuntivi o escape ASCII, digest SHA-256 esadecimale minuscolo. Stringhe Unicode esatte, senza normalizzazione nel motore. I form Django rimuovono spazi ai bordi. Il nonce viene incluso nell'esportazione; non è cifratura.
- `API/views.py`: feed autenticato, ricerca per sottostringa senza distinzione di maiuscole, statistiche utenti, JSON paginato (25 post per pagina). Pubblicazione offline. Nessun percorso di modifica, admin senza aggiunta o modifica dei post; chi controlla il database può comunque alterare o eliminare dati. Per rilevare la sostituzione congiunta di testo e hash occorre conservare una prova indipendente.
- `API/utils.py`: verifica RPC facoltativa di payload esatto (32 byte), rete Sepolia, ricevuta, valore zero, destinatario nullo, blocco canonico e altezza finalizzata. Richiede un RPC HTTPS fidato; non è un light client né una prova autonoma di consenso. Evidenza memorizzata con digest e data del controllo. Il comando `verify_anchor` è riservato all'operatore da terminale, non esposto sul web. Nessuna firma o trasmissione integrata.
- `verify_proof.py`: verifica indipendente offline dell'esportazione JSON, limitata a titolo/corpo; non verifica autore, data locale, metadati o ancoraggio.

## Test offline senza dipendenze
```bash
python -m unittest API.test_proof -v
python demo.py
python verify_proof.py proof-export-demo.json
```

## Avvio in GitHub Codespaces privato
```bash
python -m pip install -r requirements.txt
python setup_demo.py
export DJANGO_DEBUG=True
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py migrate --noinput
python manage.py test API.tests accounts.tests -v 2
python manage.py runserver 0.0.0.0:8000
```
Apri la porta 8000 mantenendola **Private**. Registra un account fittizio, pubblica un post sintetico, apri i dettagli e premi **Export proof JSON** per scaricare il file formattato `proof-export-<id>.json`. Carica il file scaricato dal computer nel Codespace prima di verificarlo con `python verify_proof.py proof-export-<id>.json` (sostituisci `<id>` con l’ID del post). Controlla lo stato `Local proof only`. Verifica il file con il comando precedente; modifica titolo o testo in una copia e ripeti (codice di uscita 1). Prova ricerca, logout, secondo utente e persistenza dopo riavvio. In locale usare il server di sviluppo su http://127.0.0.1:8000. `setup_demo.py` non sovrascrive un `.env` esistente. Origini CSRF specifiche del Codespace autorizzate solo in debug; protezione attiva. Dopo login/logout ricaricare un modulo nuovo, non reinviare quello vecchio. Registrazione e pubblicazione verificate manualmente nel browser con porta privata Codespaces; non sono state collaudate tutte le combinazioni di browser e proxy.

## Evidenza Sepolia facoltativa
L'invio automatico con chiave privata è stato deliberatamente sostituito da firma esterna e verifica in sola lettura. Per un eventuale test reale usare un firmatario separato dedicato esclusivamente alla testnet. Se si dispone già di un wallet Sepolia finanziato con token di test, inviare una transazione di valore zero al destinatario `0x0000000000000000000000000000000000000000`, con dati esattamente `0x` seguito dai 64 caratteri hex del digest del post (byte raw, non testo ASCII). Non trasferire fondi reali, non usare mainnet, non pubblicare dati personali. Sono necessarie gas fee di testnet. Non salvare chiavi private nell'app. Dopo la finalizzazione impostare `SEPOLIA_RPC_URL` nel `.env` privato a un endpoint fidato HTTPS ed eseguire:
```bash
python manage.py verify_anchor POST_ID 0xTRANSACTION_HASH
```
Sostituire i segnaposto con ID numerico del post e hash della transazione (66 caratteri). Il comando rifiuta rete errata, transazioni non finalizzate, fallite, incongruenti o risposte RPC non valide. Non ci sono retry o polling automatici. L'evidenza verificata viene salvata in cache: rieseguire il comando per ricontrollarla. Non dimostra l'identità dell'autore né rappresenta una marca temporale qualificata. I test automatici utilizzano risposte RPC simulate. Il 3 dicembre 2026 è stato completato anche un collaudo reale su Sepolia (vedi sotto). Firma esterna in ambiente Python separato con `eth-account==0.14.0`, wallet di prova cifrato fuori dalla repository ed endpoint RPC pubblico HTTPS. L’applicazione resta in sola lettura rispetto alla blockchain.

## Aggiornamento e sicurezza
Salvare un backup della repository e degli eventuali dati originali fuori da Git. Database nuovo `socialdex-v2.sqlite3` separato, nessuna importazione automatica dei dati precedenti. Migrazioni iniziali conservate, aggiunta campi prova e rimozione profilo IP. Non applicare al database originale senza revisione. Vecchi hash del solo corpo non sono compatibili con il nuovo protocollo. Niente tracciamento IP, chiavi private, filtro parole (non era moderazione reale), API pubblica, rate limiting, pubblicazione in produzione o audit indipendente. Per azzerare il laboratorio archiviare e rimuovere soltanto il database v2 a server spento. Non pubblicare `.env`, database, esportazioni con dati reali o segreti; controllare lo storico Git e revocare eventuali credenziali esposte.

## Stato delle verifiche
Python 3.13.5 nell'ambiente di revisione: 23 test offline superati, inclusi casi RPC simulati; demo, CLI e compilazione dei sorgenti riuscite. Il 3 dicembre 2026 il manutentore ha riportato 23/23 test offline (0,003 s), demo e verifica CLI riuscite, installazione Django 5.2.20, `pip check` senza conflitti, system check senza problemi, nessuna migrazione mancante, migrazioni completate e 12/12 test di integrazione Django (4,669 s) in GitHub Codespaces. Verifiche manuali nel browser: registrazione/login, pubblicazione offline, integrità locale, download automatico JSON, verifica indipendente del file scaricato, rifiuto della copia alterata, ricerca e persistenza dopo riavvio. I 35 test automatici sono stati superati prima della modifica del download; la riesecuzione finale e la matrice GitHub Actions (Python 3.12/3.14) devono essere verificate prima della release. Completato anche un collaudo reale su Sepolia (vedi sotto). Sviluppo assistito dall'AI a fini formativi e di portfolio; comprendere e verificare il codice prima di utilizzarlo.

## Collaudo reale Sepolia — 3 dicembre 2026
I log Codespaces del manutentore, le schermate e il JSON esportato documentano il collaudo riuscito di un post sintetico, `Purchase Order 001`. Un wallet di prova cifrato è stato finanziato con token gratuiti di un faucet; un firmatario separato ha trasmesso il digest esatto in byte raw con una transazione di valore zero. SocialDex ha rifiutato la transazione prima della finalizzazione e l’ha accettata dopo. Feed e dettaglio hanno mostrato `Sepolia verified (cached)`; il JSON scaricato conteneva l’evidenza e la verifica indipendente offline dell’integrità è riuscita.

- Rete: Sepolia (11155111); blocco: 12263843; orario del blocco: 03/12/2026, 15:28:48 UTC (16:28:48 italiane).
- Transazione: [0x3bf944773ef561c76880027635ee908a31a85e16419b0f8c682e7a4efbc9f222](https://sepolia.etherscan.io/tx/0x3bf944773ef561c76880027635ee908a31a85e16419b0f8c682e7a4efbc9f222).
- Verifica effettuata alle 15:48:00 UTC (16:48 italiane).
- Provider utilizzato: PublicNode (`https://ethereum-sepolia-rpc.publicnode.com`); token di test gratuiti, nessun fondo reale utilizzato.

Un singolo collaudo reale riuscito non equivale a una validazione esaustiva di tutti i provider né alla prontezza per la produzione. L’evidenza dipende dall’RPC fidato configurato; `verify_proof.py` non valida autonomamente l’ancoraggio esportato. Non è una certificazione legale né una marca temporale qualificata.
