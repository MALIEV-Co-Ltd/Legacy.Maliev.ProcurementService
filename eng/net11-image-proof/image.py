"""Build one exact, unpublished Procurement API in a disposable GitHub-hosted runner."""
import contextlib
import hashlib
import json
import os
from pathlib import Path
import re
import secrets
import shutil
import signal
import subprocess
import sys
import tempfile
from datetime import datetime, timezone

SOURCES = {
    'subject': (
        '3508a5a2b4b9e125fbbda07cf56db9d6a41e6502',
        '8fa70de79c88cd2d50760f0cd64b1b8467e527f8',
        '30cac78b3682f7e8b070c8f6a3d890aea13780bae69681b0998ee144623e31c3',
        374,
        'b37731c7ca1b4eacaab742693a6bbb3cdf8c2879d0d70680d63bebb3e6ed838b',
    ),
    'defaults': (
        '2ae77236d9c61dbe25b77693e5fd46e9c1867b65',
        '7ce41c19b3d28641d0957f9190fa3e6d97a77c92',
        '916c4b1944128e5420fa4294a1c503fc6d4683fa7a5ab9f3b3f09f41e10e8d80',
        164,
        '1e2c2807ce430cb6c151ec1a28cb6c9d5f84e8ceae6731978ace6f24ef1c188e',
    ),
    'contracts': (
        '78e48ffc4ee000df0510cba5e7c7a3c4c4d539d7',
        'b8172e57562f2e276554e47d4fa0964736c8cbe8',
        '2d1424ad7f128fe9b75cc39f81f3b7bced2246ae44a836e67197427a393871d9',
        19,
        '6a6f979c5ce280798a6730b286ffd69db47f251688e3c0068ef7debbe526f3dc',
    ),
}
CONTEXT_ROOTS = {
    'subject': '',
    'defaults': '.dependencies/Legacy.Maliev.ServiceDefaults',
    'contracts': '.dependencies/Legacy.Maliev.CompatibilityContracts',
}
CONTEXT_SHA256 = '04fef3e3333eea7aefda9dfc8b6805cc8136d5a0827f24a55eb3e45d84480317'
DOCKERFILE = 'Legacy.Maliev.ProcurementService.Api/Dockerfile'
RECIPE = 'aa92a27fa0d61510451dbd46417e241fd85d08e37de35f1d39646eea6bcc03a9'
EXCLUSIONS = '9dcff9fae6bd9b9bbf1f4ea9593407a8ae5f2191951c46bfebde2e21a2ad5101'
ENDPOINT = 'unix:///var/run/docker.sock'
PLATFORM = 'linux/amd64'
FRONTEND = 'a57df69d0ea827fb7266491f2813635de6f17269be881f696fbfdf2d83dda33e'
PINNED_IMAGES = {
    'aspnet': ('11.0', '7307feb1b08419ff3d001b9f0280fbc090f5ec31f8de3caddac5b460e9e284a9',
               '1343905faeeb9aba48983547a7e0ddcd317c5757b2778607002421058a8969c2'),
    'sdk': ('11.0', 'd50f6bd1a60bcc7a16eb0ea542e5663a7ddba5308a35f106c53e5c4465873831',
               'b8d5fff760bad40ab3619edba1ff97cd5764592960092d59d15bae02580de55f'),
}
SAFE_PATH = '/usr/local/bin:/usr/bin:/bin'


def require(condition):
    if not condition:
        raise ValueError('image proof refused')


def digest(value):
    return hashlib.sha256(value).hexdigest()


def now():
    return datetime.now(timezone.utc).isoformat()


def run(argv, env, cwd, timeout=60, limit=16384, diagnostic=subprocess.DEVNULL):
    # Docker, Git, build output and application logs must stay off the published stream.
    with subprocess.Popen(argv, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE if limit else subprocess.DEVNULL,
                          stderr=diagnostic,
                          start_new_session=True) as child:
        try:
            output = child.communicate(timeout=timeout)[0] or b''
        except (subprocess.TimeoutExpired, KeyboardInterrupt):
            # The probe has its own signal handler and cleanup. Give its local
            # Docker operations up to 75 seconds to stop and remove the fixture.
            with contextlib.suppress(ProcessLookupError):
                os.killpg(child.pid, signal.SIGTERM)
            try:
                child.communicate(timeout=75)
            except subprocess.TimeoutExpired:
                with contextlib.suppress(ProcessLookupError):
                    os.killpg(child.pid, signal.SIGKILL)
                child.communicate(timeout=8)
            raise
    require(child.returncode == 0 and len(output) <= limit)
    return output


def fingerprint(files):
    return digest(json.dumps(files, sort_keys=True, separators=(',', ':')).encode('ascii'))


def identify(folder, role, env, context=None):
    commit, tree, roster, count, expected = SOURCES[role]
    require(folder.is_dir() and folder.resolve() == folder)

    def git(*args):
        return run(['/usr/bin/git', *args], env, folder, limit=512_000)

    require(git('rev-parse', 'HEAD', 'HEAD^{tree}').decode().splitlines() == [commit, tree])
    require(not git('status', '--porcelain', '--ignored=matching', '--untracked-files=all'))
    raw = git('ls-tree', '-rz', 'HEAD')
    require(digest(raw) == roster and raw.count(b'\0') == count)
    checked = {}
    expected_index = bytearray()
    for line in raw.removesuffix(b'\0').split(b'\0'):
        info, path = line.split(b'\t', 1)
        name = path.decode()
        target = folder / name
        require(info.startswith(b'100644 blob ') and target.resolve() == target and target.is_file())
        require(not (target.stat().st_mode & 0o111) and target.stat().st_nlink == 1)
        oid = info.split()[-1]
        expected_index.extend(b'H 100644 ' + oid + b' 0\t' + path + b'\0')
        original = git('cat-file', 'blob', oid.decode())
        data = target.read_bytes()
        # A normal Git checkout observes the pinned *.ps1 CRLF policy.
        converted = original.replace(b'\n', b'\r\n') if target.suffix == '.ps1' else original
        require(data == converted)
        checked[name] = digest(data)
        if context is not None:
            # Copy verified bytes only. The context contains no checkout metadata or diagnostic files.
            dest = context / CONTEXT_ROOTS[role] / name
            require(dest.is_relative_to(context) and dest.resolve() == dest)
            dest.parent.mkdir(parents=True, exist_ok=True)
            with dest.open('xb') as stream:
                stream.write(data)
            dest.chmod(0o644)
    index = git('ls-files', '-v', '--stage', '-z')
    require(index == bytes(expected_index))
    checkout = fingerprint(checked)
    require(checkout == expected)
    if role == 'subject':
        require(checked[DOCKERFILE] == RECIPE and checked['.dockerignore'] == EXCLUSIONS)
        require(not (folder / (DOCKERFILE + '.dockerignore')).exists())
    return {'commit': commit, 'tree': tree, 'treeListingSHA256': roster, 'indexSHA256': digest(index),
            'files': count, 'checkoutSHA256': checkout}


def verify_context(context):
    require(context.is_dir() and context.resolve() == context)
    files = {}
    for path in context.rglob('*'):
        require(not path.is_symlink())
        if path.is_dir():
            require(next(path.iterdir(), None) is not None and path.stat().st_mode & 0o7777 == 0o755)
        else:
            require(path.is_file() and path.stat().st_nlink == 1 and path.stat().st_mode & 0o7777 == 0o644)
            files[path.relative_to(context).as_posix()] = digest(path.read_bytes())
    observed = fingerprint(files)
    require(observed == CONTEXT_SHA256)
    return {'files': len(files), 'checkoutSHA256': observed}


def stage_context(work, context, env):
    # Procurement's unchanged recipe copies two public peers under .dependencies/.
    context.mkdir(mode=0o700)
    require(context.resolve() == context)
    inputs = {k: identify(work / k, k, env, context) for k in SOURCES}
    for path in context.rglob('*'):
        if path.is_dir() and not path.is_symlink():
            path.chmod(0o755)
    return inputs, verify_context(context)


def builder(inspection):
    require(0 < len(inspection) <= 16384)
    require(all(c.isprintable() or c in '\r\n\t' for c in inspection))
    lines = inspection.splitlines()
    headers = lines[:lines.index('Nodes:')]
    require(all(not s or s.startswith(('Name:', 'Driver:', 'Last Activity:')) for s in headers))
    for field, required in [('Name:', 'default'), ('Driver:', 'docker')]:
        require([s[len(field):].strip() for s in headers if s.startswith(field)] == [required])


def resolve(role, fetch):
    tag, index_digest, manifest_digest = PINNED_IMAGES[role]
    index = fetch(role, index_digest)
    require(digest(index) == index_digest)
    selected = [m for m in json.loads(index)['manifests']
                if m['platform']['os'] == 'linux' and m['platform']['architecture'] == 'amd64']
    require(len(selected) == 1 and selected[0]['digest'] == 'sha256:' + manifest_digest)
    manifest = fetch(role, manifest_digest)
    require(digest(manifest) == manifest_digest and len(manifest) == selected[0]['size'])
    config = json.loads(manifest)['config']['digest']
    require(re.fullmatch(r'sha256:[a-f0-9]{64}', config))
    return {'tag': tag, 'indexSHA256': index_digest, 'manifestSHA256': manifest_digest, 'config': config}


def observed_bases(progress):
    """Check actual BuildKit resolution. The original Dockerfile uses floating tags."""
    require(0 < len(progress) < 8_000_000)
    lines = progress.decode('utf-8', 'replace').splitlines()
    sources = {'frontend': ('docker-image://docker.io/docker/dockerfile:1.7', FRONTEND)}
    for role, (tag, index, _) in PINNED_IMAGES.items():
        sources[role] = (f'mcr.microsoft.com/dotnet/{role}:{tag}', index)
    result = {}
    for role, (prefix, expected) in sources.items():
        pattern = re.compile(r'^#\d+ (?:resolve |(?:\[.+\] )?FROM )?' + re.escape(prefix)
                             + r'@sha256:([a-f0-9]{64})(?: (?:\d+(?:\.\d+)?s )?done)?$')
        matches = {m[1] for line in lines if (m := pattern.fullmatch(line))}
        require(matches == {expected})
        result[role] = expected
    return result


def binding(iid, observed, metadata):
    config = metadata['containerimage.config.digest']
    manifest = metadata['containerimage.digest']
    for value in (iid, observed, config, manifest):
        require(re.fullmatch(r'sha256:[0-9a-f]{64}', value))
    require(iid in (config, manifest) and observed in (config, manifest))
    return {'id': observed, 'config': config, 'manifest': manifest}


def cleanup(docker, by_tag, tag, info):
    """An unbound tag cannot be deleted. Fail the job and retain the runner disposal boundary."""
    info['ownedTagRemoved'] = False
    current = by_tag()
    if current:
        require(re.fullmatch('sha256:[a-f0-9]{64}', current))
        require(info.get('image', {}).get('id') == current)
        require(docker('image', 'inspect', '--format', '{{.Id}}', tag) == current)
        docker('image', 'rm', '--no-prune', tag)
    info['ownedTagRemoved'] = not by_tag()
    require(info['ownedTagRemoved'])


def qualify(work, scratch, report, info):
    env = {'HOME': str(scratch), 'DOCKER_CONFIG': str(scratch / 'docker'), 'PATH': SAFE_PATH,
           'GIT_TERMINAL_PROMPT': '0', 'GIT_CONFIG_NOSYSTEM': '1', 'GIT_NO_LAZY_FETCH': '1',
           'GIT_ALLOW_PROTOCOL': '', 'GIT_NO_REPLACE_OBJECTS': '1', 'LANG': 'C.UTF-8'}
    (scratch / 'docker').mkdir(mode=0o700)
    src = scratch / 'context'
    binary = Path(shutil.which('docker', path=SAFE_PATH)).resolve()
    command = [str(binary), '--host', ENDPOINT]

    def docker(*args, **kwargs):
        return run(command + list(args), env, src, **kwargs).decode().strip()

    def fetch(component, sha):
        url = f'https://mcr.microsoft.com/v2/dotnet/{component}/manifests/sha256:{sha}'
        headers = ('application/vnd.oci.image.index.v1+json, application/vnd.docker.distribution.manifest.list.v2+json, '
                   'application/vnd.oci.image.manifest.v1+json, application/vnd.docker.distribution.manifest.v2+json')
        return run(['/usr/bin/curl', '--proto', '=https', '--silent', '--fail', '--max-time', '20',
                    '--retry', '1', '-H', 'Accept: ' + headers, url], env, scratch, limit=65536)

    info['stage'] = 'source'
    info['inputs'], info['context'] = stage_context(work, src, env)
    info['dockerfileSHA256'] = RECIPE
    info['dockerignoreSHA256'] = EXCLUSIONS
    info['stage'] = 'local-builder'
    require(docker('version', '--format', '{{.Server.Os}}/{{.Server.Arch}}') == PLATFORM)
    builder(docker('buildx', 'inspect', 'default'))
    version = docker('version', '--format', '{{.Client.Version}} {{.Server.Version}}')
    buildx = docker('buildx', 'version')
    require(all(re.fullmatch(r'[A-Za-z0-9._/+ -]{1,256}', s) for s in (version, buildx)))
    info.update(versions=version, buildx=buildx, dockerSHA256=digest(binary.read_bytes()), platform=PLATFORM)
    info['stage'] = 'image-pins'
    info['registry'] = {k: resolve(k, fetch) for k in PINNED_IMAGES}
    tag = 'maliev-procurement-local:smoke-' + secrets.token_hex(12)

    def by_tag():
        return docker('image', 'ls', '--no-trunc', '--filter', 'reference=' + tag, '--format', '{{.ID}}')

    require(not by_tag())
    info['stage'] = 'build'
    try:
        require(verify_context(src) == info['context'])
        with tempfile.TemporaryFile(dir=scratch) as log:
            docker('buildx', 'build', '--builder', 'default', '--platform', PLATFORM, '--progress', 'plain',
                   '--load', '--no-cache', '--pull', '--file', DOCKERFILE, '--metadata-file', str(scratch / 'result.json'),
                   '--iidfile', str(scratch / 'iid'), '--tag', tag, '.', timeout=840, limit=0, diagnostic=log)
            info['stage'] = 'image-identity'
            image = docker('image', 'inspect', '--format', '{{.Id}}', tag)
            require(by_tag() == image)
            info['image'] = binding((scratch / 'iid').read_text().strip(), image,
                                    json.loads((scratch / 'result.json').read_bytes()))
            info['stage'] = 'image-resolution'
            log.seek(0)
            info['observedBases'] = observed_bases(log.read(8_000_000))
        require(verify_context(src) == info['context'])
        require({k: identify(work / k, k, env) for k in SOURCES} == info['inputs'])
        info['stage'] = 'startup'
        receipt = report / 'probe.json'
        info['probeCleanupVerified'] = False
        try:
            run([sys.executable, '-I', '-B', str(Path(__file__).with_name('probe.py')), image, str(receipt)],
                env, scratch, timeout=300, limit=0)
        finally:
            if receipt.is_file() and not receipt.is_symlink():
                payload = receipt.read_bytes()
                info['probeSHA256'] = digest(payload)
                probe = json.loads(payload)
                info['probeCleanupVerified'] = (probe.get('containerCleanup') is True
                                                and probe.get('fixtureCleanup') is True)
        require(info['probeCleanupVerified'] and probe.get('passed') is True)
        require(probe['phase'] == 'complete' and probe['imageId'] == image and probe['httpStatus'] == 200)
        require(probe['exactResponse'] is True and probe['pid1Mapped11'] is True)
        require(probe['referenceCommit'] == info['inputs']['subject']['commit'])
        require(probe['baseSettingsMatched'] is True and probe['effectiveResourceLimits'] is True)
        info['stage'] = 'image-cleanup'
    finally:
        cleanup(docker, by_tag, tag, info)
    info['stage'] = 'complete'


def main():
    os.umask(0o077)
    work = Path.cwd().resolve()
    report = Path(sys.argv[1]).absolute()
    require(not report.is_relative_to(work) and report.resolve() == report)
    report.mkdir(mode=0o700)
    info = {'started': now(), 'stage': 'setup', 'success': False, 'published': False,
            'deployed': False, 'dependencyReadiness': None, 'productionQualified': False}
    try:
        with tempfile.TemporaryDirectory(dir=report.parent, prefix='image-') as private:
            qualify(work, Path(private), report, info)
        info['success'] = True
    except (Exception, KeyboardInterrupt):
        print('Isolated image proof stopped at ' + info['stage'] + '. Details withheld.', file=sys.stderr)
    finally:
        info['end'] = now()
        with (report / 'build.json').open('x') as output:
            json.dump(info, output, sort_keys=True, indent=2)
            output.write('\n')
    return 0 if info['success'] else 1


if __name__ == '__main__':
    def stop(*_):
        for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
            signal.signal(sig, signal.SIG_IGN)
        raise KeyboardInterrupt

    for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
        signal.signal(sig, stop)
    raise SystemExit(main())
