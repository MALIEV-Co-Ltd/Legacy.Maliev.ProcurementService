"""Local immutable Procurement image liveness only. The build owner binds and removes the image."""
import base64
import hashlib
import io
import json
import os
import re
import secrets
import select
import shutil
import signal
import stat
import struct
import subprocess
import sys
import tarfile
import tempfile
import time
from pathlib import Path

SHM = Path('/dev/shm')
ENDPOINT = 'unix:///var/run/docker.sock'
PATH = '/usr/local/bin:/usr/bin:/bin'
APP = 'Legacy.Maliev.ProcurementService.Api'
ENTRY = ['dotnet', APP + '.dll']
CONFIG = '/app/appsettings.Production.json'
PROJECTS = [f'Legacy.Maliev.ProcurementService.{role}' for role in ('Api', 'Application', 'Data', 'Domain')]
PROJECTS += ['Legacy.Maliev.ServiceDefaults', 'Legacy.Maliev.CompatibilityContracts']
# Expected runtime payload derived from exact Procurement assets and public archive members.
REFERENCE_COMMIT = '3508a5a2b4b9e125fbbda07cf56db9d6a41e6502'
SETTINGS_SHA256 = 'd23c8ea8e5ec65dc0425ed341a99eb2d4460bc922b42a45b8201ddb6a68d3442'
PACKAGE_GRAPH = '02d7a0ea0395fdd01cbd255843584070921591238430d554866e4a5cb2bdd6ac'
PACKAGE_FILES = '6f344e701aee9694c571556d67e8ccf0afc7e2f9f4899a95182e094f03232336'
TMPFS = 'rw,noexec,nosuid,nodev,size=16m,mode=1777'
FRAMEWORKS = {'Microsoft.NETCore.App': '11.0.1', 'Microsoft.AspNetCore.App': '11.0.1'}
REQUEST = b'GET /procurement/liveness HTTP/1.0\r\nHost: 127.0.0.1:8080\r\nConnection: close\r\n\r\n'
LABEL = 'org.maliev.procurement-smoke'


def require(condition):
    if not condition:
        raise ValueError('runtime condition not established')


def decode(raw):
    def unique(pairs):
        data = dict(pairs)
        require(len(data) == len(pairs))
        return data
    return json.loads(raw, object_pairs_hook=unique, parse_constant=lambda _: require(False))


def command(work, args, *, timeout=8, stdin=None):
    """Exclude ambient Docker, proxy and authentication settings. Discard all diagnostics."""
    env = {'PATH': PATH, 'HOME': str(work), 'DOCKER_CONFIG': str(work), 'LANG': 'C'}
    deadline = time.monotonic() + timeout
    buf = bytearray()
    with subprocess.Popen(args, cwd=work, env=env, start_new_session=True,
                          stdin=subprocess.PIPE if stdin else subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as proc:
        try:
            if stdin:
                proc.stdin.write(stdin)
                proc.stdin.flush()
            while True:
                remaining = deadline - time.monotonic()
                require(remaining > 0 and select.select([proc.stdout], [], [], remaining)[0])
                chunk = os.read(proc.stdout.fileno(), 65536)
                if not chunk:
                    break
                buf.extend(chunk)
                require(len(buf) <= 1024 * 1024)
            if stdin:
                proc.stdin.close()
            return proc.wait(timeout=max(0, deadline - time.monotonic())), bytes(buf)
        finally:
            if proc.poll() is None:
                os.killpg(proc.pid, signal.SIGKILL)


def private_directory():
    info = SHM.stat()
    dev = f'{os.major(info.st_dev)}:{os.minor(info.st_dev)}'
    mounts = [s for s in Path('/proc/self/mountinfo').read_text().splitlines()
              if s.split()[2:5:2] == [dev, str(SHM)]]
    require(SHM.resolve() == SHM and len(mounts) == 1 and ' - tmpfs ' in mounts[0])
    return Path(tempfile.mkdtemp(prefix='.procurement-', dir=SHM))


def fixture(work, path, uid):
    """A single read-only file, private to the runner and the image's numeric user."""
    meta = work.stat()
    require(meta.st_uid == os.geteuid() and stat.S_IMODE(meta.st_mode) == 0o700)
    # A one-use verification fixture only. The random private half stays in the
    # pipe and never enters Python, a file, the container, command arguments or logs.
    rc, public = command(work, ['/bin/bash', '--noprofile', '--norc', '-c',
        'set -euo pipefail; /usr/bin/openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 '
        '| /usr/bin/openssl pkey -pubout'], timeout=15)
    require(rc == 0 and re.fullmatch(
        rb'-----BEGIN PUBLIC KEY-----\n[A-Za-z0-9+/=\n]{390,440}-----END PUBLIC KEY-----\n', public))
    settings = {
        'CORS': {'AllowedOrigins': ['https://procurement.example.test', 'https://localhost']},
        # Both distinct EF registrations require an explicit slot. Neither is used by liveness.
        'ConnectionStrings': {
            role + 'DbContext': 'Host=127.0.0.1;Port=1;Database=unused_' + role.lower() +
                                ';Username=fixture;Timeout=1;Pooling=false'
            for role in ('Supplier', 'PurchaseOrder')
        },
        'Cache': {'RedisEnabled': False},
        'Jwt': {'Issuer': 'https://procurement.example.test', 'Audience': 'procurement-observation',
                'PublicKey': base64.b64encode(public).decode('ascii')},
        'Observability': {'TracingEnabled': False, 'RuntimeMetricsEnabled': False},
        'OTEL_EXPORTER_OTLP_ENDPOINT': '',
    }
    with os.fdopen(os.open(path, os.O_EXCL | os.O_CREAT | os.O_WRONLY | os.O_NOFOLLOW, 0o600), 'w') as stream:
        json.dump(settings, stream)
    path.chmod(0o400)
    if uid != meta.st_uid:
        # Linux POSIX_ACL_XATTR_VERSION 2. Only the individual user has masked read access.
        none = 0xffffffff
        rows = [(1, 4, none), (2, 4, uid), (4, 0, none), (16, 4, none), (32, 0, none)]
        acl = struct.pack('<I', 2) + b''.join(struct.pack('<HHI', *entry) for entry in rows)
        os.setxattr(path, 'system.posix_acl_access', acl)
        require(os.getxattr(path, 'system.posix_acl_access') == acl)
    created = path.lstat()
    require(stat.S_ISREG(created.st_mode) and created.st_uid == meta.st_uid and created.st_nlink == 1
            and stat.S_IMODE(created.st_mode) == (0o400 if uid == meta.st_uid else 0o440))


def digest(data):
    return hashlib.sha256(json.dumps(data, sort_keys=True, separators=(',', ':')).encode('ascii')).hexdigest()


def runtime_config(raw):
    options = decode(raw)['runtimeOptions']
    refs = options['frameworks']
    require(options['tfm'] == 'net11.0' and len(refs) == 2)
    require({f['name']: f['version'] for f in refs} == dict.fromkeys(FRAMEWORKS, '11.0.0'))
    require(not set(options).intersection(('rollForward', 'includedFrameworks', 'framework')))


def dependency_files(raw):
    """Bind names before passing file paths to the CLI. Four package IDs differ from their DLL names."""
    deps = decode(raw)
    tfm = '.NETCoreApp,Version=v11.0'
    require(deps['runtimeTarget']['name'] == tfm and set(deps['targets']) == {tfm})
    libraries = deps['libraries']
    target = deps['targets'][tfm]
    require(len(libraries) == 66 and set(libraries) == set(target))
    projects = {name + '/1.0.0' for name in PROJECTS}
    files, packages = {}, {}
    for name in sorted(libraries):
        item = libraries[name]
        member, = target[name]['runtime']
        require(not target[name].get('runtimeTargets'))
        if name in projects:
            require(item['type'] == 'project' and member == name.split('/')[0] + '.dll')
        else:
            require(item['type'] == 'package')
            packages[name] = [member, item['sha512']]
        filename = member.split('/')[-1]
        require(target[name]['runtime'][member].get('localPath', filename) == filename)
        files[name] = '/app/' + filename
    require(len(packages) == 60 and digest(packages) == PACKAGE_GRAPH)
    require(len(set(files.values())) == len(files))
    return files


def assembly_receipt(files, raw):
    projects, packages = {}, {}
    for key, line in zip(files, raw.decode('ascii').splitlines(), strict=True):
        value, path = line.split()
        require(re.fullmatch('[a-f0-9]{64}', value) and path == files[key])
        if key.partition('/')[0] in PROJECTS:
            projects[key] = value
        else:
            packages[key] = value
    require(len(projects) == 6 and len(packages) == 60 and digest(packages) == PACKAGE_FILES)
    return dict(projects=projects, packageCount=60, packageGraphSHA256=PACKAGE_GRAPH,
                packageFilesSHA256=PACKAGE_FILES)


def runtimes(raw):
    records = {}
    for line in raw.decode('ascii').splitlines():
        item = re.fullmatch(r'(Microsoft\.(?:NETCore|AspNetCore)\.App) (\d+\.\d+\.\d+) '
                            r'\[/usr/share/dotnet/shared/\1\]', line)
        require(item and item[1] not in records)
        records[item[1]] = item[2]
    require(records == FRAMEWORKS)
    return records


def response(raw):
    """HTTP/1.0 requests use a close-delimited or exact length body, never a redirect client."""
    headers, separator, body = raw.partition(b'\r\n\r\n')
    lines = headers.split(b'\r\n')
    first = re.fullmatch(rb'HTTP/1\.[01] ([1-5][0-9]{2})( [^\r\n]*)?', lines[0])
    require(first and separator and len(headers) < 16384)
    status = int(first[1])
    length = None
    for line in lines[1:]:
        name, colon, value = line.partition(b':')
        name = name.lower()
        require(colon and re.fullmatch(b'[a-z0-9-]+', name))
        if name == b'content-length':
            require(length is None and value.strip().isdigit())
            length = int(value.strip())
        if name in (b'transfer-encoding', b'content-encoding', b'location', b'set-cookie'):
            return status, False
    return status, status == 200 and length in (None, 7) and body == b'Healthy'


class Session:
    def __init__(self, work, image):
        self.work = work
        self.path = work / 'fixture'
        self.image = image
        self.cli = [shutil.which('docker', path=PATH), '--host', ENDPOINT]
        self.owner = secrets.token_hex(18)
        self.name = 'procurement-liveness-' + self.owner
        self.label = LABEL + '=' + self.owner
        self.cid = None
        self.attempted = False

    def docker(self, *args):
        status, output = command(self.work, self.cli + list(args))
        require(status == 0)
        return output

    def inspect(self, kind, identity, fields):
        # Docker omits unset Config.Cmd and Config.Volumes. Go's index
        # returns null for those optional keys without accepting any values.
        optional = {'Config.Cmd', 'Config.Volumes'}
        template = '\n'.join(
            '{{json (index .Config "' + key.split('.')[1] + '")}}'
            if key in optional else '{{json .' + key + '}}'
            for key in fields.split()
        )
        raw = self.docker(kind, 'inspect', '--format', template, identity)
        rows = raw.splitlines()
        require(len(rows) == len(fields.split()))
        return [decode(row) for row in rows]

    def check_image(self):
        iid, system, cpu, user, entry, args, cwd, volumes = self.inspect(
            'image', self.image, 'Id Os Architecture Config.User Config.Entrypoint Config.Cmd '
                                'Config.WorkingDir Config.Volumes')
        require((iid, system, cpu, entry, cwd) == (self.image, 'linux', 'amd64', ENTRY, '/app'))
        require(not args and not volumes and user == '1654')
        # Keep the image's port contract and reject environment-based application overrides.
        projection = ('{{range .Config.Env}}{{if or (eq . "APP_UID=1654") '
                      '(eq . "ASPNETCORE_HTTP_PORTS=8080") '
                      '(eq . "ASPNETCORE_URLS=http://+:8080")}}{{println .}}{{else}}'
                      '{{println (index (split . "=") 0)}}{{end}}{{end}}')
        # The per-item println and the Docker formatter can both append a newline.
        projected = self.docker('image', 'inspect', '--format', projection, self.image)
        keys = projected.removesuffix(b'\n').splitlines()
        allowed = {b'ASPNETCORE_URLS=http://+:8080', b'ASPNETCORE_HTTP_PORTS=8080', b'PATH', b'APP_UID=1654',
                   b'DOTNET_VERSION', b'ASPNET_VERSION', b'DOTNET_RUNNING_IN_CONTAINER',
                   b'DOTNET_SYSTEM_GLOBALIZATION_INVARIANT', b'LANG', b'LC_ALL', b'LANGUAGE', b'HOME', b'TZ'}
        require(len(keys) == len(set(keys)) and b'ASPNETCORE_URLS=http://+:8080' in keys and set(keys) <= allowed)
        require(b'APP_UID=1654' in keys)
        self.user = user

    def limits_available(self):
        # Require memory, CPU quota and task support on a unified hierarchy before create.
        fields = ('CgroupVersion', 'MemoryLimit', 'CPUCfsQuota', 'PidsLimit')
        projection = '\n'.join('{{json .' + field + '}}' for field in fields)
        values = self.docker('info', '--format', projection).splitlines()
        version, memory, cpu, pids = [decode(row) for row in values]
        require(version == '2' and memory is True and cpu is True and pids is True)

    def check_settings(self):
        # Only one, still-stopped container file. Never extract a member to disk or print data.
        raw = self.docker('cp', self.cid + ':/app/appsettings.json', '-')
        require(0 < len(raw) <= 65536)
        with tarfile.open(mode='r:', fileobj=io.BytesIO(raw)) as archive:
            member, = archive.getmembers()
            require(member.name == 'appsettings.json' and member.isfile() and 0 < member.size <= 4096)
            require(hashlib.sha256(archive.extractfile(member).read()).hexdigest() == SETTINGS_SHA256)

    def owned(self):
        ids = self.docker('container', 'ls', '--all', '--no-trunc', '--filter', 'label=' + self.label,
                          '--format', '{{.ID}}').decode('ascii').splitlines()
        require(len(ids) <= 1 and all(re.fullmatch('[a-f0-9]{64}', i) for i in ids))
        return ids

    def check_owner(self, cid):
        iid, name, image = self.inspect('container', cid, 'Id Name Image')
        require([iid, name, image] == [cid, '/' + self.name, self.image])

    def create(self):
        require(not self.owned())
        self.attempted = True
        observed = self.docker(
            'container', 'create', '--pull=never', '--name', self.name, '--label', self.label,
            '--network', 'none', '--log-driver', 'none', '--restart', 'no', '--no-healthcheck',
            '--cap-drop', 'ALL', '--security-opt', 'no-new-privileges', '--pids-limit', '128',
            '--memory', '512m', '--cpus', '1', '--read-only', '--tmpfs', '/tmp:' + TMPFS,
            '--env', 'HOME=/tmp', '--env', 'DOTNET_EnableDiagnostics=0',
            '--mount', f'type=bind,src={self.path},dst={CONFIG},readonly', self.image
        ).decode('ascii').strip()
        require(re.fullmatch('[a-f0-9]{64}', observed))
        self.cid = observed
        require(self.owned() == [self.cid])
        self.check_owner(self.cid)
        self.check_container(False)

    def check_container(self, running):
        (uid, program, args, net, bindings, publish, ports, privileged, logging, mounts,
         state, restarts) = self.inspect(
            'container', self.cid, 'Config.User Path Args HostConfig.NetworkMode HostConfig.PortBindings '
                                   'HostConfig.PublishAllPorts NetworkSettings.Ports HostConfig.Privileged '
                                   'HostConfig.LogConfig.Type Mounts State.Status RestartCount')
        require(uid == self.user and [program] + args == ENTRY and net == 'none')
        require(not bindings and publish is False and not any((ports or {}).values())
                and privileged is False and logging == 'none')
        mount, = [m for m in mounts if m['Type'] == 'bind']
        require(mount['Source'] == str(self.path) and mount['Destination'] == CONFIG and mount['RW'] is False)
        require(all(m == mount or m['Type'] == 'tmpfs' and m['Destination'] == '/tmp' for m in mounts))
        root, tmp, memory, cpus, limit, caps, security = self.inspect(
            'container', self.cid, 'HostConfig.ReadonlyRootfs HostConfig.Tmpfs HostConfig.Memory '
                                   'HostConfig.NanoCpus HostConfig.PidsLimit HostConfig.CapDrop HostConfig.SecurityOpt')
        require(root is True and tmp == {'/tmp': TMPFS} and memory == 536870912)
        require(cpus == 1_000_000_000 and limit == 128 and caps == ['ALL'])
        require(security in (['no-new-privileges'], ['no-new-privileges=true']))
        require(state == ('running' if running else 'created') and restarts == 0)

    def read_file(self, path):
        return self.docker('exec', self.cid, '/usr/bin/cat', path)

    def check_process(self):
        self.check_container(True)
        for resource, expected in (('cpu.max', b'100000 100000'), ('memory.max', b'536870912'),
                                   ('pids.max', b'128')):
            require(self.read_file('/sys/fs/cgroup/' + resource).strip() == expected)
        status = self.read_file('/proc/1/status')
        require(re.findall(rb'^Name:\s+(\S+)$', status, re.M) == [b'dotnet'])
        uid, = re.findall(rb'^Uid:[ \t]+(.+)$', status, re.M)
        require(uid.split() == [self.user.encode()] * 4)
        require(self.read_file('/proc/1/cmdline') == ('\0'.join(ENTRY) + '\0').encode())

    def inventory(self):
        versions = runtimes(self.docker('exec', self.cid, 'dotnet', '--list-runtimes'))
        runtime_config(self.read_file(f'/app/{APP}.runtimeconfig.json'))
        files = dependency_files(self.read_file(f'/app/{APP}.deps.json'))
        sums = self.docker('exec', self.cid, '/usr/bin/sha256sum', *files.values())
        return versions, assembly_receipt(files, sums)

    def loaded_frameworks(self):
        # Project just pass/fail from the process maps. Never retain a memory map.
        self.docker('exec', self.cid, '/bin/bash', '--noprofile', '--norc', '-c',
            "set -eu; grep -Eq '/shared/Microsoft[.]NETCore[.]App/11[.]0[.]1/libcoreclr[.]so$' /proc/1/maps; "
            "grep -Eq '/shared/Microsoft[.]AspNetCore[.]App/11[.]0[.]1/Microsoft[.]AspNetCore[.][^ ]+[.]dll$' /proc/1/maps")

    def liveness(self, record):
        # This image family has Bash and coreutils. No HTTP client or redirect handling.
        connect = ('if ! { exec 3<>/dev/tcp/127.0.0.1/8080; } 2>/dev/null; then exit 42; fi; '
                   'printf "%s" "$1" >&3 || exit 43; /usr/bin/head -c 16385 <&3')
        deadline = time.monotonic() + 35
        for attempt in range(1, 31):
            left = deadline - time.monotonic()
            require(left > 0)
            record['attempts'] = attempt
            status, raw = command(self.work, self.cli + [
                'exec', self.cid, '/bin/bash', '--noprofile', '--norc', '-c', connect, 'procurement',
                REQUEST.decode('ascii')
            ], timeout=min(5, left))
            if status == 42 and not raw:
                time.sleep(0.5)
                continue
            require(status == 0 and len(raw) <= 16384)
            record['httpStatus'], record['exactResponse'] = response(raw)
            require(record['exactResponse'])
            return
        raise TimeoutError

    def cleanup(self):
        if not self.attempted:
            return
        # A missing label after create cannot prove that this caller removed its own container.
        cid, = self.owned()
        require(self.cid is None or self.cid == cid)
        self.check_owner(cid)
        self.docker('container', 'rm', '--force', cid)
        require(not self.owned())
        remaining = self.docker('container', 'ls', '--all', '--no-trunc', '--filter', 'id=' + cid,
                                '--format', '{{.ID}}')
        require(not remaining.strip())


def probe(image):
    require(re.fullmatch('sha256:[a-f0-9]{64}', image))
    start = time.monotonic()
    work = session = None
    record = dict(imageId=image, scope='isolated-liveness-only', passed=False, phase='workspace',
                  attempts=0, httpStatus=None, exactResponse=False, dependencyReadiness=None,
                  containerCleanup=None, fixtureCleanup=None, imageCleanup='caller')
    try:
        work = private_directory()
        session = Session(work, image)
        record['phase'] = 'image'
        session.check_image()
        record.update(platform='linux/amd64', nonRootUser=True, defaultEntrypoint=True,
                      referenceCommit=REFERENCE_COMMIT)
        record['phase'] = 'limits'
        session.limits_available()
        record['phase'] = 'fixture'
        fixture(work, session.path, int(session.user))
        record['phase'] = 'isolation'
        session.create()
        session.check_settings()
        record.update(networkNone=True, publishedPorts=False, readOnlyFixture=True, baseSettingsMatched=True,
                      readOnlyRoot=True, boundedResources=True)
        record['phase'] = 'startup'
        session.docker('container', 'start', session.cid)
        session.check_process()
        record.update(pid1NonrootBefore=True, effectiveResourceLimits=True)
        record['phase'] = 'dependencies'
        record['frameworks'], record['deployed'] = session.inventory()
        record['phase'] = 'liveness'
        session.liveness(record)
        record['phase'] = 'postcheck'
        session.check_process()
        record['pid1NonrootAfter'] = True
        session.loaded_frameworks()
        record['pid1Mapped11'] = True
        record['phase'] = 'cleanup'
    except (Exception, KeyboardInterrupt):
        pass  # Retain only the allowlisted phase and verified observations.
    finally:
        if session and session.attempted:
            record['containerCleanup'] = False
            try:
                session.cleanup()
                record['containerCleanup'] = True
            except (Exception, KeyboardInterrupt):
                pass
        if work:
            record['fixtureCleanup'] = False
            try:
                shutil.rmtree(work)
                record['fixtureCleanup'] = not os.path.lexists(work)
            except (Exception, KeyboardInterrupt):
                pass
    if record['phase'] == 'cleanup' and record['fixtureCleanup'] and record['containerCleanup']:
        record.update(phase='complete', passed=True)
    record['elapsedMs'] = int((time.monotonic() - start) * 1000)
    return record


def main(args):
    if len(args) != 2 or not re.fullmatch('sha256:[a-f0-9]{64}', args[0]):
        return 2
    with open(os.open(args[1], os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600), 'w') as stream:
        receipt = probe(args[0])
        json.dump(receipt, stream, sort_keys=True, indent=2)
        stream.write('\n')
    return 0 if receipt['passed'] else 1


if __name__ == '__main__':
    def stop(*_):
        for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
            signal.signal(sig, signal.SIG_IGN)
        raise KeyboardInterrupt

    try:
        for sig in (signal.SIGTERM, signal.SIGINT, signal.SIGHUP):
            signal.signal(sig, stop)
        code = main(sys.argv[1:])
    except (Exception, KeyboardInterrupt):
        code = 2  # No exception text, command, environment, process or host diagnostic is exported.
    raise SystemExit(code)
