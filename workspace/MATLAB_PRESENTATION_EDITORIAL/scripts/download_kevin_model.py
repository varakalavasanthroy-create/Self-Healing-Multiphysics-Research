"""Resume the public Gemma MLX weight file with checked HTTPS range requests."""
from concurrent.futures import ThreadPoolExecutor
from hashlib import file_digest, sha256
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[1] / 'tool_review/kevin_base_model'
URL = ('https://huggingface.co/mlx-community/gemma-2-9b-it-4bit/resolve/'
       'ff12eb39da2cd9b3b0f4b4f9ffb274603f05bb29/model.safetensors')
SIZE = 5_199_450_666
SHA = '48a7ecf7042ed2be8de55f9db624ef25848874a516e4080d29b0db35f4ec2a2c'


def download(bounds):
    start, stop = bounds
    part = ROOT / f'weights-{start}-{stop}.part'
    if not part.exists() or part.stat().st_size != stop - start:
        result = subprocess.run([
            'curl.exe', '--fail', '--location', '--silent', '--show-error',
            '--connect-timeout', '20', '--retry', '2', '--max-time', '450',
            '--range', f'{start}-{stop - 1}', '--output', str(part),
            '--write-out', '%{http_code}', URL
        ], check=True, capture_output=True, text=True)
        assert result.stdout == '206', result.stdout
    assert part.stat().st_size == stop - start, part
    print(f'Verified byte range {start:,}–{stop-1:,}', flush=True)
    return part


def main():
    target = ROOT / 'model.safetensors'
    if target.is_file() and target.stat().st_size == SIZE:
        with target.open('rb') as source:
            assert file_digest(source, 'sha256').hexdigest() == SHA
        print('Pinned public model SHA-256 matched.', flush=True)
        return
    prefix = ROOT / 'model.safetensors.part'
    start = min(prefix.stat().st_size if prefix.is_file() else 0, SIZE)
    chunk_size = max(1, (SIZE - start + 9) // 10)
    ranges = [(offset, min(offset + chunk_size, SIZE)) for offset in range(start, SIZE, chunk_size)]
    print(f'Resuming public model at byte {start:,} in {len(ranges)} HTTPS ranges.', flush=True)
    with ThreadPoolExecutor(max_workers=10) as pool:
        parts = list(pool.map(download, ranges))
    output = ROOT / 'model.safetensors.verified'
    digest = sha256()
    with output.open('wb') as file:
        sources = ([prefix] if start else []) + parts
        for source in sources:
            with source.open('rb') as stream:
                while data := stream.read(4 * 1024 * 1024):
                    digest.update(data)
                    file.write(data)
    assert output.stat().st_size == SIZE
    assert digest.hexdigest() == SHA, digest.hexdigest()
    output.replace(target)
    for part in sources:
        part.unlink()
    print('Completed pinned public model. SHA-256 matched.', flush=True)


if __name__ == '__main__':
    main()
