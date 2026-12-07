# =============================================================================
# scripts/gerar_guia_web.py — gera a pasta da versão https do Guia de campo
#
# Uso:  python scripts/gerar_guia_web.py <pasta do repositório guia-campo>
# Depois: commit + push nessa pasta (GitHub Pages publica sozinho). Rodar de novo
# sempre que core/guia_campo_modelo.html ou core/guia_campo_web.html mudar.
# A pasta leva só o programa — nenhum dado do trecho.
# =============================================================================
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core.guia_campo import arquivos_web  # noqa: E402

if len(sys.argv) != 2:
    sys.exit("uso: python scripts/gerar_guia_web.py <pasta>")
pasta = Path(sys.argv[1])
pasta.mkdir(parents=True, exist_ok=True)
for nome, dado in arquivos_web().items():
    (pasta / nome).write_bytes(dado)
    print(f"{nome}: {len(dado):,} bytes")
