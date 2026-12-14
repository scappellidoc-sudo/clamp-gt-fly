"""Italian build of the live app for the claude.ai artifact (the repository version stays in English).

    python app/clamp_live/build_it.py   # writes app/clamp_live/dist_it/ (index.html, sim.js, worker.js, data.json)

Every pair must match exactly once (or the count given), otherwise the build stops: when the English page
changes, update the pairs here.
"""
from __future__ import annotations

import shutil
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "dist_it"

PAIRS = [
    ('<html lang="en">', '<html lang="it">'),
    ('<title>Clamp on the virtual fly</title>', '<title>Clamp sulla mosca virtuale (dal vivo)</title>'),
    ('content="Metabolic clamp on a virtual fly: sliders for glucose, insulin (DILP), AKH, trehalose and days of sugar diet move the neural knobs, while 620 neurons of the taste circuit taken from the FlyWire connectome fire live in a 3D brain with a raster. Next to it, the dose-response curve of the proboscis reflex computed on the whole brain. Night-time neural oscilloscope style.">',
     'content="Clamp metabolico sulla mosca virtuale: cursori per glucosio, insulina (DILP), AKH, trealosio e giorni di dieta zuccherina muovono le manopole neurali, mentre 620 neuroni del circuito del gusto presi dal connettoma FlyWire sparano dal vivo in un cervello 3D con raster. Accanto, la curva dose-risposta del riflesso della proboscide calcolata sul cervello intero.">'),
    ('<h1>Clamp on the virtual fly</h1>', '<h1>Clamp sulla mosca virtuale</h1>'),
    ('<p>Fix glucose, insulin, AKH and trehalose: the insulin cells and dopamine fire, the knobs move, 640 neurons respond live and the dose-response curves come out of the same network.</p>',
     "<p>Fissa glucosio, insulina, AKH e trealosio: le cellule dell'insulina e la dopamina sparano, le manopole si muovono, 640 neuroni rispondono dal vivo e le curve dose-risposta escono dalla stessa rete.</p>"),
    ('aria-label="Fly brain seen from the front, with active neurons lighting up when they fire"', 'aria-label="Cervello della mosca visto di fronte, con i neuroni attivi che si accendono quando sparano"'),
    ('Drag to rotate, wheel to zoom, hover over a neuron for its name', 'Trascina per ruotare, rotella per lo zoom, passa sopra un neurone per il nome'),
    ('aria-label="Zoom in"', 'aria-label="Ingrandisci"'), ('aria-label="Zoom out"', 'aria-label="Riduci"'),
    ('Raster, last half second: one row per neuron, from the top sugar GRNs, bitter GRNs, sensory, modulatory, interneurons, descending, MN9',
     "Raster, ultimo mezzo secondo: una riga per neurone, dall'alto GRN zucchero, GRN amaro, sensoriali, modulatori, interneuroni, discendenti, MN9"),
    ('aria-label="Spike raster"', 'aria-label="Raster degli spike"'),
    ('<div id="load">Loading the connectome…</div>', '<div id="load">Carico il connettoma…</div>'),
    ('`Loading the connectome… ${', '`Carico il connettoma… ${'),
    ('>1 · Clinical state</h3>', '>1 · Stato clinico</h3>'),
    ('Who the fly is before the test: how hungry it is and how sugary its diet has been. Two independent axes; they set the haemolymph below.',
     "Chi è la mosca prima del test: quanto è a digiuno e quanto è stata zuccherina la sua dieta. Due assi indipendenti, che fissano l'emolinfa qui sotto."),
    ('Hours of fasting <span', 'Ore di digiuno <span'),
    ('Assumed law, not measured: the logarithm of G, DILP and AKH changes linearly with the hours between 0, 6 and 24 h (G 1 → 0.8 → 0.6, DILP 1 → 0.5 → 0.25, AKH 1 → 1.5 → 4).',
     'Legge assunta, non misurata: il logaritmo di G, DILP e AKH cambia linearmente con le ore fra 0, 6 e 24 h (G 1 → 0,8 → 0,6, DILP 1 → 0,5 → 0,25, AKH 1 → 1,5 → 4).'),
    ('Days of sugar diet, at equal fasting <span', 'Giorni di dieta zuccherina, a pari digiuno <span'),
    ('Haemolymph follows the clinical state (off = clamp)', "L'emolinfa segue lo stato clinico (spento = clamp)"),
    ('>2 · Haemolymph (× baseline)</h3>', ">2 · Emolinfa (× basale)</h3>"),
    ('Moving a slider here clamps the haemolymph and detaches it from the clinical state.', "Muovere un cursore qui fissa l'emolinfa (clamp) e la stacca dallo stato clinico."),
    ('Glucose G <span', 'Glucosio G <span'), ('DILP (insulin) <span', 'DILP (insulina) <span'),
    ('DILP secreted by the IPCs, which sense glucose', 'DILP secreta dalle IPC, che sentono il glucosio'),
    ("Off (clamp): the DILP slider is insulin given from outside. It acts only through the haemolymph, and the IPCs keep firing at the rate set by glucose. On: the IPCs fire at 5 Hz × 5G²/(G²+4) (assumed glucose sensitivity) and their rate is the haemolymph DILP, so insulin acts through both the synapses of the IPCs and the haemolymph.",
     "Spento (clamp): il cursore DILP è insulina data da fuori. Agisce solo attraverso l'emolinfa e le IPC continuano a sparare al ritmo dato dal glucosio. Acceso: le IPC sparano a 5 Hz × 5G²/(G²+4) (sensibilità al glucosio assunta) e il loro ritmo è la DILP dell'emolinfa, quindi l'insulina agisce sia con le sinapsi delle IPC sia con l'emolinfa."),
    ('AKH follows glucose (1/G)', 'AKH segue il glucosio (1/G)'),
    ('Trehalose T <span', 'Trealosio T <span'),
    ('Trehalose made by the fat body', 'Trealosio prodotto dal corpo grasso'),
    ('Assumed law: T = 0.7 · G · √DILP + 0.3 · AKH · R, with R = e<sup>−hours/12</sup> the glycogen left after the fasting hours. Insulin lets the fat body take up glucose; AKH mobilises glycogen, which runs out. Calibrated on qualitative data (lab notebook, entry T1).',
     "Legge assunta: T = 0,7 · G · √DILP + 0,3 · AKH · R, con R = e<sup>−ore/12</sup> il glicogeno rimasto dopo le ore di digiuno. L'insulina fa assorbire il glucosio al corpo grasso; l'AKH mobilita il glicogeno, che si esaurisce. Calibrata su dati qualitativi (quaderno, voce T1)."),
    ('Dopamine follows G instead of DILP', 'La dopamina segue G invece della DILP'),
    ('Dopamine gain reads the CB0573 firing (test)', 'Il guadagno della dopamina legge lo sparo dei CB0573 (prova)'),
    ('Off (default): the dopamine gain follows the computed low-insulin signal h, a proxy. On: it follows the measured CB0573 rate, mapped back to the same scale (2 Hz → 0, 30 Hz → full). In the network CB0573 also fires with sugar, so sugar can raise its own gain: a loop no data confirms.',
     "Spento (default): il guadagno della dopamina segue il segnale di insulina bassa h calcolato, un proxy. Acceso: segue il ritmo misurato dei CB0573, riportato sulla stessa scala (2 Hz → 0, 30 Hz → pieno). Nella rete i CB0573 sparano anche con lo zucchero, quindi lo zucchero può alzare il proprio guadagno: un anello che nessun dato conferma. Su FlyWire i CB0573 non sono il TH-VUM della fame (quaderno, voce V1)."),
    ('H-energy hypothesis (G + T below threshold)', 'Ipotesi H-energia (G + T sotto soglia)'),
    ('>Modulatory network and knobs</h3>', '>Rete modulatoria e manopole</h3>'),
    ('The IPCs and the two dopaminergic CB0573 neurons fire in the brain above (green). The knobs follow with a delay of about 1 s of simulated time.',
     'Le IPC e i due dopaminergici CB0573 sparano nel cervello qui sopra (verde). Le manopole seguono con un ritardo di circa 1 s di tempo simulato.'),
    ('>Model dose-response</h3>', '>Dose-risposta del modello</h3>'),
    ('<span>S50 threshold</span>', '<span>soglia S50</span>'), ('<b id="shv">1.00×</b><span>sensitivity</span>', '<b id="shv">1,00×</b><span>sensibilità</span>'),
    ('<span>sucrose, estimate</span>', '<span>saccarosio, stima</span>'),
    ('aria-label="MN9 as a function of sugar GRN frequency"', 'aria-label="MN9 in funzione della frequenza dei GRN zucchero"'),
    ('MN9 (Hz) against sugar GRNs (Hz). Solid line and dots: the live network in the current state (mean ± SD). White dots: the whole brain (138,639 neurons) in the same state, from the M1c and M2b tables (bitter: M2c). Dashed: fed fly.',
     'MN9 (Hz) contro GRN zucchero (Hz). Linea piena e punti: la rete dal vivo nello stato attuale (media ± DS). Punti bianchi: il cervello intero (138.639 neuroni) nello stesso stato, dalle tabelle M1c e M2b (amaro: M2c). Tratteggio: mosca nutrita.'),
    (">Bitter, with sugar at the state's S50 (<span id=\"bsug\">63</span> Hz)</h3>", ">Amaro, con lo zucchero alla S50 dello stato (<span id=\"bsug\">63</span> Hz)</h3>"),
    ('As in Inagaki 2014, the sugar is lowered in hungry states so that the response to sugar alone is the same: the curve shows only the change in bitter sensitivity. White dots: the whole brain with sugar gain and GABA brake together (M2d table, g 0–0.9, gb 0–4). The brake reaches 1 at full AKH, calibrated with both routes on.',
     "Come in Inagaki 2014, a digiuno lo zucchero si abbassa finché la risposta allo zucchero da solo è la stessa: la curva mostra solo il cambio di sensibilità all'amaro. Punti bianchi: il cervello intero con guadagno dello zucchero e freno GABA insieme (tabella M2d, g 0–0,9, gb 0–4). Il freno arriva a 1 con l'AKH al massimo, calibrato con le due vie accese."),
    ('aria-label="MN9 with increasing bitter"', "aria-label=\"MN9 all'aumentare dell'amaro\""),
    ('<div id="verdict">Proboscis at rest</div>', '<div id="verdict">Proboscide a riposo</div>'),
    ('MN9, the motor neuron that extends the proboscis', 'MN9, il motoneurone che estende la proboscide'),
    ('title="threshold 20 Hz"', 'title="soglia 20 Hz"'),
    ("The yellow line is the project's response threshold, 20 Hz.", 'La linea gialla è la soglia di risposta del progetto, 20 Hz.'),
    ('Sugar on the GRNs <span', 'Zucchero sui GRN <span'), ('Bitter on the GRNs <span', 'Amaro sui GRN <span'),
    ('Speed <span', 'Velocità <span'), ('<button id="play">Pause</button><button id="reset">Reset</button>', '<button id="play">Pausa</button><button id="reset">Azzera</button>'),
    ('</i>sugar GRNs</span>', '</i>GRN zucchero</span>'), ('</i>bitter GRNs</span>', '</i>GRN amaro</span>'),
    ('</i>interneurons</span>', '</i>interneuroni</span>'), ('</i>modulatory (IPC, dopamine)</span>', '</i>modulatori (IPC, dopamina)</span>'),
    ('</i>descending and motor</span>', '</i>discendenti e motori</span>'), ('</i>other sensory</span>', '</i>altri sensoriali</span>'),
    ('<p><b>A single model.</b> 640 neurons of FAFB v783 simulated live with the LIF of Shiu et al. 2024 and the soft stimulus (0.25 mV per event): the 620 of the taste circuit plus the 18 insulin cells (IPC), with their connectome synapses. The dose-response curves are computed on the same network, in the state you have set.</p>',
     "<p><b>Un solo modello.</b> 640 neuroni di FAFB v783 simulati dal vivo con il LIF di Shiu et al. 2024 e lo stimolo morbido (0,25 mV per evento): i 620 del circuito del gusto più le 18 cellule dell'insulina (IPC), con le loro sinapsi del connettoma. Le curve dose-risposta sono calcolate sulla stessa rete, nello stato che hai scelto.</p>"),
    ("<p><b>Four layers, from the outside in.</b> 1. The clinical state: hours of fasting and days of sugar diet, two independent choices about the fly. 2. The haemolymph: fasting sets glucose, DILP and AKH (anchor points at 0, 6 and 24 h are assumptions); the clamp can fix them directly instead. 3. The neuronal knobs that the haemolymph moves. 4. The connectome and the LIF of Shiu, untouched, which turn the sugar and bitter stimulus into MN9 firing.</p>",
     "<p><b>Quattro strati, da fuori a dentro.</b> 1. Lo stato clinico: ore di digiuno e giorni di dieta zuccherina, due scelte indipendenti sulla mosca. 2. L'emolinfa: il digiuno fissa glucosio, DILP e AKH (i punti a 0, 6 e 24 h sono assunti); il clamp può fissarli direttamente. 3. Le manopole neuronali che l'emolinfa muove. 4. Il connettoma e il LIF di Shiu, intatti, che trasformano lo stimolo zucchero e amaro nello sparo di MN9.</p>"),
    ("<p><b>The internal-state chain.</b> The clamp fixes the haemolymph. Glucose drives the IPCs (assumed sensitivity). With endogenous insulin their rate gives the DILP in the haemolymph, so insulin acts through their synapses and through the haemolymph; in a clamp with insulin given from outside, the DILP slider sets the haemolymph directly and the IPCs keep following glucose, so the added insulin acts only through the haemolymph. Low DILP is the low-insulin signal h (what earlier entries called hunger): it drives the two dopaminergic CB0573 neurons, the only dopamine neurons with direct synapses on the sugar GRNs. Dopamine (Inagaki 2014) and the insulin brake (InR on the GRNs, Arntsen 2026) set the gain of the sugar GRNs; the brake is already at its maximum in the fed fly. AKH (from the corpora cardiaca, outside the connectome) → sNPF raises the gain of the 6 GABA neurons on the bitter GRNs (up to 1, calibrated together with the sugar gain on the Inagaki protocol, M2d). The sugar diet (OGT, May 2019) raises the threshold of the sugar GRNs. The dopamine gain follows the computed signal h (a proxy); a test switch makes it follow the measured CB0573 rate instead. Trehalose matters only under the H-energy hypothesis. Calibration: lab notebook, entries L2 and M3.</p>",
     "<p><b>La catena dello stato interno.</b> Il clamp fissa l'emolinfa. Il glucosio spinge le IPC (sensibilità assunta). Con insulina endogena il loro ritmo dà la DILP dell'emolinfa, quindi l'insulina agisce con le loro sinapsi e con l'emolinfa; in un clamp con insulina data da fuori, il cursore DILP fissa direttamente l'emolinfa e le IPC continuano a seguire il glucosio, quindi l'insulina aggiunta agisce solo con l'emolinfa. La DILP bassa è il segnale di insulina bassa h (quello che prima chiamavamo fame): spinge i due dopaminergici CB0573, gli unici neuroni a dopamina con sinapsi dirette sui GRN zucchero. La dopamina (Inagaki 2014) e il freno dell'insulina (InR sui GRN, Arntsen 2026) fissano il guadagno dei GRN zucchero; il freno è già al massimo nella mosca nutrita. L'AKH (dai corpora cardiaca, fuori dal connettoma) → sNPF alza il guadagno dei 6 neuroni GABA sui GRN amaro (fino a 1, calibrato insieme al guadagno dello zucchero con il protocollo di Inagaki, M2d). La dieta zuccherina (OGT, May 2019) alza la soglia dei GRN zucchero. Il guadagno della dopamina segue il segnale h calcolato (un proxy); un interruttore di prova lo fa seguire invece il ritmo misurato dei CB0573. Il trealosio conta solo con l'ipotesi H-energia. Calibrazione: quaderno, voci L2, M3, M2d e T1.</p>"),
    ("<p><b>How faithful it is.</b> With the soft stimulus the sub-circuit reproduces the whole brain on all the knobs tested (182 conditions, r 0.996–0.999, mean error about 1 Hz). The drives of the IPCs and dopamine and their frequencies (5 Hz baseline, 2–30 Hz) are model hypotheses, not measurements.</p>",
     "<p><b>Quanto è fedele.</b> Con lo stimolo morbido il sottocircuito riproduce il cervello intero su tutte le manopole provate (182 condizioni più le 72 dell'amaro sotto fame, r 0,996–0,999, errore medio circa 1 Hz). Le spinte delle IPC e della dopamina e le loro frequenze (5 Hz di base, 2–30 Hz) sono ipotesi del modello, non misure.</p>"),
    ("'out of range' : Math.round(toMM(S)).toLocaleString('en-US')", "'fuori scala' : Math.round(toMM(S)).toLocaleString('it-IT')"),
    ("'live, ' + SEEDS + ' trials per point' : LIVE ? 'computing live… ' + LIVE.n + '/' + (XS.length + BX.length) + ' (meanwhile: whole-brain tables)'",
     "'dal vivo, ' + SEEDS + ' prove per punto' : LIVE ? 'calcolo dal vivo… ' + LIVE.n + '/' + (XS.length + BX.length) + ' (intanto: tabelle del cervello intero)'"),
    ("[['sugar', 'sugar GRNs'], ['bitter', 'bitter GRNs']]", "[['sugar', 'GRN zucchero'], ['bitter', 'GRN amaro']]"),
    ("'Proboscis extended: drinking' : 'Proboscis at rest'", "'Proboscide estesa: beve' : 'Proboscide a riposo'"),
    ("{ sugar: 'sugar GRN', bitter: 'bitter GRN', inter: 'interneuron', mod: 'modulatory', out: 'descending or motor', sens: 'sensory', mn9: 'proboscis motor neuron' }",
     "{ sugar: 'GRN zucchero', bitter: 'GRN amaro', inter: 'interneurone', mod: 'modulatore', out: 'discendente o motore', sens: 'sensoriale', mn9: 'motoneurone della proboscide' }"),
    ("add('transmitter: ' + u.nt)", "add('trasmettitore: ' + u.nt)"),
    ("run ? 'Pause' : 'Resume'", "run ? 'Pausa' : 'Riprendi'"),
    ("'Cannot load the data: '", "'Non riesco a caricare i dati: '"),
    ("fmt = (v, d = 2) => v.toFixed(d);", "fmt = (v, d = 2) => v.toFixed(d).replace('.', ',');"),
]
KNOBS = [("[['IPC', 'IPC (insulin)'], ['DA', 'dopamine CB0573']]", "[['IPC', 'IPC (insulina)'], ['DA', 'dopamina CB0573']]"),
         ("[['IPC (insulin)'", "[['IPC (insulina)'"), ("'Haemolymph DILP'", "'DILP emolinfa'"), ("'Dopamine CB0573'", "'Dopamina CB0573'"),
         ("'Dopamine gain'", "'Guadagno dopamina'"), ("'Insulin brake'", "'Freno insulina'"), ("'GRN gain'", "'Guadagno GRN'"),
         ("'Chronic state'", "'Stato cronico'"), ("'Energy (weights)'", "'Energia (pesi)'")]


def main():
    s = (HERE / "index.html").read_text()
    for a, b in PAIRS + KNOBS:
        n = s.count(a)
        if n != 1:
            raise SystemExit(f"{n} matches for: {a[:80]}")
        s = s.replace(a, b)
    OUT.mkdir(exist_ok=True)
    (OUT / "index.html").write_text(s)
    for f in ("sim.js", "worker.js", "data.json"):
        shutil.copy(HERE / f, OUT / f)
    print("written", OUT)


if __name__ == "__main__":
    main()
