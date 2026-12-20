"""Verify the actual frozen and security-patched producer pair for the Supplier test.

This read-only gate does not change workflow pins, producer source, or run tests.
"""
import argparse
import hashlib
from pathlib import Path
import subprocess

OLD = "ecb05cbbd68717e415f69df2ac488c1d323b1da3"
NEW = "2ae77236d9c61dbe25b77693e5fd46e9c1867b65"
FILE = "src/Legacy.Maliev.ServiceDefaults/Legacy.Maliev.ServiceDefaults.csproj"
EXPECTED_BEFORE = "e0b355268560f876589b40fd0b935bb690197a1d12d6f13198bb2a83679eca5a"
EXPECTED_AFTER = "a928b0e622df164f955d4bb3af09df6f23152c1463accaf02b3cc6c4c7a52c18"
ADDED = b'    <PackageReference Include="Microsoft.Bcl.Cryptography" Version="10.0.16" />\n'

def validate(repo):
    def git(*args):
        return subprocess.check_output(["git","-C",str(repo),*args], timeout=10)
    if git("rev-parse","HEAD").decode().strip()!=NEW or git("status","--porcelain","--untracked-files=all"):
        raise ValueError("expected clean reviewed shared producer checkout")
    if git("show","-s","--format=%P",NEW).decode().strip()!=OLD:
        raise ValueError("expected exact frozen immediate parent")
    if git("diff","--numstat",OLD,NEW).decode().strip()!=f"1\t0\t{FILE}":
        raise ValueError("expected one-line change in the single reviewed project file")
    old=git("show",f"{OLD}:{FILE}")
    new=git("show",f"{NEW}:{FILE}")
    digest=lambda b: hashlib.sha256(b).hexdigest()
    if (digest(old),digest(new))!=(EXPECTED_BEFORE,EXPECTED_AFTER) or (
        new.count(ADDED)!=1 or new.replace(ADDED,b"",1)!=old or (repo/FILE).read_bytes()!=new
    ):
        raise ValueError("the audited package-only overlay did not match exactly")
    return {"baseline": OLD, "overlay": NEW, "files_changed": 1, "lines_added": 1}

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("producer",type=Path)
    print(validate(p.parse_args().producer.resolve(strict=True)))
