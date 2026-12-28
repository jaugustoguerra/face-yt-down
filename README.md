# Download de vídeos do Facebook

Requer Python 3.10 ou superior. Execute os comandos nesta pasta.

```powershell
py -m pip install -U -r requirements.txt
py baixar_facebook.py "https://www.facebook.com/watch/?v=ID_DO_VIDEO"
```

Os arquivos são salvos em `downloads`. Para escolher outra pasta:

```powershell
py baixar_facebook.py "URL_DO_VIDEO" -o "meus_videos"
```

É possível fornecer várias URLs, separadas por espaços e entre aspas.

Para vídeos que exigem login, use uma sessão sua que já tenha acesso:

```powershell
py baixar_facebook.py "URL_DO_VIDEO" --navegador firefox
py baixar_facebook.py "URL_DO_VIDEO" --cookies "cookies.txt"
```

O arquivo de cookies deve estar no formato Netscape. Não compartilhe nem envie esse arquivo ao Git: ele contém dados da sua sessão. A leitura de cookies do navegador pode falhar por bloqueios ou criptografia do sistema; nesse caso, use um arquivo de cookies válido.

O FFmpeg é opcional. Se estiver instalado e disponível no PATH, o script pode juntar áudio e vídeo separados para obter a melhor qualidade. Sem ele, baixa o melhor formato que já contém ambos; a qualidade disponível pode ser menor. A extensão do arquivo depende do formato fornecido pelo Facebook.

Se o Facebook mudar e os downloads pararem de funcionar, atualize a dependência com `py -m pip install -U yt-dlp`. Vídeos removidos ou sem acesso na sua conta não poderão ser baixados. Baixe apenas conteúdos seus ou que você tenha autorização para baixar.

Documentação da biblioteca: https://github.com/yt-dlp/yt-dlp

## YouTube

Baixe vídeos do YouTube que sejam seus ou que você tenha autorização para baixar:

```powershell
py baixar_youtube.py "https://www.youtube.com/watch?v=ID_DO_VIDEO"
```

Os arquivos são salvos em `downloads`. Para escolher outra pasta ou baixar várias URLs:

```powershell
py baixar_youtube.py "URL_1" "URL_2" -o "meus_videos"
```

Com o FFmpeg instalado e disponível no PATH, o script seleciona as melhores faixas
de vídeo e áudio e as combina. Sem FFmpeg, baixa o melhor formato que já contém
ambas; a qualidade disponível pode ser menor.

O yt-dlp precisa de um runtime JavaScript para extrair formatos do YouTube:
Node.js 22 ou superior (habilitado automaticamente pelo script) ou Deno 2.3 ou
superior. A dependência `yt-dlp[default]` instala também os scripts de desafio
necessários. Para atualizar a instalação:

```powershell
py -m pip install -U -r requirements.txt
```

## Erro `Cannot parse data`

Esse erro indica que o extrator não conseguiu interpretar a página recebida; não significa necessariamente que o vídeo seja privado. O script normaliza links móveis para `www.facebook.com`, mas isso não garante corrigir falhas do extrator.

Atualize com `py -m pip install -U yt-dlp` e tente novamente. Se persistir, experimente a versão de desenvolvimento com `py -m pip install -U --pre yt-dlp`. Também é possível tentar sua sessão usando `--navegador firefox` ou `--cookies`. Acrescente `--debug` ao comando para obter diagnóstico; revise os logs antes de compartilhá-los.
