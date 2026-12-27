"""Offline Docker protocol fixtures. No daemon, identity service, key generation or network."""
import base64
import json
import io
import hashlib
import tarfile
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import probe


ROOT = Path(__file__).resolve().parent
IMAGE = 'sha256:' + '1' * 64
CID = '2' * 64
HEALTHY = b'HTTP/1.1 200 OK\r\nContent-Length: 7\r\n\r\nHealthy'
MARK = b'inert-unit-test-placeholder'
USER = '1654'


def deployment():
    tfm = '.NETCoreApp,Version=v11.0'
    libraries, targets, hashes = {}, {}, []
    # Public package names, selected assets and exact file digests from the protected API restore and exact public archive members.
    packages = json.loads((ROOT / 'runtime-packages.json').read_bytes())
    projects = {n + '/1.0.0': dict(member=n + '.dll', content='', dllSHA256='a' * 64) for n in probe.PROJECTS}
    for key, item in sorted((packages | projects).items()):
        libraries[key] = dict(type='package' if key in packages else 'project', sha512=item['content'])
        targets[key] = {'runtime': {item['member']: {}}}
        hashes.append(item['dllSHA256'] + '  /app/' + item['member'].split('/')[-1])
    return {'runtimeTarget': {'name': tfm}, 'targets': {tfm: targets}, 'libraries': libraries}, hashes


class LocalImage:
    """Implement just the read-only metadata, create/start/remove, and data-producing exec calls."""
    def __init__(self):
        self.live = False
        self.ceiling = ['2', True, True, True]
        self.settings = b'{"synthetic":true}'
        self.enforced = {'cpu.max': b'100000 100000', 'memory.max': b'536870912', 'pids.max': b'128'}
        self.requests = []
        self.calls = []
        self.issue = None
        self.image_keys = [b'PATH', b'APP_UID=1654', b'ASPNETCORE_HTTP_PORTS=8080', b'ASPNETCORE_URLS=http://+:8080',
                           b'DOTNET_VERSION', b'ASPNET_VERSION', b'DOTNET_SYSTEM_GLOBALIZATION_INVARIANT']
        self.replies = [(0, HEALTHY)]
        self.extra_newline = False
        self.options = dict(tfm='net11.0', frameworks=[
            dict(name='Microsoft.NETCore.App', version='11.0.0'),
            dict(name='Microsoft.AspNetCore.App', version='11.0.0')])
        self.limits = [True, {'/tmp': probe.TMPFS}, 536870912, 1_000_000_000, 128, ['ALL'], ['no-new-privileges']]
        self.image = [IMAGE, 'linux', 'amd64', USER, probe.ENTRY, None, '/app', None]
        self.deps, self.sums = deployment()
        self.frameworks = [f'{name} {version} [/usr/share/dotnet/shared/{name}]'
                           for name, version in probe.FRAMEWORKS.items()]
        self.info = [USER, *[probe.ENTRY[0], probe.ENTRY[1:]], 'none', {}, False, {}, False,
                     'none', [], 'created', 0]

    def run(self, work, command, *, stdin=None, timeout=8):
        args = command[3:]
        self.calls.append(command)
        if command[0] == '/bin/bash':
            if self.issue == 'pem':
                return 1, MARK
            if 'openssl pkey -pubout' not in command[-1]:
                raise RuntimeError
            return 0, b'-----BEGIN PUBLIC KEY-----\n' + b'A' * 392 + b'\n-----END PUBLIC KEY-----\n'
        if command[1:3] != ['--host', 'unix:///var/run/docker.sock']:
            raise RuntimeError
        if args[:2] == ['info', '--format']:
            return 0, b'\n'.join(json.dumps(v).encode() for v in self.ceiling) + b'\n'
        if args[:2] == ['cp', CID+':/app/appsettings.json'] and args[2:]==['-']:
            if not self.live or self.info[10]!='created':
                raise RuntimeError
            buf = io.BytesIO()
            with tarfile.open(mode='w', fileobj=buf) as archive:
                file=tarfile.TarInfo('appsettings.json')
                file.size=len(self.settings)
                if self.issue=='link':
                    file.type=tarfile.SYMTYPE
                archive.addfile(file,io.BytesIO(self.settings))
            return 0, buf.getvalue()
        if args[:2] == ['container', 'ls']:
            selection=args[args.index('--filter')+1]
            if not (selection.startswith('label='+probe.LABEL+'=') or selection=='id='+CID):
                raise RuntimeError
            if self.issue=='disappeared' and self.requests and selection.startswith('label='):
                return 0,b''
            if self.issue=='still-present' and selection=='id='+CID:
                return 0,CID.encode()+b'\n'
            return 0, CID.encode() + b'\n' if self.live else b''
        if args[1] == 'inspect' and '.Config.Env' in args[3]:
            return 0, b'\n'.join(self.image_keys) + (b'\n\n' if self.extra_newline else b'\n')
        if args[1] == 'inspect':
            if args[0] == 'image':
                # Empty command and volume settings are omitted by the Docker
                # image API. Direct template lookup of an absent key fails.
                for value, key in [(self.image[5], 'Cmd'), (self.image[7], 'Volumes')]:
                    if value is None and '.Config.' + key in args[3]:
                        return 1, b''
                data = self.image
            elif 'HostConfig.ReadonlyRootfs' in args[3]:
                data = self.limits
            elif 'Name' in args[3]:
                data = [CID, '/' + self.name, IMAGE if self.issue != 'foreign' else 'foreign']
            else:
                data = self.info
            return 0, b'\n'.join(json.dumps(x).encode() for x in data) + b'\n'
        if args[:2] == ['container', 'create']:
            self.name = args[args.index('--name') + 1]
            self.mount = args[args.index('--mount') + 1]
            file = work / 'fixture'
            self.work = work
            self.config = json.loads(file.read_bytes())
            self.mode = file.stat().st_mode & 0o777
            self.directory = work.stat().st_mode & 0o777
            self.acl = os.getxattr(file, 'system.posix_acl_access') if int(USER)!=os.geteuid() else None
            self.info[9] = [dict(Type='bind', Source=str(file), Destination=probe.CONFIG, RW=False)]
            self.live = True
            if self.issue == 'interrupt':
                raise KeyboardInterrupt
            return 0, b'unknown' if self.issue == 'interrupted-id' else CID.encode()
        if args[:2] == ['container', 'start']:
            self.info[10] = 'running'
            if self.issue == 'startup':
                raise RuntimeError(MARK)
            return 0, b''
        if args[:2] == ['container', 'rm']:
            if self.issue == 'removal':
                return 1, MARK
            self.live = False
            return 0, b''
        if args[:2] != ['exec', CID]:
            raise RuntimeError
        if args[2:6] == ['/bin/bash', '--noprofile', '--norc', '-c']:
            if '/proc/1/maps' in args[6]:
                return (1 if self.issue == 'mapping' else 0), b''
            if '/dev/tcp/127.0.0.1/8080' not in args[6] or len(args) != 9:
                raise RuntimeError
            self.requests.append(args[-1].encode('ascii'))
            if self.issue == 'timeout':
                return 42, b''
            return self.replies.pop(0)
        if args[2:] == ['dotnet', '--list-runtimes']:
            return 0, '\n'.join(self.frameworks).encode()
        if args[2] == '/usr/bin/cat' and args[3].startswith('/sys/fs/cgroup/'):
            return 0, self.enforced[Path(args[3]).name]+b'\n'
        if args[2:] == ['/usr/bin/cat', '/proc/1/status']:
            uid = '0' if self.issue == 'pid' or (self.issue == 'after' and self.requests) else USER
            return 0, ('Name:\tdotnet\nUid:\t' + '\t'.join([uid] * 4) + '\n').encode()
        if args[2:] == ['/usr/bin/cat', '/proc/1/cmdline']:
            return 0, ('\0'.join(probe.ENTRY) + '\0').encode()
        if args[2:] == ['/usr/bin/cat', f'/app/{probe.APP}.runtimeconfig.json']:
            return 0, json.dumps({'runtimeOptions': self.options}).encode()
        if args[2:] == ['/usr/bin/cat', f'/app/{probe.APP}.deps.json']:
            return 0, json.dumps(self.deps).encode()
        if args[2] == '/usr/bin/sha256sum':
            if self.issue == 'missing' or args[3:] != [s.split()[-1] for s in self.sums]:
                return 1, b''
            return 0, '\n'.join(self.sums).encode()
        raise RuntimeError


class Smoke(unittest.TestCase):
    def run_probe(self, fake):
        with patch.object(probe, 'SETTINGS_SHA256', hashlib.sha256(b'{"synthetic":true}').hexdigest(), create=True), \
             patch.object(probe, 'private_directory', lambda: Path(tempfile.mkdtemp(dir=ROOT))), \
             patch.object(probe, 'command', fake.run), patch.object(probe.time, 'sleep'), \
             patch('subprocess.Popen', side_effect=AssertionError('no processes')) as proc:
            receipt = probe.probe(IMAGE)
            proc.assert_not_called()
        self.assertNotIn(MARK, repr(fake.calls).encode())
        raw = json.dumps(receipt).encode()
        for entry in (MARK, CID.encode(), b'connection', b'hostname',
                      b'.invalid', b'appsettings', b'begin public', b'pid:', str(ROOT).encode()):
            self.assertNotIn(entry, raw.lower())
        if hasattr(fake, 'work'):
            self.assertFalse(fake.work.exists())
            self.assertTrue(receipt['fixtureCleanup'])
        return receipt

    def test_exact_default_start_and_custody(self):
        fake = LocalImage()
        receipt = self.run_probe(fake)
        self.assertTrue(receipt['passed'], receipt)
        self.assertFalse(fake.live)
        self.assertTrue(receipt['containerCleanup'])
        self.assertEqual(60, receipt['deployed']['packageCount'])
        self.assertEqual(6, len(receipt['deployed']['projects']))
        self.assertEqual(IMAGE, receipt['imageId'])
        self.assertTrue(receipt['pid1Mapped11'])
        self.assertTrue(receipt['readOnlyRoot'])
        self.assertTrue(receipt['boundedResources'])
        self.assertEqual(probe.FRAMEWORKS, receipt['frameworks'])
        self.assertEqual(200, receipt['httpStatus'])
        self.assertIsNone(receipt['dependencyReadiness'])
        self.assertEqual([b'GET /procurement/liveness HTTP/1.0\r\nHost: 127.0.0.1:8080\r\nConnection: close\r\n\r\n'],
                         fake.requests)
        create, = [c for c in fake.calls if 'create' in c]
        self.assertEqual(IMAGE, create[-1])
        self.assertIn('--pull=never', create)
        self.assertEqual('none', create[create.index('--network') + 1])
        self.assertEqual('none', create[create.index('--log-driver') + 1])
        self.assertFalse({'--publish', '-p', '-e', '--privileged', '--entrypoint', '--user'} & set(create))
        self.assertEqual(['HOME=/tmp', 'DOTNET_EnableDiagnostics=0'],
                         [create[i+1] for i, c in enumerate(create) if c == '--env'])
        self.assertIn('--read-only', create)
        for switch, value in (('--cpus', '1'), ('--memory', '512m'), ('--pids-limit', '128'),
                              ('--tmpfs', '/tmp:' + probe.TMPFS), ('--cap-drop', 'ALL'),
                              ('--security-opt', 'no-new-privileges')):
            self.assertEqual(value, create[create.index(switch)+1])
        self.assertEqual(f'type=bind,src={fake.work}/fixture,dst={probe.CONFIG},readonly', fake.mount)
        self.assertEqual(0o700, fake.directory)
        self.assertEqual(0o400 if int(USER)==os.geteuid() else 0o440, fake.mode)
        if int(USER)!=os.geteuid():
            self.assertEqual(44, len(fake.acl))
        self.assertFalse(fake.config['Cache']['RedisEnabled'])
        self.assertFalse(any(fake.config['Observability'].values()))
        self.assertEqual('', fake.config['OTEL_EXPORTER_OTLP_ENDPOINT'])
        self.assertEqual({'AllowedOrigins'}, set(fake.config['CORS']))
        self.assertEqual({'Issuer', 'Audience', 'PublicKey'}, set(fake.config['Jwt']))
        public = base64.b64decode(fake.config['Jwt']['PublicKey'], validate=True)
        self.assertTrue(public.startswith(b'-----BEGIN PUBLIC KEY-----\n'))
        self.assertNotIn('Services', fake.config)
        slots=fake.config['ConnectionStrings']
        self.assertEqual({'SupplierDbContext','PurchaseOrderDbContext'},set(slots))
        self.assertEqual(2,len(set(slots.values())))
        for alias,slot in slots.items():
            self.assertEqual('Host=127.0.0.1;Port=1;Database=unused_'+alias.removesuffix('DbContext').lower()+
                             ';Username=fixture;Timeout=1;Pooling=false',slot)
        self.assertEqual({'ConnectionStrings','Cache','CORS','Jwt','Observability','OTEL_EXPORTER_OTLP_ENDPOINT'},
                         set(fake.config))
        self.assertTrue(receipt['effectiveResourceLimits'])
        self.assertTrue(receipt['baseSettingsMatched'])
        self.assertEqual('3508a5a2b4b9e125fbbda07cf56db9d6a41e6502',receipt['referenceCommit'])

    def test_no_creation_without_cpu_memory_and_pid_support(self):
        for i in range(4):
            with self.subTest(field=i):
                fake=LocalImage()
                fake.ceiling[i]=False
                receipt=self.run_probe(fake)
                self.assertFalse(receipt['passed'])
                self.assertEqual('limits',receipt['phase'])
                self.assertFalse(any('create' in c for c in fake.calls))

    def test_effective_limits_must_apply_before_first_get(self):
        for option in ('cpu.max','memory.max','pids.max'):
            fake=LocalImage()
            fake.enforced[option]=b'max'
            receipt=self.run_probe(fake)
            self.assertFalse(receipt['passed'])
            self.assertFalse(fake.requests)
            self.assertTrue(receipt['containerCleanup'])

    def test_unknown_configuration_rejected_while_stopped(self):
        for reason in ('link','other'):
            fake=LocalImage()
            if reason=='other':
                fake.settings=b'{"Services":{}}'
            fake.issue=reason
            receipt=self.run_probe(fake)
            self.assertFalse(receipt['passed'])
            self.assertTrue(receipt['containerCleanup'])
            self.assertFalse(any('start' in c for c in fake.calls))

    def test_user_setting_and_image_user_must_agree(self):
        fake=LocalImage()
        fake.image[3]='1653'
        self.assertFalse(self.run_probe(fake)['passed'])

    def test_alternate_deployed_path_rejected(self):
        fake=LocalImage()
        target,=fake.deps['targets'].values()
        payload,=target['Microsoft.Bcl.Cryptography/10.0.16']['runtime'].values()
        payload['localPath']='other.dll'
        receipt=self.run_probe(fake)
        self.assertFalse(receipt['passed'])
        self.assertFalse(fake.requests)

    def test_docker_formatter_terminates_println_with_an_additional_newline(self):
        fake = LocalImage()
        fake.extra_newline = True
        self.assertTrue(self.run_probe(fake)['passed'])

    def test_resource_controls_are_checked_before_starting(self):
        for i, value in enumerate([False, {}, 0, 0, 0, [], []]):
            with self.subTest(property=i):
                fake = LocalImage()
                fake.limits[i] = value
                receipt = self.run_probe(fake)
                self.assertEqual('isolation', receipt['phase'])
                self.assertTrue(receipt['containerCleanup'])
                self.assertFalse(any('start' in c for c in fake.calls))

    def test_launch_must_load_the_target_frameworks(self):
        fake = LocalImage()
        fake.issue = 'mapping'
        receipt = self.run_probe(fake)
        self.assertTrue(receipt['exactResponse'])
        self.assertFalse(receipt['passed'])
        self.assertEqual('postcheck', receipt['phase'])
        self.assertTrue(receipt['containerCleanup'])

    def test_deployed_asset_content_and_target_identity(self):
        for event in ('dll', 'content', 'path', 'tfm', 'extra', 'rollForward'):
            with self.subTest(event=event):
                fake = LocalImage()
                key = 'Microsoft.Bcl.Cryptography/10.0.16'
                if event == 'dll':
                    i = next(i for i,v in enumerate(fake.sums) if v.endswith('/Microsoft.Bcl.Cryptography.dll'))
                    fake.sums[i] = '0' * 64 + fake.sums[i][64:]
                elif event == 'content':
                    fake.deps['libraries'][key]['sha512'] = 'different'
                elif event == 'path':
                    target, = fake.deps['targets'].values()
                    target[key]['runtime'] = {'other/path.dll': {}}
                elif event == 'tfm':
                    fake.options['tfm'] = 'net10.0'
                elif event == 'extra':
                    fake.deps['libraries']['Extra/1.0.0'] = {'type': 'package'}
                else:
                    fake.options['rollForward'] = 'Major'
                receipt = self.run_probe(fake)
                self.assertEqual('dependencies', receipt['phase'])
                self.assertFalse(fake.requests)
                self.assertTrue(receipt['containerCleanup'])

    def test_only_connect_failure_is_retryable(self):
        for rc, data in ((1, b''), (42, b'partial'), (43, b''), (0, HEALTHY+b'x'*17000)):
            with self.subTest(status=rc):
                fake = LocalImage()
                fake.replies.insert(0, (rc, data))
                receipt = self.run_probe(fake)
                self.assertFalse(receipt['passed'])
                self.assertEqual(1, receipt['attempts'])
                self.assertTrue(receipt['containerCleanup'])

    def test_refused_connection_only_then_success(self):
        fake = LocalImage()
        fake.replies.insert(0, (42, b''))
        self.assertEqual(2, self.run_probe(fake)['attempts'])
        self.assertEqual([probe.REQUEST] * 2, fake.requests)

    def test_no_redirects_cookies_or_nonexact_bodies(self):
        for raw in (b'HTTP/1.1 302 Found\r\nLocation: https://example.invalid/\r\n\r\nHealthy',
                    HEALTHY + b'\n', HEALTHY.replace(b': 7', b': 8'), b'Healthy',
                    HEALTHY.replace(b'200 OK', b'503 Unavailable'),
                    HEALTHY.replace(b'Content-Length', b'Set-Cookie: a=b\r\nContent-Length'),
                    HEALTHY.replace(b'Content-Length', b'Content-Length: 7\r\nContent-Length')):
            with self.subTest():
                fake = LocalImage()
                fake.replies = [(0, raw)]
                receipt = self.run_probe(fake)
                self.assertFalse(receipt['passed'])
                self.assertEqual([probe.REQUEST], fake.requests)
                self.assertTrue(receipt['containerCleanup'])

    def test_image_id_platform_entrypoint_user_or_working_dir_changed(self):
        for i, value in enumerate(('other', 'windows', 'arm64', '0', ['sh'], ['--help'], '/tmp', {'/v': {}})):
            fake = LocalImage()
            fake.image[i] = value
            receipt = self.run_probe(fake)
            self.assertEqual('image', receipt['phase'])
            self.assertFalse(fake.live)
            self.assertTrue(receipt['fixtureCleanup'])

    def test_image_configuration_may_not_replace_the_synthetic_fixture(self):
        for extra in [b'ASPNETCORE_ENVIRONMENT', b'DOTNET_STARTUP_HOOKS', b'Jwt__PrivateKeyPem',
                      b'ConnectionStrings__SupplierDbContext', b'ConnectionStrings__PurchaseOrderDbContext',
                      b'Services__Auth', b'Services__IAM', b'LegacyServiceAuthentication__Enabled', b'ASPNETCORE_HTTP_PORTS', b'PATH']:
            fake = LocalImage()
            fake.image_keys.append(extra)
            self.assertEqual('image', self.run_probe(fake)['phase'])
            self.assertFalse(any('create' in c for c in fake.calls))

    def test_prestart_isolation_and_default_command_drift(self):
        for key, value in [(0, '0'), (1, 'sh'), (2, ['other']), (3, 'host'), (4, {'x': []}),
                           (5, True), (6, {'x': [1]}), (7, True), (8, 'json-file'), (11, 1)]:
            fake = LocalImage()
            fake.info[key] = value
            receipt = self.run_probe(fake)
            self.assertEqual('isolation', receipt['phase'])
            self.assertFalse(any('start' in c for c in fake.calls))
            self.assertTrue(receipt['containerCleanup'])

    def test_cleanup_after_interruption_and_failure(self):
        for event in ('interrupted-id', 'interrupt', 'startup', 'pid', 'after', 'missing', 'timeout'):
            with self.subTest(event=event):
                fake = LocalImage()
                fake.issue = event
                receipt = self.run_probe(fake)
                self.assertFalse(receipt['passed'])
                self.assertTrue(receipt['containerCleanup'])
                self.assertFalse(fake.live)
                self.assertEqual({'timeout': 30, 'after': 1}.get(event, 0), len(fake.requests))

    def test_container_loss_or_residual_id_cannot_verify_cleanup(self):
        for issue in ('disappeared','still-present'):
            with self.subTest(issue=issue):
                fake=LocalImage()
                fake.issue=issue
                receipt=self.run_probe(fake)
                self.assertTrue(receipt['exactResponse'])
                self.assertFalse(receipt['passed'])
                self.assertFalse(receipt['containerCleanup'])
                if issue=='disappeared':
                    self.assertFalse(any('rm' in c for c in fake.calls))

    def test_custody_failure_or_removal_failure_cannot_pass(self):
        for event in ('foreign', 'removal'):
            fake = LocalImage()
            fake.issue = event
            receipt = self.run_probe(fake)
            self.assertFalse(receipt['passed'])
            self.assertFalse(receipt['containerCleanup'])
            self.assertTrue(fake.live)
            if event == 'foreign':
                self.assertFalse(any('rm' in c for c in fake.calls))

    def test_dependency_or_framework_mismatch(self):
        for event in ('wrong-graph', 'wrong-role', 'missing-dll', 'duplicate-runtime', 'other-runtime'):
            fake = LocalImage()
            if event == 'wrong-graph':
                fake.deps['libraries'].pop('Microsoft.Bcl.Cryptography/10.0.16')
            elif event == 'wrong-role':
                fake.deps['libraries']['Legacy.Maliev.ServiceDefaults/1.0.0']['type'] = 'package'
            elif event == 'missing-dll':
                fake.sums.pop()
            elif event == 'duplicate-runtime':
                fake.frameworks += fake.frameworks
            else:
                fake.frameworks[0] = fake.frameworks[0].replace('11.0.1', '11.0.0')
            receipt = self.run_probe(fake)
            self.assertEqual('dependencies', receipt['phase'])
            self.assertFalse(fake.requests)
            self.assertTrue(receipt['containerCleanup'])

    def test_fixture_generation_failure(self):
        fake = LocalImage()
        fake.issue = 'pem'
        receipt = self.run_probe(fake)
        self.assertFalse(receipt['passed'])
        self.assertEqual('fixture', receipt['phase'])
        self.assertTrue(receipt['fixtureCleanup'])
        self.assertFalse(fake.live)

    def test_cli_rejects_tags_and_existing_paths_without_running(self):
        with patch.object(probe, 'probe', side_effect=AssertionError):
            self.assertEqual(2, probe.main(['app:latest', 'unused']))
            with self.assertRaises(FileExistsError):
                probe.main([IMAGE, __file__])


class Transport(unittest.TestCase):
    def test_clean_environment_bounded_pipe_and_private_claim(self):
        import io
        import subprocess
        from unittest.mock import MagicMock
        process = MagicMock()
        process.__enter__.return_value = process
        process.stdin = io.BytesIO()
        process.wait.return_value = 0
        process.poll.return_value = 0
        read_fd, write_fd = os.pipe()
        with os.fdopen(read_fd, 'rb') as reader:
            process.stdout = reader
            os.write(write_fd, HEALTHY)
            os.close(write_fd)
            with patch('subprocess.Popen', return_value=process) as start:
                self.assertEqual((0, HEALTHY), probe.command(ROOT, ['unit'], stdin=probe.REQUEST))
        kw = start.call_args.kwargs
        self.assertEqual({'PATH', 'LANG', 'DOCKER_CONFIG', 'HOME'}, set(kw['env']))
        self.assertEqual(str(ROOT), kw['env']['DOCKER_CONFIG'])
        self.assertEqual(subprocess.DEVNULL, kw['stderr'])
        self.assertTrue(kw['start_new_session'])
        process.wait.assert_called_once()
        self.assertLessEqual(process.wait.call_args.kwargs['timeout'], 8)

    def test_subprocess_deadline_kills_only_the_owned_group(self):
        from unittest.mock import MagicMock
        process = MagicMock()
        process.__enter__.return_value = process
        process.poll.return_value = None
        process.pid = 12345
        with patch('subprocess.Popen', return_value=process), patch('os.killpg') as killed, \
             patch('select.select', return_value=([], [], [])):
            with self.assertRaises(ValueError):
                probe.command(ROOT, ['unit'])
        killed.assert_called_once_with(process.pid, probe.signal.SIGKILL)

    def test_receipt_exclusive_and_private_on_failure(self):
        with tempfile.TemporaryDirectory(dir=ROOT) as d:
            receipt = Path(d) / 'result.json'
            with patch.object(probe, 'probe', return_value={'passed': False, 'phase': 'image'}):
                self.assertEqual(1, probe.main([IMAGE, str(receipt)]))
                self.assertEqual(0o600, receipt.stat().st_mode & 0o777)
                self.assertEqual({'passed': False, 'phase': 'image'}, json.loads(receipt.read_bytes()))
                with self.assertRaises(FileExistsError):
                    probe.main([IMAGE, str(receipt)])

    def test_tmpfs_mount_required_before_preparation(self):
        with patch.object(Path, 'read_text', return_value=''), patch('tempfile.mkdtemp') as create:
            with self.assertRaises(ValueError):
                probe.private_directory()
            create.assert_not_called()
