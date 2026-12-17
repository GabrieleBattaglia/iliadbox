# Iliadbox, le prove del menu principale in ordine d'uso.
# Autori: Gabriele Battaglia (IZ4APU) & ClaudIA (Claude Opus 5.5, modalità auto).
# Nate con la 1.1.0, issue 2: le scelte arrivano dalla sorgente delle scelte
# di GBUtils, che riceve le voci nell'ordine in cui menu le mostrerebbe.

import GBUtils
import pytest

import iliadbox
from comandi import dizionario_menu


@pytest.fixture
def scelte():
    """Una sorgente che sceglie dalla lista data e annota l'ordine delle
    voci ricevute; alla fine si toglie."""
    stato = {"da_fare": [], "ordini": []}

    def sorgente(tipo, voci, p, empty_enter):
        stato["ordini"].append([k for k, _ in voci])
        return stato["da_fare"].pop(0)

    GBUtils.sorgente_delle_scelte(sorgente)
    yield stato
    GBUtils.sorgente_delle_scelte(None)


def test_senza_contatori_l_ordine_e_alfabetico(scelte):
    scelte["da_fare"] = ["stato"]
    assert iliadbox.scegli_comando(dizionario_menu(), {}) == "stato"
    assert scelte["ordini"][0] == sorted(dizionario_menu(), key=lambda k: (k.lower(), k))


def test_il_comando_usato_sale_in_cima(scelte):
    contatori = {}
    scelte["da_fare"] = ["dispositivi", "dispositivi", "traffico", "stato"]
    for _ in range(4):
        iliadbox.scegli_comando(dizionario_menu(), contatori)
    assert scelte["ordini"][-1][:2] == ["dispositivi", "traffico"]


def test_elenco_ed_esci_non_contano(scelte):
    contatori = {"stato": 2.0}
    scelte["da_fare"] = ["elenco", "esci"]
    assert iliadbox.scegli_comando(dizionario_menu(), contatori) == "elenco"
    assert iliadbox.scegli_comando(dizionario_menu(), contatori) == "esci"
    assert contatori == {"stato": 2.0}


def test_i_contatori_tornano_dal_file(tmp_path):
    percorso = tmp_path / "iliadbox_menu.json"
    iliadbox.salva_frequenze(percorso, {"stato": 3.5})
    assert iliadbox.leggi_frequenze(percorso) == {"stato": 3.5}


def test_un_file_rovinato_vale_vuoto(tmp_path):
    percorso = tmp_path / "iliadbox_menu.json"
    assert iliadbox.leggi_frequenze(percorso) == {}
    percorso.write_text("non e' json", encoding="utf-8")
    assert iliadbox.leggi_frequenze(percorso) == {}
    percorso.write_text("[1, 2]", encoding="utf-8")
    assert iliadbox.leggi_frequenze(percorso) == {}
