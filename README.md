# 📬 Centro Controllo Posta

[![hacs_badge](https://img.shields.io/badge/HACS-Custom-orange.svg)](https://github.com/hacs/integration)
[![version](https://img.shields.io/badge/version-v2.0.1-blue.svg)](https://github.com/SalvatoreITA/Centro-Controllo-Posta/releases)
[![license](https://img.shields.io/badge/license-MIT-yellow.svg)](LICENSE)
[![maintainer](https://img.shields.io/badge/maintainer-Salvatore_Lentini_--_DomHouse.it-green.svg)](https://www.domhouse.it)

## 📖 Descrizione

Custom component per Home Assistant che ti avvisa quando **arriva la posta**: conta le consegne del giorno ogni volta che si apre la cassetta e ti manda una notifica **push** con la **foto** della telecamera, un messaggio su **Telegram** e un annuncio su **Google** e **Alexa**.

Basta un sensore di apertura sulla cassetta e si configura tutto dall'interfaccia.

**Indice:** [Caratteristiche](#caratteristiche) · [Requisiti](#requisiti) · [Installazione](#installazione) · [Configurazione](#configurazione) · [Entità](#entita) · [Come funziona](#funziona) · [Notifiche](#notifiche) · [Card](#card) · [Dal package YAML](#package) · [Problemi comuni](#problemi)

<a id="caratteristiche"></a>

## ✨ Caratteristiche

- **Più cassette**: aggiungi l'integrazione una volta per ogni cassetta (posta, pacchi...).
- **Conteggio** delle consegne di oggi e totali, che sopravvive ai riavvii.
- **Ultima consegna** con data e ora.
- **Antirimbalzo**: se la cassetta si apre più volte di seguito conta una sola consegna.
- **Azzeramento giornaliero** all'orario che vuoi, recuperato al riavvio se Home Assistant era spento.
- **Foto della telecamera** allegata al push e, se vuoi, su Telegram.
- **Fascia oraria** delle notifiche, anche a cavallo della mezzanotte.
- **Annunci vocali intelligenti**: solo con allarme disinserito e qualcuno in casa.
- **Notifiche** push, Telegram, Google e Alexa con un solo blueprint e **messaggi personalizzabili**.

<a id="requisiti"></a>

## 📋 Requisiti

- Home Assistant **2024.11** o successivo.
- Un **sensore di apertura** (`binary_sensor`) sulla cassetta della posta: acceso = aperta.
- *(Facoltativi)*: una telecamera per la foto, un pannello allarme, uno o più sensori di presenza (PIR).
- *(Facoltativi, per le notifiche)*: l'app Home Assistant per il push, un motore TTS per Google, [Alexa Media Player](https://github.com/alandtse/alexa_media_player) per Alexa, l'integrazione [Telegram bot](https://www.home-assistant.io/integrations/telegram_bot/) per Telegram.

<a id="installazione"></a>

## 📦 Installazione

### Opzione A — HACS (consigliata)

1. In HACS apri il menu **⋮ → Repository personalizzati**.
2. Incolla `https://github.com/SalvatoreITA/Centro-Controllo-Posta`, tipo **Integrazione**, poi **Aggiungi**.
3. Cerca **Centro Controllo Posta**, installalo e **riavvia** Home Assistant.

### Opzione B — Manuale

1. Copia la cartella `custom_components/centro_controllo_posta/` dentro `config/custom_components/`.
2. **Riavvia** Home Assistant.

<a id="configurazione"></a>

## ⚙️ Configurazione

Vai in **Impostazioni → Dispositivi e servizi → Aggiungi integrazione** e cerca **Centro Controllo Posta**.

| Campo | Obbligatorio | Descrizione |
| ----- | ----- | ----- |
| **Nome cassetta** | Sì | Es. `Cassetta`: diventa parte degli entity_id. |
| **Sensore cassetta posta** | Sì | Il sensore di apertura (`on` = aperta). |
| **Telecamera (foto)** | No | Da cui prendere la foto alla consegna. |
| **Allarme** | No | Gli annunci vocali partono solo se è disinserito. |
| **Sensori presenza (PIR)** | No | Gli annunci vocali partono solo se almeno uno è acceso. |

Per cambiare qualcosa in un secondo momento usa **Configura**.

<a id="entita"></a>

## 📊 Entità create

Esempio con nome `Cassetta`:

| Entità | Cosa indica |
| ----- | ----- |
| `sensor.posta_cassetta_stato` | `Aperta` / `Chiusa` / `Non disponibile`, con il riepilogo completo negli attributi. |
| `sensor.posta_cassetta_posta_ricevuta` | Consegne di oggi. |
| `sensor.posta_cassetta_posta_totale` | Consegne totali. |
| `sensor.posta_cassetta_ultima_consegna` | Data e ora dell'ultima consegna. |
| `binary_sensor.posta_cassetta_posta` | Acceso se oggi è arrivata posta. |
| `binary_sensor.posta_cassetta_fascia_attiva` | Acceso dentro la fascia oraria delle notifiche. |

**Comandi e impostazioni:**

| Entità | Cosa fa |
| ----- | ----- |
| `switch.posta_cassetta_notifica_push` / `_notifica_google` / `_notifica_alexa` | Canali di notifica (di base è attivo solo il push). |
| `switch.posta_cassetta_foto` | Aggiunge la foto della telecamera (**di base è spento**). |
| `time.posta_cassetta_orario_inizio_notifiche` / `_orario_fine_notifiche` | Fascia oraria delle notifiche (di base 07:00 - 22:00). |
| `time.posta_cassetta_orario_reset` | Quando azzerare la posta di oggi (di base 23:50). |
| `number.posta_cassetta_antirimbalzo` | Aperture entro questi secondi contano come una sola (di base 60). |
| `button.posta_cassetta_azzera` | Azzera subito la posta di oggi. |

<a id="funziona"></a>

## 📬 Come funziona

1. Il postino apre la cassetta: il sensore passa da chiuso ad aperto.
2. Il contatore di oggi e quello totale aumentano di uno.
3. Se sei dentro la fascia oraria, partono le notifiche dei canali attivi.
4. All'orario di reset il conteggio di oggi torna a zero.

> ℹ️ Anche quando ritiri tu la posta la cassetta si apre, quindi conta come una consegna. Con **Azzera posta** riporti il conteggio di oggi a zero.

<a id="notifiche"></a>

## 🔔 Notifiche (blueprint)

[![Importa blueprint](https://my.home-assistant.io/badges/blueprint_import.svg)](https://my.home-assistant.io/redirect/blueprint_import/?blueprint_url=https%3A%2F%2Fgithub.com%2FSalvatoreITA%2FCentro-Controllo-Posta%2Fblob%2Fmain%2Fblueprints%2Fautomation%2Fdomhouse%2Fdh_centro_controllo_posta.yaml)

Importa il blueprint e crea **una sola automazione**, che vale per tutte le cassette:

- **Cassette posta** *(facoltativo)*: limita gli avvisi ad alcune cassette.
- **Dispositivi notifica push**: scegli dalla tendina i telefoni con l'app Home Assistant.
- **Altri servizi notifica push** *(facoltativo)*: per gruppi notify e simili. Ricevono solo il testo, senza foto.
- **Telegram** *(facoltativo)*: uno o più **chat ID** oppure un servizio notify Telegram.
- **Google**: media player e motore TTS.
- **Alexa**: media player di Alexa Media Player.

| Canale | Quando parte |
| ----- | ----- |
| Push | Switch *Notifica push* acceso, dentro la fascia oraria. |
| Telegram | Switch *Foto consegna* acceso e telecamera configurata, dentro la fascia oraria. |
| Google e Alexa | Switch del canale acceso, dentro la fascia oraria, allarme disinserito e presenza in casa (se configurati). |

**Foto:** con lo switch *Foto consegna* acceso e una telecamera configurata, la foto arriva allegata al push e, se lo hai impostato, anche su Telegram. Altrimenti arriva il push normale.

**Messaggi:** puoi cambiare titolo, testo del push, didascalia di Telegram e messaggio vocale. Segnaposto disponibili: `{cassetta}`, `{conteggio}`, `{totale}`, `{ora}`, `{data_ora}`. Per esempio `📭 {cassetta}: {conteggio}ª consegna ({ora})` diventa *📭 Cassetta: 2ª consegna (10:42)*.

> ℹ️ L'invio tramite **chat ID** richiede Home Assistant **2026.3** o successivo e la chat deve essere tra quelle autorizzate nel Telegram bot. Con versioni precedenti usa il servizio notify.

Per le tue automazioni puoi ascoltare l'evento `centro_controllo_posta_evento`: trovi `cassetta`, `conteggio`, `totale`, `ora`, `data_ora`, `foto_url`, `in_fascia`, `allarme_disinserito`, `presenza` e `device_id`.

<a id="card"></a>

## 🎨 Card Lovelace dedicata

Per vedere tutto in plancia c'è la **[DomHouse Posta Card](https://github.com/SalvatoreITA/domhouse-posta-card)**: scegli la cassetta e trova da sola tutte le entità. Si installa da HACS come repository personalizzato di tipo **Dashboard**.

[![Anteprima della DomHouse Posta Card](https://raw.githubusercontent.com/SalvatoreITA/domhouse-posta-card/main/images/preview.png)](https://github.com/SalvatoreITA/domhouse-posta-card)

<a id="package"></a>

## 🔁 Passaggio dal package YAML

Se usi il package **Centro Controllo Posta** di DomHouse.it, rimuovi il file da `packages/`, riavvia, installa l'integrazione con lo stesso sensore e importa il blueprint. Il conteggio riparte da zero.

Nelle tue card sostituisci `counter.conta_posta` con `sensor.posta_cassetta_posta_ricevuta` e `binary_sensor.posta` con `binary_sensor.posta_cassetta_posta`. Gli interruttori ora sono `switch` e non più `input_boolean`.

<a id="problemi"></a>

## 🔧 Problemi comuni

- **La posta non viene contata**: il sensore deve passare da chiuso (`off`) ad aperto (`on`). Se è passato meno tempo dell'**antirimbalzo** dall'ultima consegna, l'apertura viene ignorata.
- **Non arriva nessuna notifica**: controlla di essere dentro la fascia oraria e che lo switch del canale sia acceso.
- **Google e Alexa non parlano**: l'allarme deve essere disinserito e almeno un sensore di presenza acceso, se li hai configurati.
- **La foto non arriva**: accendi *Foto consegna* e scegli la telecamera da **Configura**. Per Telegram serve anche l'**URL interno** in **Impostazioni → Sistema → Rete**.
- **Il push non arriva**: se hai rinominato il telefono in Home Assistant, il nome del servizio può essere diverso. Scrivilo a mano in *Altri servizi notifica push*.

## ☕ Supporta il Progetto

Ogni piccolo supporto fa un'enorme differenza: mi aiuta a mantenere vivo l'entusiasmo e mi stimola a creare e condividere nuove soluzioni per la community. Grazie di cuore per il tuo aiuto! 🚀

[![ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/salvatore_dh)

## 📄 Licenza

Distribuito con licenza [MIT](LICENSE).

## ❤️ Crediti
Sviluppato da [Salvatore Lentini - DomHouse.it](https://www.domhouse.it)
