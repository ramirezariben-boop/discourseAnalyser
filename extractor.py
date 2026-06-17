import argparse
import json
import os
import re
from pathlib import Path

from yt_dlp import YoutubeDL

DEFAULT_CHANNEL_URL = "https://www.youtube.com/@PrestonStewart/videos"
DEFAULT_LIMIT = 10
LANGUAGE_PRIORITY = ["en", "es", "de"]


def extract_channel_username(url: str) -> str:
    match = re.search(r"(/@[\w\.-]+)", url)
    if match:
        return match.group(1).replace("/", "").replace("@", "")

    fallback = url.rstrip("/").split("/")[-1]
    return re.sub(r"[^\w.-]", "_", fallback) or "canal"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Extrae transcripts de videos de un canal de YouTube."
    )
    parser.add_argument(
        "channel_url",
        nargs="?",
        default=DEFAULT_CHANNEL_URL,
        help="URL del canal o pestaña /videos de YouTube.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=DEFAULT_LIMIT,
        help="Cantidad máxima de videos a procesar.",
    )
    parser.add_argument(
        "--output-dir",
        default="transcripts",
        help="Carpeta base donde se guardarán los transcripts.",
    )
    return parser


def clean_title(title: str) -> str:
    return re.sub(r'[\\/*?:"<>|]', "", title)[:80].strip() or "video"


def extract_text_from_subtitles(ydl: YoutubeDL, video_id: str) -> str:
    dict_info = ydl.extract_info(f"https://youtu.be/{video_id}", download=False)
    subtitle_sources = dict_info.get("subtitles") or dict_info.get("automatic_captions") or {}

    for lang in LANGUAGE_PRIORITY:
        if lang not in subtitle_sources:
            continue

        subtitle_formats = subtitle_sources[lang]
        subtitle_url = None

        for fmt in subtitle_formats:
            if fmt.get("ext") == "json3":
                subtitle_url = fmt.get("url")
                break

        if not subtitle_url and subtitle_formats:
            subtitle_url = subtitle_formats[0].get("url")

        if not subtitle_url:
            continue

        raw_subtitles = ydl.urlopen(subtitle_url).read().decode("utf-8")
        if '"events"' in raw_subtitles:
            return extract_json3_text(raw_subtitles)
        return extract_vtt_text(raw_subtitles)

    return ""


def extract_json3_text(raw_subtitles: str) -> str:
    data = json.loads(raw_subtitles)
    lines = []
    for event in data.get("events", []):
        if "segs" not in event:
            continue
        line = "".join(seg.get("utf8", "") for seg in event["segs"]).strip()
        if line:
            lines.append(line)
    return " ".join(lines)


def extract_vtt_text(raw_subtitles: str) -> str:
    text = re.sub(r"<[^>]*>", "", raw_subtitles)
    text = re.sub(
        r"\d\d:\d\d:\d\d\.\d\d\d --> \d\d:\d\d:\d\d\.\d\d\d.*",
        "",
        text,
    )
    return "\n".join(
        line.strip()
        for line in text.splitlines()
        if line.strip() and not line.isdigit() and line.strip() != "WEBVTT"
    )


def main() -> None:
    args = build_parser().parse_args()
    username = extract_channel_username(args.channel_url)
    output_dir = Path(args.output_dir) / username
    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"Buscando y descargando transcripts del canal: @{username}...")

    ydl_opts = {
        "extract_flat": False,
        "playlistend": args.limit,
        "skip_download": True,
        "writesubtitles": True,
        "writeautomaticsub": True,
        "subtitleslangs": LANGUAGE_PRIORITY,
        "quiet": True,
        "no_warnings": True,
    }

    try:
        with YoutubeDL(ydl_opts) as ydl:
            result = ydl.extract_info(args.channel_url, download=False)
            if "entries" not in result:
                print("No se encontraron videos.")
                return

            video_list = list(result["entries"])
            total = len(video_list)
            print(f"Se encontraron {total} videos. Procesando textos...\n")

            for index, video in enumerate(video_list, start=1):
                video_id = video.get("id")
                title = video.get("title", f"video_{video_id}")
                safe_title = clean_title(title)

                print(f"[{index}/{total}] Extrayendo texto de: {title}")

                try:
                    full_text = extract_text_from_subtitles(ydl, video_id)
                except Exception as sub_err:
                    full_text = f"Error al decodificar subtitulos: {sub_err}"

                if not full_text or full_text.startswith("Error"):
                    full_text = (
                        "No se pudieron extraer subtitulos para este video "
                        "(podrian estar desactivados)."
                    )

                file_path = output_dir / f"{index:02d} - {safe_title}.txt"
                with file_path.open("w", encoding="utf-8") as file:
                    file.write(f"TITULO: {title}\n")
                    file.write(f"URL: https://youtu.be/{video_id}\n\n")
                    file.write(full_text)

            print(f"\nProceso terminado. Transcripts guardados en: '{output_dir}'")

    except Exception as err:
        print(f"Error general en el proceso: {err}")


if __name__ == "__main__":
    main()
