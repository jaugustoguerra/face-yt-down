"""Baixa vídeos do YouTube com yt-dlp."""

import argparse
from pathlib import Path
import shutil
import sys
from urllib.parse import urlparse


def youtube_url(value):
    value = value.strip()
    parsed = urlparse(value)
    host = (parsed.hostname or "").lower()
    if parsed.scheme not in ("http", "https") or not (
        host == "youtu.be" or host == "youtube.com" or host.endswith(".youtube.com")
    ):
        raise argparse.ArgumentTypeError("Informe uma URL válida do YouTube.")
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("urls", nargs="+", type=youtube_url, help="URLs dos vídeos")
    parser.add_argument("-o", "--saida", type=Path, default=Path("downloads"),
                        help="Pasta de destino (padrão: downloads)")
    parser.add_argument("--debug", action="store_true", help="Exibir diagnóstico do yt-dlp")
    args = parser.parse_args()

    try:
        import yt_dlp
    except ImportError:
        print("Instale a dependência: py -m pip install -U -r requirements.txt", file=sys.stderr)
        return 1

    has_ffmpeg = shutil.which("ffmpeg") is not None
    if not has_ffmpeg:
        print("FFmpeg não encontrado: usando o melhor formato com áudio e vídeo juntos.")
    has_node = shutil.which("node") is not None
    if not has_node and shutil.which("deno") is None:
        print("Aviso: YouTube requer Node.js 22+ ou Deno 2.3+ para extrair formatos.")

    options = {
        "outtmpl": str(args.saida / "%(title).150s [%(id)s].%(ext)s"),
        "format": "bestvideo+bestaudio/best" if has_ffmpeg else "best",
        "noplaylist": True,
        "windowsfilenames": True,
        "retries": 3,
        "socket_timeout": 30,
        "verbose": args.debug,
    }
    if has_node:
        options["js_runtimes"] = {"node": {}}

    failed = False
    try:
        args.saida.mkdir(parents=True, exist_ok=True)
        with yt_dlp.YoutubeDL(options) as downloader:
            for url in args.urls:
                try:
                    failed = bool(downloader.download([url])) or failed
                except yt_dlp.utils.DownloadError as exc:
                    failed = True
                    print(f"Falha no download de {url}: {exc}", file=sys.stderr)
    except OSError as exc:
        print(f"Erro ao acessar arquivos: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nDownload interrompido.", file=sys.stderr)
        return 130
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
