"""Exercise the Docker and checkout boundaries without starting an image."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

import image


class ImageTests(unittest.TestCase):
    def test_timeout_gives_the_child_time_to_remove_its_private_state(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            task = """import signal
from pathlib import Path
marker = Path('owned')
def stop(*_):
    raise SystemExit(1)
signal.signal(signal.SIGTERM, stop)
marker.touch()
try:
    signal.pause()
finally:
    marker.unlink()
    Path('cleanup').touch()
"""
            with self.assertRaises(subprocess.TimeoutExpired):
                image.run([sys.executable, '-I', '-B', '-c', task], {'PATH': image.SAFE_PATH}, root, timeout=1)
            self.assertFalse((root / 'owned').exists())
            self.assertTrue((root / 'cleanup').exists())

    def test_admit_only_the_local_default_docker_driver(self):
        for ending in ('\n', '\r\n'):
            image.builder(ending.join(['Name:   default', 'Driver: docker', '', 'Nodes:', 'Name: local']))
        for prefix in ('', 'Name: default\n', 'Name: a\nDriver: docker\n',
                       'Name: default\nDriver: docker-container\n',
                       'Error: offline\nName: default\nDriver: docker\n',
                       'Name: default\nDriver: docker\nName: default\n',
                       'Name: default\nDriver: docker\nDriver: docker\n'):
            with self.subTest(prefix=prefix), self.assertRaises(ValueError):
                image.builder(prefix + 'Nodes:\n')

    def test_inspected_image_must_be_a_reported_digest(self):
        config, manifest, other = ['sha256:' + str(i) * 64 for i in (1, 2, 3)]
        meta = {'containerimage.config.digest': config, 'containerimage.digest': manifest}
        result = image.binding(config, manifest, meta)
        self.assertEqual(manifest, result['id'])
        for pair in ((config, other), (other, manifest), (config, config[:-2]), (config, 'latest')):
            with self.subTest(pair=pair), self.assertRaises(ValueError):
                image.binding(*pair, meta)

    def test_registry_resolution_requires_one_matching_platform_and_both_digests(self):
        manifest = json.dumps({'config': {'digest': 'sha256:' + 'b' * 64}}).encode()
        checksum = image.digest(manifest)
        def verify(platforms, changed=False):
            index = json.dumps({'manifests': [
                {'platform': {'os': 'linux', 'architecture': architecture},
                 'digest': 'sha256:' + checksum, 'size': len(manifest)} for architecture in platforms]}).encode()
            with patch.dict(image.PINNED_IMAGES, {'sdk': ('fixture', image.digest(index), checksum)}):
                return image.resolve('sdk', lambda _, value: index if value == image.digest(index)
                                     else (b'{}' if changed else manifest))
        self.assertEqual(checksum, verify(['arm64', 'amd64'])['manifestSHA256'])
        for targets, changed in ((['arm64'], False), (['amd64'] * 2, False), (['amd64'], True)):
            with self.subTest(targets=targets, changed=changed), self.assertRaises(ValueError):
                verify(targets, changed)

    def test_resolution_of_the_original_floating_tags_must_match_the_reviewed_build(self):
        # Selected non-sensitive BuildKit records from protected job 159007967598.
        lines = [
            '#4 docker-image://docker.io/docker/dockerfile:1.7@sha256:a57df69d0ea827fb7266491f2813635de6f17269be881f696fbfdf2d83dda33e',
            '#9 resolve mcr.microsoft.com/dotnet/aspnet:11.0@sha256:7307feb1b08419ff3d001b9f0280fbc090f5ec31f8de3caddac5b460e9e284a9 done',
            '#8 resolve mcr.microsoft.com/dotnet/sdk:11.0@sha256:d50f6bd1a60bcc7a16eb0ea542e5663a7ddba5308a35f106c53e5c4465873831 done',
        ]

        def check(rows):
            return image.observed_bases(('\n'.join(rows) + '\n').encode())
        pins = check(lines)
        self.assertEqual(image.FRONTEND, pins['frontend'])
        for role in ('sdk', 'aspnet'):
            self.assertEqual(image.PINNED_IMAGES[role][1], pins[role])
        for i in range(len(lines)):
            with self.subTest(line=i):
                with self.assertRaises(ValueError):
                    check(lines[:i] + lines[i+1:])
                with self.assertRaises(ValueError):
                    check(lines + [lines[i].split('sha256:')[0] + 'sha256:' + 'f' * 64 + ' done'])
        with self.assertRaises(ValueError):
            check(['#21 3.7 ' + row for row in lines])

    def test_build_progress_stays_in_the_private_file(self):
        with tempfile.TemporaryDirectory() as tmp, tempfile.TemporaryFile(dir=tmp) as log:
            args = [sys.executable, '-I', '-B', '-c',
                    "import sys; print('process output'); print('step', file=sys.stderr)"]
            result = image.run(args, {'PATH': image.SAFE_PATH}, Path(tmp), limit=0, diagnostic=log)
            self.assertEqual(b'', result)
            log.seek(0)
            self.assertEqual(b'step\n', log.read())

    def test_cleanup_removes_only_the_tag_bound_to_the_verified_build(self):
        tag = 'maliev-procurement-local:smoke-test'
        cid = 'sha256:' + '7' * 64
        other = 'sha256:' + '8' * 64
        for saved, observed, inspect, remove, success in (
                (cid, cid, cid, True, True), (cid, '', '', False, True),
                (cid, other, other, False, False), (cid, cid, other, False, False),
                (None, other, other, False, False)):
            with self.subTest(saved=saved, observed=observed, inspect=inspect):
                calls = []
                existing = [observed]

                def docker(*args):
                    if args == ('image', 'inspect', '--format', '{{.Id}}', tag):
                        return inspect
                    self.assertEqual(('image', 'rm', '--no-prune', tag), args)
                    calls.append(args)
                    existing[0] = ''

                info = {'image': {'id': saved}} if saved else {}
                if success:
                    image.cleanup(docker, lambda: existing[0], tag, info)
                else:
                    with self.assertRaises(ValueError):
                        image.cleanup(docker, lambda: existing[0], tag, info)
                self.assertIs(info['ownedTagRemoved'], success)
                self.assertEqual(int(remove), len(calls))

    def test_only_verified_files_in_the_original_three_checkout_layout(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            env = dict(HOME=tmp, PATH=image.SAFE_PATH, GIT_CONFIG_NOSYSTEM='1', LANG='C.UTF-8')
            recipe = b'COPY .dependencies/ .dependencies/\n'
            ignore = b'**/.git\n'
            service = {image.DOCKERFILE: recipe, '.dockerignore': ignore, '.gitignore': b'.dependencies/\n'}
            defaults = {'src/A.cs': b'A\n', '.gitattributes': b'*.ps1 text eol=crlf\n', 's.ps1': b'pass\r\n'}
            contracts = {'src/A.cs': b'B\n'}
            expected = service | {'.dependencies/Legacy.Maliev.ServiceDefaults/' + p: v for p, v in defaults.items()}
            expected['.dependencies/Legacy.Maliev.CompatibilityContracts/src/A.cs'] = b'B\n'

            def fingerprint(files):
                blob = json.dumps({k: image.digest(v) for k, v in files.items()}, sort_keys=True, separators=(',', ':'))
                return image.digest(blob.encode())

            def checkout(role, files):
                repo = root / role
                repo.mkdir()
                def git(*args):
                    return subprocess.check_output(['/usr/bin/git', *args], cwd=repo, env=env)
                git('init', '-q', '-b', 'main')
                for name, data in files.items():
                    (repo / name).parent.mkdir(parents=True, exist_ok=True)
                    (repo / name).write_bytes(data)
                git('add', '.')
                git('-c', 'user.email=proof@example.invalid', '-c', 'user.name=Fixture', 'commit', '-qm', role)
                head, tree = git('rev-parse', 'HEAD', 'HEAD^{tree}').decode().splitlines()
                return head, tree, image.digest(git('ls-tree', '-rz', 'HEAD')), len(files), fingerprint(files)

            pins = {role: checkout(role, files) for role, files in
                    [('subject', service), ('defaults', defaults), ('contracts', contracts)]}
            with patch.dict(image.SOURCES, pins), patch.object(image, 'RECIPE', image.digest(recipe)), \
                    patch.object(image, 'EXCLUSIONS', image.digest(ignore)), \
                    patch.object(image, 'CONTEXT_SHA256', fingerprint(expected), create=True):
                dest = root / 'context'
                inputs, context = image.stage_context(root, dest, env)
                self.assertEqual(set(inputs), set(pins))
                self.assertEqual(context, {'checkoutSHA256': fingerprint(expected), 'files': len(expected)})
                self.assertEqual(expected, {p.relative_to(dest).as_posix(): p.read_bytes()
                                            for p in dest.rglob('*') if p.is_file()})
                with self.assertRaises(FileExistsError):
                    image.stage_context(root, dest, env)
                for path in ('subject/.dependencies/rogue', 'defaults/new.txt', 'contracts/src/untracked'):
                    extra = root / path
                    extra.parent.mkdir(exist_ok=True)
                    extra.touch()
                    with self.subTest(path=path), self.assertRaises(ValueError):
                        image.stage_context(root, root / extra.name, env)
                    extra.unlink()
                (root / 'subject/.dependencies').rmdir()
                (root / 'defaults/src/A.cs').write_bytes(b'X')
                with self.assertRaises(ValueError):
                    image.stage_context(root, root / 'replaced', env)

    def test_extra_missing_changed_and_aliased_context_entries_stop_the_build(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            path = root / 'api'
            other = root / 'other'
            for file in (path, other):
                file.write_bytes(b'source')
                file.chmod(0o644)
            table = {p.name: image.digest(p.read_bytes()) for p in (path, other)}
            expected = image.digest(json.dumps(table, sort_keys=True, separators=(',', ':')).encode())
            with patch.object(image, 'CONTEXT_SHA256', expected, create=True):
                self.assertEqual(2, image.verify_context(root)['files'])
                for action in ('empty-directory', 'file', 'missing', 'changed', 'executable', 'link', 'alias'):
                    extra = root / 'extra'
                    if action == 'empty-directory':
                        extra.mkdir()
                    if action == 'file':
                        extra.touch()
                    if action == 'changed':
                        path.write_bytes(b'wrong')
                    if action == 'executable':
                        path.chmod(0o755)
                    if action in ('link', 'alias', 'missing'):
                        path.unlink()
                    if action == 'link':
                        path.symlink_to(other)
                    if action == 'alias':
                        path.hardlink_to(other)
                    with self.subTest(action=action), self.assertRaises(ValueError):
                        image.verify_context(root)
                    if extra.exists():
                        extra.rmdir() if extra.is_dir() else extra.unlink()
                    path.unlink(missing_ok=True)
                    path.write_bytes(b'source')
                    path.chmod(0o644)

    def test_modified_index_extra_ignored_file_and_changed_checkout_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            env = dict(HOME=tmp, PATH=image.SAFE_PATH, GIT_CONFIG_NOSYSTEM='1', LANG='C.UTF-8')
            def git(*args):
                return subprocess.check_output(['/usr/bin/git', *args], cwd=root, env=env)
            git('init', '-q', '-b', 'main')
            source = root / 'source'
            source.write_bytes(b'baseline\n')
            (root / '.gitignore').write_bytes(b'bin/\n')
            git('add', '.')
            git('-c', 'user.email=proof@example.invalid', '-c', 'user.name=Fixture', 'commit', '-qm', 'baseline')
            head, tree = git('rev-parse', 'HEAD', 'HEAD^{tree}').decode().splitlines()
            roster = hashlib.sha256(git('ls-tree', '-rz', 'HEAD')).hexdigest()
            files = {p: image.digest((root / p).read_bytes()) for p in ('.gitignore', 'source')}
            checkout = image.digest(json.dumps(files, sort_keys=True, separators=(',', ':')).encode())
            with patch.dict(image.SOURCES, {'defaults': (head, tree, roster, 2, checkout)}):
                self.assertEqual(tree, image.identify(root, 'defaults', env)['tree'])
                (root / 'bin').mkdir()
                (root / 'bin/extra').write_bytes(b'x')
                with self.assertRaises(ValueError):
                    image.identify(root, 'defaults', env)
                (root / 'bin/extra').unlink()
                (root / 'bin').rmdir()
                self.assertEqual(tree, image.identify(root, 'defaults', env)['tree'])
                source.write_bytes(b'modified\n')
                with self.assertRaises(ValueError):
                    image.identify(root, 'defaults', env)
                git('update-index', '--assume-unchanged', 'source')
                with self.assertRaises(ValueError):
                    image.identify(root, 'defaults', env)
                source.write_bytes(b'baseline\n')
                with self.assertRaises(ValueError):
                    image.identify(root, 'defaults', env)
                git('update-index', '--no-assume-unchanged', 'source')
                git('update-index', '--skip-worktree', 'source')
                with self.assertRaises(ValueError):
                    image.identify(root, 'defaults', env)
                git('update-index', '--no-skip-worktree', 'source')
                source.write_bytes(b'modified\n')
                git('add', 'source')
                source.write_bytes(b'baseline\n')
                with self.assertRaises(ValueError):
                    image.identify(root, 'defaults', env)


if __name__ == '__main__':
    unittest.main()
