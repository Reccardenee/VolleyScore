## Come leggere questo manuale

Questa guida è pensata per chi **usa** VolleyScore, non per chi lo sviluppa. Non serve saper programmare, non serve conoscere OBS in profondità e non serve un account: bastano un PC, il programma giusto e un po' di ordine prima della partita.

Il manuale è organizzato in due percorsi. Puoi leggere solo quello che ti riguarda, oppure entrambi se sei la stessa persona che gestisce il tabellone e monta la diretta.

- **Percorso operatore** (Parte 2): avvii il programma, prepari le squadre e gestisci punti, set, timer e timeout durante la partita.
- **Percorso regia/OBS** (Parte 3): aggiungi il tabellone alla scena di OBS e lo fai vedere al pubblico.
- **Parte 4**: checklist del giorno partita, problemi comuni, backup e glossario.

Alcuni box ricorrenti ti aiutano a distinguere le informazioni:

> **In pratica.** È il riassunto di quello che devi fare, senza giri di parole.

> **Attenzione.** Un comportamento che può farti perdere dati o creare confusione se non lo conosci.

> **Consiglio.** Una scorciatoia o un'abitudine che semplifica la giornata.

Le etichette inglesi che compaiono nella grafica degli overlay — *SETS*, *POINTS*, *MATCH TIME*, *TIMEOUTS*, *LAST 5 POINTS*, *SUBSTITUTION*, *IN*, *OUT* — fanno parte del disegno del tabellone e restano in inglese. Il pannello di controllo, invece, si può usare in italiano: in alto a destra trovi i pulsanti **EN** e **IT**.

<div class="toc">
<ul class="toc-list">
<li class="part">Parte 1 — Capire VolleyScore</li>
<li>1. Cos'è VolleyScore</li>
<li>2. Come si inserisce nella diretta</li>
<li>3. Cosa serve per iniziare</li>
<li>4. Il pannello in 30 secondi</li>
<li class="part">Parte 2 — Percorso operatore</li>
<li>5. Avviare e collegarsi</li>
<li>6. Preparare la partita</li>
<li>7. Gestire la partita</li>
<li>8. Le regole automatiche</li>
<li>9. Scorciatoie da tastiera</li>
<li>10. Fine partita e nuova partita</li>
<li class="part">Parte 3 — Percorso regia/OBS</li>
<li>11. Aggiungere gli overlay a OBS</li>
<li>12. La scena consigliata</li>
<li>13. Il pannello dentro OBS</li>
<li>14. Le formazioni in onda</li>
<li>15. Se OBS non mostra quello che deve</li>
<li class="part">Parte 4 — Insieme</li>
<li>16. Checklist del giorno partita</li>
<li>17. Problemi comuni</li>
<li>18. Dove sono i dati e come fare backup</li>
<li>19. Glossario</li>
<li class="part">Appendici</li>
<li>A. URL e misure degli overlay</li>
<li>B. Scorciatoie predefinite</li>
</ul>
</div>

# Parte 1 — Capire VolleyScore

## 1. Cos'è VolleyScore

VolleyScore è un **tabellone segnapunti digitale per la pallavolo**, pensato per le dirette video. Sul video della partita aggiunge una grafica ordinata con i nomi delle squadre, i loghi, il punteggio, i set vinti, chi sta servendo, il tempo di gioco, i timeout e, se vuoi, le formazioni e gli ultimi punti.

Si usa da un normale browser. Il programma gira sul PC della regia; il pannello di controllo può stare sullo stesso PC oppure su un telefono o un tablet collegati alla stessa rete. Ogni modifica arriva a OBS **in tempo reale**: premi “+” e il punteggio cambia in onda nello stesso momento.

### Cosa vede il pubblico

- il tabellone con nomi, loghi, punti e set;
- il pallino o l'icona che indica chi serve;
- eventualmente il cronometro della partita;
- eventualmente i timeout chiamati;
- eventualmente gli ultimi cinque punti;
- eventualmente il riepilogo di tutti i set;
- eventualmente le formazioni delle due squadre.

### Cosa fa e cosa non fa

| VolleyScore fa questo | VolleyScore non fa questo |
|---|---|
| Mostra punteggio, set, servizio, timer e timeout | Non trasmette il video né l'audio della partita |
| Aggiorna la grafica in tempo reale | Non sostituisce OBS o la piattaforma di streaming |
| Si comanda da PC, telefono o tablet | Non richiede internet per funzionare |
| Salva tutto sul PC della regia | Non richiede account, abbonamenti o cloud |
| Esporta il referto della partita | Non gestisce iscrizioni, calendari o arbitraggi |

> **In pratica.** OBS fa la regia e manda in onda il video. VolleyScore gli fornisce i “cartelli” con il punteggio da sovrapporre. Sono due programmi che lavorano insieme sullo stesso PC.

## 2. Come si inserisce nella diretta

<figure>
  <img src="assets/manuale/schema-diretta.png" alt="Schema: PC della regia con VolleyScore e OBS, piattaforma di streaming, pubblico e telefono sulla stessa rete">
  <figcaption>Il tabellone gira sul PC della regia, OBS lo sovrappone al video e il telefono comanda il punteggio sulla stessa rete Wi-Fi.</figcaption>
</figure>

Il funzionamento si capisce in tre passaggi:

1. **Sul PC della regia** parte `server.exe`, cioè il “cervello” di VolleyScore. Tiene il punteggio e lo comunica a chi lo chiede.
2. **OBS** apre le pagine di VolleyScore come *sorgenti browser*, cioè come se fossero piccoli siti web trasparenti. Le sovrappone al video della partita.
3. **Il pannello di controllo** (nel browser) cambia il punteggio. La modifica arriva subito a OBS, senza dover ricaricare nulla.

Il telefono o il tablet non hanno un'app da installare: aprono semplicemente la pagina del pannello sul PC, sfruttando il Wi-Fi della palestra.

| Ruolo | Cosa fa | Cosa usa |
|---|---|---|
| **Operatore** | Aggiorna punti, set, servizio, timer e timeout | Pannello nel browser, anche da telefono |
| **Regia** | Prepara la scena, le sorgenti e va in onda | OBS Studio |
| **Pubblico** | Guarda la partita con la grafica | La diretta streaming |

Spesso operatore e regia sono la stessa persona: in quel caso basta un PC con OBS e, se vuoi, un telefono come “telecomando” per non dover passare da una finestra all'altra.

> **Attenzione.** La finestra nera di `server.exe` deve restare aperta per tutta la partita. Se la chiudi, il tabellone smette di aggiornarsi. Puoi ridurla a icona, ma non chiuderla.

> **Consiglio.** Il tabellone funziona anche se cade internet: resta tutto nella rete locale. In quel caso il problema riguarda la diretta streaming, non il punteggio. Se internet torna, la diretta riparte; il tabellone non si è mai fermato.

## 3. Cosa serve per iniziare

| Ti serve | A cosa serve | Note |
|---|---|---|
| Un PC Windows 10 o 11 | Esegue VolleyScore e OBS | Meglio se lo stesso PC della regia |
| Il file `server.exe` | Avvia il tabellone | Va tenuto nella sua cartella, non spostato da solo |
| Un browser | Mostra il pannello di controllo | Edge, Chrome o Firefox vanno bene |
| OBS Studio | Manda in onda video e grafica | Va installato a parte |
| La stessa rete Wi-Fi | Collega telefono o tablet al pannello | Wi-Fi normale, non “ospiti” |
| Internet | Serve per la diretta streaming | Non serve per il tabellone |
| Loghi in PNG o JPG | Personalizzano le squadre | Opzionali, ma fanno molta differenza |

Se hai ricevuto un file ZIP, **estrailo tutto in una cartella** (ad esempio `Documenti\VolleyScore`) e avvia `server.exe` da lì. Non lanciare l'exe direttamente dall'interno dello ZIP: il programma ha bisogno di creare e leggere alcuni file accanto a sé.

> **Consiglio.** Tieni la cartella di VolleyScore sempre nello stesso posto. Dentro ci sono il punteggio salvato, i loghi caricati e i registri delle partite: se sposti solo l'exe, il programma non li trova più.

## 4. Il pannello in 30 secondi

Il pannello è la pagina che usi per comandare tutto. È diviso in tre schede: **Partita**, **Squadre** e **Impostazioni**.

<figure>
  <img src="assets/manuale/pannello-match.png" alt="Pannello di controllo, scheda Partita, con i numeri che indicano le zone principali">
  <figcaption>La scheda Partita. I numeri richiamano le sei zone che userai di più durante la partita.</figcaption>
</figure>

| Numero | Zona | A cosa serve |
|---|---|---|
| 1 | Punti e set della squadra di casa | Aggiungi o togli punti e set |
| 2 | Punti e set della squadra ospite | Aggiungi o togli punti e set |
| 3 | Servizio | Indica chi sta servendo |
| 4 | Visualizzazione overlay | Accende e spegne set, timer, timeout e storico |
| 5 | Cronometro | Avvia, mette in pausa, riprende o azzera il tempo |
| 6 | Timeout | Registra i timeout chiamati dalle due squadre |

In alto trovi anche lo stato della connessione (“Connesso”), il pulsante **Guida** e i pulsanti **EN** / **IT** per cambiare lingua. La scelta della lingua resta memorizzata in quel browser.

### Le tre schede

- **Partita**: tutto ciò che serve mentre si gioca. Punteggio, set, servizio, timer, timeout, overlay e anteprime.
- **Squadre**: nome della partita, nomi delle squadre, loghi, colori e sei giocatori per squadra.
- **Impostazioni**: PIN, tema grafico, indirizzi per OBS, scorciatoie da tastiera, backup, esportazione e reset.

### Le anteprime

Nella scheda Partita, in fondo, trovi le **anteprime degli overlay**: sono copie in miniatura di quello che OBS sta mostrando. Si aggiornano in tempo reale, quindi puoi controllare la grafica senza passare a OBS. Il collegamento “apri in una nuova scheda” apre l'overlay a dimensione piena.

> **In pratica.** I pulsanti **+** e **−** salvano subito. Se invece scrivi un numero a mano nella casella, premi **Aggiorna tabellone** per mandarlo in onda. È l'unica differenza che devi ricordare.

# Parte 2 — Percorso operatore

## 5. Avviare e collegarsi

### 5.1 Primo avvio sul PC

1. Apri la cartella di VolleyScore ed esegui `server.exe` con un doppio clic.
2. Se Windows chiede il permesso del firewall, **consenti l'accesso**. Serve per far collegare il telefono e, se OBS è su un altro PC, anche OBS.
3. Si apre una finestra nera con poche righe di testo. Tra queste c'è l'indirizzo del pannello, ad esempio `http://192.168.1.95:8000/control_panel`.
4. **Lascia aperta la finestra nera** per tutta la durata dell'evento.
5. Apri il browser sul PC e vai a `http://localhost:8000/control_panel`.

> **Attenzione.** Se hai negato per errore il permesso del firewall, il pannello funziona sul PC ma il telefono non riesce a collegarsi. Chiudi il programma, riaprilo e accetta il permesso quando Windows lo chiede.

### 5.2 Aprire il pannello sul PC

L'indirizzo da usare sul PC della regia è sempre:

```
http://localhost:8000/control_panel
```

Puoi salvarlo tra i preferiti con un nome chiaro, ad esempio “VolleyScore – pannello”. Se la pagina non si apre, il programma non è in esecuzione oppure la porta 8000 è già occupata: vedi la sezione 17.

### 5.3 Collegarsi da telefono o tablet

1. Collega il telefono alla **stessa rete Wi-Fi** del PC. Evita le reti “ospiti” delle palestre: spesso impediscono ai dispositivi di parlarsi.
2. Sul PC, nella scheda **Partita**, scorri fino in fondo: trovi un **codice QR**.
3. Inquadra il QR con la fotocamera del telefono e apri il link.
4. In alternativa, scrivi nel browser del telefono l'indirizzo mostrato nella finestra nera, ad esempio `http://192.168.1.95:8000/control_panel`.

<figure>
  <img src="assets/manuale/pagina-guida.png" alt="Pagina Guida integrata con le istruzioni rapide">
  <figcaption>Il pulsante “Guida” apre una pagina con le istruzioni essenziali, utile anche da telefono.</figcaption>
</figure>

Puoi tenere aperti più dispositivi contemporaneamente: il PC, un telefono e un tablet vedono lo stesso punteggio e si aggiornano insieme. Di solito però è meglio che **una sola persona** gestisca il punteggio, per evitare doppie modifiche.

> **Consiglio.** Aggiungi la pagina del pannello alla schermata Home del telefono: si apre con un tocco e sembra un'app.

> **Attenzione.** Senza PIN, chiunque sia sulla stessa rete e conosca l'indirizzo può aprire il pannello e modificare il punteggio. Nelle palestre con Wi-Fi aperto è meglio impostare un PIN.

### 5.4 Proteggere il pannello con un PIN

1. Vai nella scheda **Impostazioni**.
2. Nella sezione **Protezione PIN**, premi **Imposta PIN**.
3. Inserisci un PIN di **4 cifre** e confermalo.
4. Se esiste già un PIN, il programma chiede prima quello attuale.

Da quel momento, ogni dispositivo chiede il PIN una volta e poi lo ricorda in quel browser. Il PIN protegge i comandi principali: punteggio, timer, timeout, reset e impostazioni. Non è una protezione assoluta dei dati: serve soprattutto a evitare tocchi accidentali o scherzi durante la partita.

> **Attenzione.** Il PIN si può cambiare, ma non si può disattivare dal pannello. Se lo dimentichi, vedi la sezione 17: potrebbe essere necessario ripristinare un backup della configurazione.

<figure>
  <img src="assets/manuale/pannello-impostazioni.png" alt="Scheda Impostazioni con la protezione PIN e i colori del tema">
  <figcaption>Nella scheda Impostazioni trovi il PIN e i colori condivisi dagli overlay.</figcaption>
</figure>

## 6. Preparare la partita

La preparazione si fa con calma, prima di andare in onda. La scheda **Squadre** contiene tutto ciò che riguarda l'aspetto delle due compagini.

<figure>
  <img src="assets/manuale/pannello-squadre.png" alt="Scheda Squadre con nomi, loghi, colori e sei giocatori per squadra">
  <figcaption>Nella scheda Squadre puoi impostare nomi, loghi, colori e le formazioni.</figcaption>
</figure>

### 6.1 Nomi e titolo della partita

- **Titolo partita**: compare nella testata del tabellone e nell'esportazione. Scrivi qualcosa di breve, ad esempio “Finale U18” o “Gara 1 – Playoff”.
- **Nome squadra**: è il nome che vedrà il pubblico. Puoi usare il nome completo o una sigla riconoscibile.
- **Logo**: carica un file PNG o JPG. Un'immagine quadrata, con sfondo trasparente se possibile, dà il risultato migliore. Il logo viene salvato sul PC e resta anche dopo il riavvio.

### 6.2 Colori delle squadre

Ogni squadra ha due colori: uno **principale** e uno **secondario**. Sono usati per la barra accanto al logo e per le intestazioni delle formazioni. Scegli colori ben distinguibili e leggibili sul video, evitando il bianco puro su sfondi chiari.

### 6.3 Le formazioni

Inserisci i nomi dei **sei giocatori** di ciascuna squadra nelle caselle da 1 a 6. Le posizioni corrispondono a quelle mostrate negli overlay delle formazioni:

- POS 1, POS 2, POS 3, POS 4, POS 5, POS 6.

Se una casella resta vuota, l'overlay mostra un trattino. Puoi cambiare i nomi quando vuoi: verranno aggiornati anche gli overlay già aperti.

### 6.4 Il tema degli overlay

Nella scheda **Impostazioni**, la sezione **Tema overlay** controlla i colori condivisi da tabellone, set, cronometro, timeout e storico:

- sfondo (alto) e sfondo (basso), che formano la sfumatura;
- accento e accento secondario, per numeri e dettagli;
- bordo.

Dopo aver scelto i colori, premi **Applica tema**. Le formazioni non seguono il tema: usano i colori delle singole squadre.

> **Consiglio.** Prima di scegliere i colori, guarda un'anteprima su uno sfondo simile a quello della palestra o del video. Un tema scuro con accenti chiari di solito si legge bene anche in streaming.

### 6.5 Salvare le impostazioni delle squadre

Le modifiche a nomi, loghi, colori e giocatori non sono automatiche: quando hai finito, premi **Salva impostazioni squadre**. Se cambi idea, ricarica la pagina prima di salvare per tornare ai valori precedenti.

### 6.6 Le scorciatoie da tastiera (facoltative)

Nella scheda **Impostazioni**, la sezione **Scorciatoie da tastiera** permette di comandare la partita senza mouse. Puoi cambiare un tasto cliccandoci sopra e premendo la nuova combinazione, oppure rimuoverlo con la **×**. Le scorciatoie predefinite sono nella sezione 9 e nell'Appendice B.

## 7. Gestire la partita

Questa è la parte che userai di più. Tutto si trova nella scheda **Partita**.

### 7.1 Punti

- Usa **+** e **−** accanto ai punti della squadra che ha segnato. Ogni clic salva e aggiorna OBS immediatamente.
- Se scrivi un numero nella casella, premi **Aggiorna tabellone** per applicarlo. Senza quel pulsante il numero resta solo nel pannello.
- Quando aggiungi un punto con **+**, il servizio passa automaticamente a quella squadra. Se non è corretto, cambialo con i pulsanti del servizio.
- Per correggere un punto in più, usa **−**. Non c'è un pulsante “annulla”: la correzione è sempre manuale.

> **In pratica.** Il modo più sicuro per aggiornare il punteggio è usare **+** e **−**. Le caselle numeriche servono soprattutto per correzioni o per impostare un punteggio di partenza.

### 7.2 Set

Il contatore dei set si aggiorna da solo quando un set finisce. I pulsanti **+** e **−** accanto ai set servono solo per correzioni o situazioni particolari.

Il numero del set in corso segue i set vinti: all'inizio è il set 1, poi passa al 2 quando una squadra vince il primo set, e così via fino al quinto.

> **Attenzione.** Se abbassi il contatore dei set, il numero del set in corso si ricalcola. Non viene cancellata la cronologia, ma il tabellone può sembrare “tornato indietro”. Usa questa correzione solo se sei sicuro.

### 7.3 Servizio

I tre pulsanti **Servizio casa**, **Nessun servizio** e **Servizio ospiti** indicano chi sta servendo. Il tabellone mostra l'indicatore corrispondente. Puoi cambiarlo in qualsiasi momento, anche con la barra spaziatrice se usi le scorciatoie.

### 7.4 Cronometro

Il cronometro conta il tempo della partita.

- **Avvia** fa partire il conteggio da zero.
- **Pausa** ferma il tempo esattamente dove si trova.
- **Riprendi** continua da dove avevi fermato.
- **Azzera** riporta a `00:00` e ferma il conteggio.

Il cronometro parte da solo quando viene segnato il primo punto, se non è già stato avviato. Il tempo viene salvato insieme al resto della configurazione.

> **Attenzione.** Il pulsante **Reset partita** non azzera il cronometro. Se vuoi ripartire da zero, usa il pulsante **Azzera** accanto al cronometro. Inoltre, se chiudi e riapri il programma mentre il cronometro è in funzione, il tempo continua a scorrere: azzera prima di una nuova partita.

### 7.5 Timeout

Ogni squadra ha **due timeout per set**. I pallini mostrano quanti ne restano; il numero tra parentesi, ad esempio `(2/2)`, è il conteggio.

- **+** registra un timeout chiamato.
- **−** annulla o corregge un timeout.
- Quando inizia un nuovo set, i timeout tornano automaticamente a due per squadra.

<figure>
  <img src="assets/manuale/pannello-timer-timeout.png" alt="Cronometro e timeout nel pannello">
  <figcaption>Cronometro e timeout. I pallini pieni indicano i timeout già usati.</figcaption>
</figure>

### 7.6 Mostrare e nascondere gli overlay

Nella sezione **Visualizzazione overlay** trovi quattro pulsanti:

- **Tutti i set**: il riepilogo dei cinque set;
- **Cronometro**: il tempo di gioco;
- **Timeout**: i timeout chiamati;
- **Storico punti**: gli ultimi cinque punti.

Il tabellone principale è **sempre visibile**. Gli altri overlay si accendono e si spengono con un clic e compaiono con una dissolvenza morbida. Lo stato viene salvato: se riavvii il programma, ritrovi gli overlay come li avevi lasciati.

> **Consiglio.** Tieni spenti gli overlay che non servono e accendili solo nel momento giusto: la grafica resta pulita e il pubblico legge meglio il punteggio.

### 7.7 Ultimi cinque punti e set precedenti

Nel pannello trovi due riquadri utili per il commento e per controllare la partita:

- **Ultimi 5 punti**: gli ultimi punteggi registrati, dal più recente al più vecchio.
- **Set precedenti**: i risultati dei set già conclusi. Vengono compilati automaticamente; puoi aggiungere o correggere un set con **Aggiungi punteggio set**.

<figure>
  <img src="assets/manuale/pannello-storico.png" alt="Riquadri Ultimi 5 punti e Set precedenti">
  <figcaption>Lo storico nel pannello. Gli stessi dati alimentano gli overlay degli ultimi punti e di tutti i set.</figcaption>
</figure>

### 7.8 Se sbagli qualcosa

Non c'è un tasto “annulla” generale. Puoi però correggere quasi tutto:

1. **Punteggio sbagliato**: usa **−** per togliere il punto in più, poi **+** sulla squadra giusta.
2. **Set sbagliato**: correggi con **+** o **−** accanto ai set.
3. **Set chiuso per errore**: correggi i set e il riquadro “Set precedenti”. Se la situazione è compromessa, esporta quello che puoi e usa **Reset partita**.
4. **Timeout sbagliato**: usa **−** per annullarlo.

> **Attenzione.** Quando un set viene chiuso, il punteggio torna a `0–0` e il risultato viene registrato. Non è possibile “riaprire” il set con un semplice clic: meglio correggere subito, prima di andare avanti.

### 7.9 Sostituzioni

Quando un giocatore esce e un altro entra, nella scheda **Partita** trovi il riquadro **Sostituzione**, che manda in onda la grafica dedicata.

<figure>
  <img src="assets/manuale/pannello-sostituzione.png" alt="Riquadro Sostituzione nel pannello di controllo">
  <figcaption>Il riquadro Sostituzione: squadra, chi esce, chi entra, tipo e durata.</figcaption>
</figure>

1. Scegli la **squadra** con i due pulsanti in alto.
2. In **Giocatore che esce** scegli la posizione: l'elenco mostra la formazione inserita nella scheda **Squadre**. Se la posizione è vuota, o se scegli **Altro giocatore…**, compare una casella dove scrivere il nome.
3. In **Giocatore che entra** scrivi il nome.
4. Scegli il tipo: **Temporanea** (il giocatore uscito potrà rientrare) oppure **Definitiva** (non rientra). Il tipo non compare nella grafica: serve per il pulsante **Rientro** e per l'esportazione.
5. Premi **Mostra grafica**.

<figure class="compact">
  <img src="assets/manuale/overlay-sostituzione.png" alt="Overlay della sostituzione con giocatore che entra, giocatore che esce e tipo">
  <figcaption>L'overlay: in verde chi entra (<em>IN</em>), in rosso chi esce (<em>OUT</em>). La colonna a sinistra prende il colore di sfondo del logo della squadra.</figcaption>
</figure>

La grafica compare con una dissolvenza, resta in onda per i secondi indicati in **In onda (s)** (8 se non cambi nulla) e poi sparisce da sola. Con **0** resta in onda finché non premi **Nascondi grafica** oppure `Ctrl + 5`. Lo stesso pulsante, a grafica spenta, diventa **Mostra ultima** e rimanda in onda l'ultima sostituzione.

Altre cose da sapere:

- **Aggiorna formazione.** Se la casella è spuntata, il nuovo giocatore prende il posto di quello uscito nella formazione: le formazioni in onda (capitolo 14) si aggiornano da sole, senza riscrivere i nomi nella scheda **Squadre**.
- **Rientro.** Sotto il riquadro c'è l'elenco delle ultime sostituzioni. Accanto a ogni sostituzione **temporanea** compare il pulsante **Rientro**: con un tocco il giocatore originale torna in formazione e in onda va la grafica con i nomi invertiti (entra chi era uscito). Ogni sostituzione temporanea può rientrare una sola volta.
- **Contatore.** Sopra l'elenco vedi quante sostituzioni ha fatto ciascuna squadra nel set in corso. È solo un'informazione: il programma non blocca nulla.
- **Due sostituzioni ravvicinate.** Se ne mandi una nuova mentre l'altra è ancora in onda, la grafica si cambia da sola con una breve dissolvenza.
- **Nessun pulsante in Visualizzazione overlay.** Questa grafica non si accende e spegne come le altre: compare quando premi **Mostra grafica** e sparisce da sola.
- **Esportazione e nuova partita.** Le sostituzioni vengono salvate nel file JSON dell'esportazione della partita. Quando azzeri la partita, l'elenco si svuota.

## 8. Le regole automatiche

VolleyScore applica le regole base della pallavolo, così non devi ricordarti ogni volta cosa azzerare.

### 8.1 Quando finisce un set

Un set si chiude quando una squadra raggiunge:

- **25 punti** con almeno **2 punti di vantaggio**, nei set 1, 2, 3 e 4;
- **15 punti** con almeno **2 punti di vantaggio**, nel quinto set.

Se il punteggio è in parità o il vantaggio è di un solo punto, il set continua. Ad esempio `24–24` non chiude il set: si va avanti finché una squadra non prende due punti di scarto.

### 8.2 Cosa succede automaticamente

Quando il set si chiude, il programma:

1. registra il risultato del set;
2. aggiunge un set vinto alla squadra che ha fatto più punti;
3. porta il punteggio a `0–0`;
4. passa al set successivo, fino al quinto;
5. riporta i timeout a due per squadra.

### 8.3 Il quinto set

Il quinto set si gioca a 15 punti, sempre con due punti di scarto. Quando finisce, il punteggio torna a `0–0` ma **la colonna del quinto set conserva il risultato finale**. Non esiste un sesto set: il tabellone resta sul quinto.

### 8.4 Cosa non viene azzerato

- **Il cronometro** non si ferma e non si azzera quando finisce un set. Continua a contare il tempo della partita.
- **I nomi delle squadre, i loghi, i colori e il PIN** restano sempre.
- **Le formazioni** restano finché non le cambi o non usi Reset partita.

## 9. Scorciatoie da tastiera

Le scorciatoie funzionano quando la scheda del pannello ha il focus. Vengono ignorate mentre scrivi in una casella di testo o quando è aperta una finestra di conferma.

| Azione | Tasto predefinito |
|---|---|
| Punto casa / ospiti | `1` / `2` |
| Togli punto casa / ospiti | `Maiusc + 1` / `Maiusc + 2` |
| Set casa / ospiti | `3` / `4` |
| Togli set casa / ospiti | `Maiusc + 3` / `Maiusc + 4` |
| Cambia servizio (nessuno → casa → ospiti) | `Spazio` |
| Avvia / metti in pausa / riprendi il cronometro | `T` |
| Azzera il cronometro | `Maiusc + T` |
| Timeout casa / ospiti | `U` / `I` |
| Togli timeout casa / ospiti | `Maiusc + U` / `Maiusc + I` |
| Mostra/nascondi set, timer, timeout, storico | `Ctrl + 1` / `2` / `3` / `4` |
| Nascondi la grafica Sostituzione / rimanda in onda l'ultima | `Ctrl + 5` |
| Vai a Partita / Squadre / Impostazioni | `Alt + 1` / `2` / `3` |

Tutte le combinazioni si possono cambiare in **Impostazioni → Scorciatoie da tastiera**. Se un tasto va in conflitto con una scorciatoia di OBS o del browser, cambialo da lì.

## 10. Fine partita e nuova partita

### 10.1 Esportare il referto

Prima di azzerare tutto, esporta il risultato. Vai in **Impostazioni → Esporta partita** e premi **Vai a Esporta partita**.

<figure>
  <img src="assets/manuale/pagina-export.png" alt="Pagina Esporta partita con i pulsanti JSON e CSV">
  <figcaption>La pagina di esportazione offre due formati: JSON completo e CSV punto per punto.</figcaption>
</figure>

La pagina di esportazione è in inglese; i due pulsanti sono:

- **Download as JSON**: il riepilogo completo della partita (squadre, set, cronologia, timeout, durata). È il formato migliore per conservare o ripristinare i dati.
- **Download as CSV**: l'elenco punto per punto, comodo da aprire con Excel o Fogli Google.

I file finiscono nella cartella dei download del browser. Rinominarli con la data e le squadre aiuta a ritrovarli.

> **Attenzione.** **Reset partita** cancella la cronologia usata dalle esportazioni. Esporta **prima** di resettare: dopo il reset non c'è più nulla da esportare.

### 10.2 Il registro giornaliero

Ogni modifica importante viene annotata in un file nella cartella `logs`, con un nome del tipo:

```
logs/match_report_2026-11-08.csv
```

Il file è giornaliero: se nella stessa giornata fai più partite, le annotazioni finiscono nello stesso file. Serve come archivio tecnico; per il referto “ufficiale” usa l'esportazione della partita.

### 10.3 Iniziare una nuova partita

1. Esporta il referto della partita appena conclusa.
2. Vai nella scheda **Partita** e premi **Reset partita**.
3. Conferma.
4. Controlla il cronometro: se è ancora in funzione, premi **Azzera**.
5. Controlla i timeout: se non sono a due per squadra, correggili.
6. Aggiorna nomi, loghi e formazioni nella scheda **Squadre**.

> **Attenzione.** **Reset partita** azzera punti, set, cronologia, set precedenti, servizio **e anche i nomi dei giocatori delle formazioni**. Nomi delle squadre, loghi, colori, tema, PIN e scorciatoie restano. Il cronometro non viene azzerato e i timeout possono restare com'erano: ricontrollali sempre dopo il reset.

### 10.4 Backup della configurazione

La configurazione completa (squadre, colori, tema, PIN, punteggio e impostazioni) si può salvare e ripristinare da **Impostazioni → Backup configurazione**.

- **Esporta configurazione**: scarica un file `config.json`.
- **Importa configurazione**: scegli un file e sostituisci lo stato attuale.

> **Attenzione.** L'importazione **sostituisce tutto**, compresi PIN, punteggio e nomi. Fallo prima di andare in onda, mai durante una partita. Conserva il file di backup in un posto sicuro, ad esempio su una chiavetta o nel cloud.

# Parte 3 — Percorso regia/OBS

## 11. Aggiungere gli overlay a OBS

Questa parte presuppone che OBS Studio sia già installato e che il PC della regia esegua `server.exe`.

1. Apri OBS e seleziona la scena in cui vuoi il tabellone.
2. Nel pannello **Sorgenti**, premi **+** e scegli **Browser**.
3. Dai un nome chiaro alla sorgente, ad esempio `VolleyScore – Tabellone`.
4. Incolla l'URL dell'overlay (tabella sotto).
5. Imposta larghezza e altezza consigliate.
6. Lascia vuoto il campo **CSS personalizzato**, salvo il caso descritto più avanti.
7. Premi **OK** e posiziona la sorgente sulla scena.

Se OBS gira **sullo stesso PC** di VolleyScore, usa `localhost`. Se gira su **un altro PC**, sostituisci `localhost` con l'indirizzo IP del PC dove gira `server.exe`, ad esempio `192.168.1.95`. In quel caso il firewall del PC con VolleyScore deve permettere la connessione.

| Overlay | URL | Larghezza | Altezza |
|---|---|---|---|
| Tabellone principale | `http://localhost:8000/` | 1050 | 300 |
| Tutti i set | `http://localhost:8000/scorebug_sets` | 1050 | 350 |
| Cronometro | `http://localhost:8000/match_timer` | 400 | 200 |
| Timeout | `http://localhost:8000/timeouts` | 550 | 300 |
| Ultimi 5 punti | `http://localhost:8000/score_history` | 450 | 350 |
| Sostituzione | `http://localhost:8000/substitution` | 1920 | 300 |
| Formazione casa | `http://localhost:8000/home_formation` | 960 | 1080 |
| Formazione ospiti | `http://localhost:8000/away_formation` | 960 | 1080 |
| Formazioni affiancate | `http://localhost:8000/dual_formation` | 1920 | 1080 |

> **Attenzione.** Gli indirizzi degli overlay **non hanno** `.html` finale. Scrivi esattamente `/scorebug_sets`, non `/scorebug_sets.html`.

<figure>
  <img src="assets/manuale/overlay-scorebug.png" alt="Tabellone principale con nomi, loghi, set e punti">
  <figcaption>Il tabellone principale: nomi, loghi, set vinti e punti. È sempre visibile.</figcaption>
</figure>

<figure>
  <img src="assets/manuale/overlay-set.png" alt="Overlay di tutti i set con i risultati set per set">
  <figcaption>L'overlay “Tutti i set”: i set conclusi mostrano il risultato, quello in corso mostra il punteggio live.</figcaption>
</figure>

<figure class="compact">
  <img src="assets/manuale/overlay-timer.png" alt="Overlay del cronometro">
  <figcaption>Il cronometro della partita.</figcaption>
</figure>

<figure class="compact">
  <img src="assets/manuale/overlay-timeout.png" alt="Overlay dei timeout con i pallini delle due squadre">
  <figcaption>L'overlay dei timeout: i pallini pieni indicano i timeout già chiamati.</figcaption>
</figure>

<figure class="compact">
  <img src="assets/manuale/overlay-storico.png" alt="Overlay degli ultimi cinque punti">
  <figcaption>Gli ultimi cinque punti, utili per ricostruire lo scambio.</figcaption>
</figure>

> **Consiglio.** Se attorno al tabellone principale compare un riquadro grigio, aggiungi nel campo **CSS personalizzato** della sorgente Browser questa riga: `body { background: transparent !important; }`. Gli altri overlay sono già trasparenti.

> **Attenzione.** Le immagini di questo manuale hanno uno sfondo scuro solo per far vedere la grafica. In OBS gli overlay sono trasparenti e si sovrappongono al video.

## 12. La scena consigliata

Il modo più comodo è usare **una sola scena** con tutte le sorgenti già posizionate. Le sorgenti degli overlay che non servono restano trasparenti e non si vedono; quando le accendi dal pannello, compaiono con una dissolvenza. Così non devi cambiare scena durante lo scambio.

Un ordine sensato dei livelli, dal basso verso l'alto:

1. video della telecamera o della regia;
2. formazioni, se le usi;
3. overlay “Tutti i set”;
4. cronometro, timeout e storico punti;
5. tabellone principale.

Il tabellone principale è sempre visibile. Gli altri overlay si accendono e spengono dalla sezione **Visualizzazione overlay** della scheda Partita.

> **Consiglio.** Posiziona ogni sorgente nella stessa zona in cui vuoi che appaia in onda e usa le dimensioni consigliate. Evita di rimpicciolire o ingrandire a caso la sorgente: il testo potrebbe diventare sfocato.

## 13. Il pannello dentro OBS

Se usi un solo portatile, puoi tenere il pannello dentro la finestra di OBS e non dover mai passare da una finestra all'altra.

1. In OBS apri **Dock → Dock browser personalizzato**.
2. Premi **+**, dai il nome `VolleyScore` e inserisci l'URL `http://localhost:8000/control_panel`.
3. Premi **Applica** e trascina il dock sul lato della finestra.
4. Attiva la **Modalità Studio** se ti serve il doppio monitor di anteprima.

Il pannello è responsive: anche in una colonna stretta i riquadri si dispongono uno sotto l'altro. Durante la partita puoi gestire tutto dalla scheda Partita senza uscire da OBS.

> **Consiglio.** Se il dock è troppo stretto, allarga la colonna o usa un telefono come secondo pannello. Le due viste sono sincronizzate.

## 14. Le formazioni in onda

Gli overlay delle formazioni mostrano i sei giocatori schierati, con i colori della squadra:

- `home_formation`: solo la squadra di casa;
- `away_formation`: solo la squadra ospite;
- `dual_formation`: entrambe affiancate, formato 1920×1080.

I nomi si inseriscono nella scheda **Squadre** e vengono aggiornati in tempo reale. Le formazioni usano i colori delle squadre, non il tema condiviso.

<figure>
  <img src="assets/manuale/overlay-formazioni.png" alt="Overlay con le formazioni delle due squadre affiancate">
  <figcaption>La formazione doppia: le due squadre affiancate con i rispettivi colori.</figcaption>
</figure>

> **Attenzione.** Le formazioni non hanno un pulsante di visibilità nel pannello. Per mostrarle o nasconderle usa l'icona a forma di occhio accanto alla sorgente in OBS, oppure prepara una scena dedicata. Gli altri overlay (set, timer, timeout, storico) si comandano invece dal pannello.

## 15. Se OBS non mostra quello che deve

| Cosa vedi | Cosa controlla |
|---|---|
| La sorgente è nera o vuota | `server.exe` è aperto? L'URL e la porta sono corretti? |
| Compare “connection refused” o una pagina di errore | Il programma non è in esecuzione, oppure l'indirizzo/porta è sbagliato |
| Il tabellone è tagliato | Aumenta l'altezza della sorgente (per i timeout: 300) |
| Attorno al tabellone c'è un riquadro grigio | Aggiungi il CSS `body { background: transparent !important; }` |
| La grafica non si aggiorna | Premi il pulsante di aggiornamento nella finestra della sorgente, o riavvia OBS |
| OBS su un altro PC non si collega | Usa l'IP del PC con VolleyScore, stessa rete, firewall aperto |
| Il testo è sfocato | Usa le dimensioni consigliate e non scalare troppo la sorgente |
| Dopo un cambio di risoluzione tutto si sposta | Ricontrolla posizione e dimensioni delle sorgenti nella scena |

> **Consiglio.** Prima della diretta, apri ogni overlay in una scheda del browser e controlla che si veda. Se nel browser è corretto ma in OBS no, il problema è quasi sempre nell'URL, nella porta o nel firewall.

# Parte 4 — Insieme

## 16. Checklist del giorno partita

### Prima di andare in onda

<ul class="checklist">
<li>PC della regia collegato alla corrente e a internet (se trasmetti)</li>
<li><code>server.exe</code> avviato e finestra nera lasciata aperta</li>
<li>Firewall consentito; pannello aperto su <code>http://localhost:8000/control_panel</code></li>
<li>Telefono o tablet collegato alla stessa Wi-Fi e QR provato</li>
<li>Nomi, loghi, colori e sei giocatori inseriti e salvati</li>
<li>PIN impostato, se la rete è condivisa</li>
<li>OBS aperto, scena pronta, sorgenti aggiunte e posizionate</li>
<li>Anteprime del pannello controllate</li>
<li>Cronometro azzerato e timeout a due per squadra</li>
<li>Prova generale fatta, poi Reset partita per partire puliti</li>
</ul>

### Durante la partita

<ul class="checklist">
<li>Aggiorna il punto con <strong>+</strong> subito dopo ogni scambio</li>
<li>Controlla il servizio: il <strong>+</strong> lo assegna automaticamente</li>
<li>Registra i timeout con <strong>+</strong> quando vengono chiamati</li>
<li>Accendi solo gli overlay utili nel momento giusto</li>
<li>Guarda le anteprime per verificare ciò che vede il pubblico</li>
<li>Se sbagli, correggi subito con <strong>−</strong> o con le caselle numeriche</li>
</ul>

### Dopo la partita

<ul class="checklist">
<li>Esporta il referto in JSON e, se serve, in CSV</li>
<li>Controlla il registro giornaliero nella cartella <code>logs</code></li>
<li>Salva un backup della configurazione</li>
<li>Esegui Reset partita e azzera il cronometro</li>
<li>Annota eventuali correzioni o problemi per la prossima volta</li>
</ul>

## 17. Problemi comuni

| Problema | Soluzione |
|---|---|
| Il telefono non apre il pannello | Stessa Wi-Fi del PC, non rete ospiti; firewall consentito; VPN disattivata |
| Il QR non funziona | L'indirizzo del PC potrebbe essere cambiato: ricarica il pannello e riprova, oppure scrivi l'indirizzo mostrato nella finestra nera |
| Il pannello si apre ma OBS non si aggiorna | Controlla che `server.exe` sia aperto e che l'URL della sorgente abbia la porta 8000 |
| Il tabellone ha un riquadro grigio | CSS personalizzato: `body { background: transparent !important; }` |
| L'overlay dei timeout è tagliato | Imposta l'altezza della sorgente a 300 |
| Ho dimenticato il PIN | Non c'è un recupero dall'app: ripristina un backup della configurazione o chiedi a chi amministra il PC di rimuoverlo dal file `config.json` |
| Non riesco a togliere il PIN | Il PIN si può cambiare, non disattivare dal pannello; usa un backup o la modifica del file `config.json` |
| Ho scritto un numero ma non cambia | Premi **Aggiorna tabellone** |
| Il punteggio è sbagliato | Correggi con **−** e **+**; per ricominciare usa Reset partita |
| Ho chiuso la finestra nera | Riapri `server.exe`: il punteggio salvato viene recuperato |
| La porta 8000 è occupata | Chiudi l'altra copia di VolleyScore o il programma che la usa, poi riavvia |
| Dopo aver spostato l'exe non ci sono più squadre e loghi | I dati stanno accanto all'exe: rimetti l'exe nella cartella originale o importa un backup |
| Il browser mostra una versione vecchia | Ricarica con `Ctrl + F5` |
| Due persone cambiano il punteggio insieme | L'ultima modifica vince: designate un solo operatore |

## 18. Dove sono i dati e come fare backup

Nella cartella di VolleyScore, accanto a `server.exe`, il programma crea e usa questi elementi:

| Elemento | Cosa contiene |
|---|---|
| `config.json` | Punteggio, squadre, colori, tema, PIN, impostazioni |
| `uploads/` | I loghi caricati |
| `logs/` | I registri giornalieri delle partite |
| `server.exe` | Il programma |

Per un backup completo hai due strade:

1. **Backup dalla configurazione**: **Impostazioni → Esporta configurazione**. Salva il file `config.json` in un posto sicuro.
2. **Copia della cartella**: chiudi VolleyScore e copia tutta la cartella, compresi `uploads` e `logs`.

Per spostare VolleyScore su un altro PC, copia l'intera cartella oppure esporta la configurazione dal vecchio PC e importala sul nuovo. Se importi la configurazione, i loghi caricati potrebbero dover essere ricaricati: il file di configurazione contiene i riferimenti, non le immagini.

> **Attenzione.** **Impostazioni → Ripristina impostazioni predefinite** riporta tutto ai valori iniziali, compreso il PIN. I loghi caricati e i registri restano sul disco, ma il tabellone torna ai valori di fabbrica. Usalo solo se sei sicuro.

## 19. Glossario

**Overlay** — La grafica sovrapposta al video: tabellone, set, timer, timeout, storico, formazioni, sostituzioni.

**Sorgente browser** — Una specie di finestra web trasparente che OBS mostra sopra il video. È così che VolleyScore entra nella diretta.

**Scena** — L'insieme di video, telecamere e grafiche che OBS manda in onda.

**Pannello** — La pagina web da cui comandi il punteggio.

**Set** — Una parte della partita. Si vince a 25 punti (15 nel quinto), con due punti di scarto.

**Timeout** — La pausa breve che una squadra può chiedere due volte per set.

**Servizio** — Il colpo che mette in gioco la palla; il tabellone indica quale squadra serve.

**Formazione** — I sei giocatori schierati, mostrati negli overlay delle formazioni.

**PIN** — Un codice di quattro cifre che protegge i comandi del pannello.

**LAN / Wi-Fi locale** — La rete interna della palestra: i dispositivi si parlano senza passare da internet.

**Localhost** — “Questo computer”. `http://localhost:8000` significa “il programma in esecuzione su questo PC”.

**IP** — L'indirizzo di un dispositivo nella rete locale, ad esempio `192.168.1.95`.

**JSON** — Un formato di file strutturato, usato per il backup completo della partita.

**CSV** — Un file a righe e colonne, apribile con Excel o Fogli Google.

**Cache del browser** — La memoria temporanea delle pagine web. A volte va svuotata o ricaricata con `Ctrl + F5`.

# Appendice A — URL e misure degli overlay

| Overlay | URL | Larghezza | Altezza |
|---|---|---|---|
| Tabellone principale | `/` | 1050 | 300 |
| Tutti i set | `/scorebug_sets` | 1050 | 350 |
| Cronometro | `/match_timer` | 400 | 200 |
| Timeout | `/timeouts` | 550 | 300 |
| Ultimi 5 punti | `/score_history` | 450 | 350 |
| Sostituzione | `/substitution` | 1920 | 300 |
| Formazione casa | `/home_formation` | 960 | 1080 |
| Formazione ospiti | `/away_formation` | 960 | 1080 |
| Formazioni affiancate | `/dual_formation` | 1920 | 1080 |

L'indirizzo completo si costruisce aggiungendo `http://localhost:8000` davanti al percorso, ad esempio `http://localhost:8000/scorebug_sets`. Da un altro PC, sostituisci `localhost` con l'IP del PC della regia.

# Appendice B — Scorciatoie predefinite

| Azione | Tasto |
|---|---|
| Punto casa / ospiti | `1` / `2` |
| Togli punto casa / ospiti | `Maiusc + 1` / `Maiusc + 2` |
| Set casa / ospiti | `3` / `4` |
| Togli set casa / ospiti | `Maiusc + 3` / `Maiusc + 4` |
| Cambia servizio | `Spazio` |
| Avvia / pausa / riprendi cronometro | `T` |
| Azzera cronometro | `Maiusc + T` |
| Timeout casa / ospiti | `U` / `I` |
| Togli timeout casa / ospiti | `Maiusc + U` / `Maiusc + I` |
| Set / timer / timeout / storico | `Ctrl + 1` / `2` / `3` / `4` |
| Grafica Sostituzione (nascondi / rimanda in onda) | `Ctrl + 5` |
| Partita / Squadre / Impostazioni | `Alt + 1` / `2` / `3` |

Le scorciatoie si possono cambiare in **Impostazioni → Scorciatoie da tastiera**. Se un tasto non funziona, controlla che il cursore sia nel pannello e che non ci sia una finestra di conferma aperta.
