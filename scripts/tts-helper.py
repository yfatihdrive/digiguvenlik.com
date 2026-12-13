import argparse
import asyncio
import os
import subprocess
import sys
import edge_tts

FFPROBE = r"C:\Users\Monster\AppData\Local\ffmpeg\ffmpeg-9.0.2-essentials_build\bin\ffprobe.exe"


async def synthesize(text: str, out_path: str, voice: str, rate: str) -> None:
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    comm = edge_tts.Communicate(text, voice, rate=rate)
    await comm.save(out_path)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--text", required=True)
    parser.add_argument("--out", required=True)
    parser.add_argument("--voice", default="tr-TR-AhmetNeural")
    parser.add_argument("--rate", default="+10%")
    args = parser.parse_args()

    asyncio.run(synthesize(args.text, args.out, args.voice, args.rate))

    if os.path.exists(FFPROBE):
        res = subprocess.run(
            [
                FFPROBE,
                "-v",
                "error",
                "-show_entries",
                "format=duration",
                "-of",
                "default=noprint_wrappers=1:nokey=1",
                args.out,
            ],
            capture_output=True,
            text=True,
        )
        print(res.stdout.strip() or "0")
    else:
        print("0")


if __name__ == "__main__":
    main()
