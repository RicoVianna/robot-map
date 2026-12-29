"""Uso (na pasta do projeto):
    python -m src.main            coleta e mostra a prévia
    python -m src.main --enviar   coleta e envia ao Telegram
"""
import sys
import traceback
from datetime import datetime, date
from src import database
from src.collector import coletar
from src.notifier import notificar, enviar_alerta
from src.config import PASTA_DATA, PASTA_LOGS


class Tee:
    def __init__(self, *saidas):
        self.saidas = saidas

    def write(self, texto):
        for s in self.saidas:
            s.write(texto)
            s.flush()

    def flush(self):
        pass


def rodada(enviar):
    database.inicializar_db()
    problemas = []
    try:
        problemas += coletar()
    except Exception as e:
        traceback.print_exc()
        problemas.append(f"A coleta terminou com erro ({type(e).__name__}).")
    try:
        problemas += notificar(enviar)
    except Exception as e:
        print(traceback.format_exc())
        problemas.append(f"A notificação terminou com erro ({type(e).__name__}).")

    if not enviar:
        return problemas
    if problemas:
        enviar_alerta("⚠️ <b>ROBOT MAP — ALERTA</b>\n\n" + "\n".join(f"• {p}" for p in problemas))
    else:
        vivo = PASTA_DATA / "ultimo_vivo.txt"
        semana = "{}-{}".format(*date.today().isocalendar()[:2])
        if not vivo.exists() or vivo.read_text() != semana:
            if enviar_alerta("💚 <b>ROBOT MAP — ESTOU VIVO</b>\n\nRodada concluída sem problemas."):
                vivo.write_text(semana)
    return problemas


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    PASTA_LOGS.mkdir(parents=True, exist_ok=True)
    with open(PASTA_LOGS / "robot_map.log", "a", encoding="utf-8") as log:
        original = sys.stdout
        sys.stdout = Tee(original, log)
        try:
            print(f"\n=== ROBOT MAP — {datetime.now():%d/%m/%Y %H:%M:%S} ===")
            problemas = rodada("--enviar" in sys.argv)
            for p in problemas:
                print("PROBLEMA:", p)
        finally:
            sys.stdout = original
    sys.exit(1 if problemas else 0)


if __name__ == "__main__":
    main()
