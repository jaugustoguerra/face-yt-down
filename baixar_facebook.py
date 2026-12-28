"""Baixa vídeos do Facebook com yt-dlp."""

import argparse
from pathlib import Path
import shutil
import sys
from urllib.parse import parse_qs, urlparse, urlunparse


def facebook_url(value):
    value = value.strip()
    parsed = urlparse(value)
    host = (parsed.hostname or "").lower()
    if parsed.scheme not in ("http", "https") or not (
        host == "facebook.com" or host.endswith(".facebook.com")
        or host == "fb.watch"
    ):
        raise argparse.ArgumentTypeError("Informe uma URL válida do Facebook ou fb.watch.")
    if host == "facebook.com" or host.endswith(".facebook.com"):
        video_id = parse_qs(parsed.query).get("v", [""])[0]
        if parsed.path.rstrip("/") in ("/watch", "/video.php") and video_id.isdigit():
            return f"https://www.facebook.com/watch/?v={video_id}"
        return urlunparse(parsed._replace(scheme="https", netloc="www.facebook.com", fragment=""))
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("urls", nargs="+", type=facebook_url, help="URLs dos vídeos")
    parser.add_argument("-o", "--saida", type=Path, default=Path("downloads"),
                        help="Pasta de destino (padrão: downloads)")
    parser.add_argument("--debug", action="store_true", help="Exibir diagnóstico do yt-dlp")
    auth = parser.add_mutually_exclusive_group()
    auth.add_argument("--cookies", type=Path, help="Arquivo de cookies no formato Netscape")
    auth.add_argument("--navegador", choices=["firefox", "chrome", "edge", "brave"],
                      help="Usar a sessão conectada deste navegador")
    args = parser.parse_args()

    if args.cookies and not args.cookies.is_file():
        parser.error("O arquivo de cookies não existe.")

    try:
        import yt_dlp
    except ImportError:
        print("Instale a dependência: py -m pip install -U -r requirements.txt", file=sys.stderr)
        return 1

    has_ffmpeg = shutil.which("ffmpeg") is not None
    if not has_ffmpeg:
        print("FFmpeg não encontrado: usando o melhor formato com áudio e vídeo juntos.")

    options = {
        "outtmpl": str(args.saida / "%(title).150s [%(id)s].%(ext)s"),
        "format": "bestvideo+bestaudio/best" if has_ffmpeg else "best",
        "noplaylist": True,
        "windowsfilenames": True,
        "retries": 3,
        "socket_timeout": 30,
        "verbose": args.debug,
    }
    if args.cookies:
        options["cookiefile"] = str(args.cookies)
    if args.navegador:
        options["cookiesfrombrowser"] = (args.navegador,)

    failed = False
    try:
        args.saida.mkdir(parents=True, exist_ok=True)
        with yt_dlp.YoutubeDL(options) as downloader:
            for url in args.urls:
                try:
                    failed = bool(downloader.download([url])) or failed
                except yt_dlp.utils.DownloadError as exc:
                    failed = True
                    if "Cannot parse data" in str(exc):
                        print("O yt-dlp não conseguiu interpretar a página do Facebook. "
                              "Isso também pode ocorrer com vídeos públicos.\n"
                              "Atualize: py -m pip install -U yt-dlp\n"
                              "Se persistir, tente a versão de desenvolvimento: "
                              "py -m pip install -U --pre yt-dlp\n"
                              "Você também pode tentar sua sessão com --navegador firefox "
                              "ou --cookies. Use --debug para diagnóstico.", file=sys.stderr)
                    else:
                        print("Falha no download. Confira o link e o acesso ao vídeo. "
                              "Se exigir login, use --navegador firefox ou --cookies.", file=sys.stderr)
    except OSError as exc:
        print(f"Erro ao acessar arquivos: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nDownload interrompido.", file=sys.stderr)
        return 130
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
