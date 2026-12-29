"""Testa filtro, links e duplicidade sem acessar PNCP nem Telegram, em banco temporário."""
import tempfile
from datetime import datetime, timedelta
from pathlib import Path
from src import database, collector, notifier
from src.filtro import palavra_encontrada

SIM = ["Coffee Break para evento", "Serviço de coffee-break", "Kit de Lanche", "Refeições prontas",
       "Pães de queijo", "Bolo de chocolate", "Marmitex", "Coquetéis", "Salgadinhos variados"]
NAO = ["Seringa com êmbolo", "Cartão de Alimentação", "Vale-refeição", "Cafeteira elétrica",
       "Forma para bolo", "Biscoito salgado", "Lancheira infantil", "Manutenção de buffet"]
for t in SIM:
    assert palavra_encontrada(t), "deveria passar: " + t
for t in NAO:
    assert not palavra_encontrada(t), "não deveria passar: " + t

with tempfile.TemporaryDirectory() as pasta:
    database.BANCO = Path(pasta) / "teste.db"
    notifier.ARQUIVO_RESUMO = Path(pasta) / "resumo.txt"
    database.inicializar_db()
    contratacao = {
        "numeroControlePNCP": "00000000000000-1-000001/2026", "anoCompra": 2026, "sequencialCompra": 1,
        "dataEncerramentoProposta": (datetime.now() + timedelta(days=12)).isoformat(),
        "unidadeOrgao": {"municipioNome": "Osasco"},
        "orgaoEntidade": {"cnpj": "00000000000000", "razaoSocial": "Órgão <Teste> & Cia"}}
    itens = collector.montar_itens(contratacao, [
        {"numeroItem": 1, "descricao": "Coffee break", "quantidade": 100, "valorTotal": 5000.0}])
    assert database.salvar_contratacao("x", itens) == 1
    assert database.salvar_contratacao("x", itens) == 0

    enviadas = []
    notifier.enviar_alerta = lambda t: enviadas.append(t) or True
    notifier.time.sleep = lambda s: None
    notifier.notificar(True)
    notifier.notificar(True)
    assert len(enviadas) == 1
    assert 'href="https://www.pncp.gov.br/app/editais/00000000000000/2026/1"' in enviadas[0]
    assert "&lt;Teste&gt; &amp;" in enviadas[0]
print("Tudo certo.")
