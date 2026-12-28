"""Report the selected SDK after validation and verify the exact SDK path in restore assets."""
import json
from pathlib import Path
import shutil
import subprocess

EXPECTED = '11.0.101'
SERVICE = 'Legacy.Maliev.ProcurementService.Tests/Legacy.Maliev.ProcurementService.Tests.csproj'
AUTH = 'tools/ProcurementAuthProgram.Tests/Procurement.AuthProgram.Tests.csproj'


def require_focused_sdk(project):
    if project not in (SERVICE, AUTH):
        raise ValueError('Unexpected focused validation project')
    root = Path(__file__).resolve().parents[1]
    project_path = root / project
    assets = json.loads((project_path.parent / 'obj/project.assets.json').read_bytes())['project']
    if assets['restore']['projectPath'] != str(project_path) or set(assets['frameworks']) != {'net11.0'}:
        raise ValueError('Expected the focused project and its net11.0 assets')
    host = Path(shutil.which('dotnet') or '').resolve(strict=True)
    graph = host.parent / 'sdk' / EXPECTED / 'PortableRuntimeIdentifierGraph.json'
    if not graph.is_file() or assets['frameworks']['net11.0']['runtimeIdentifierGraphPath'] != str(graph):
        raise ValueError('Unexpected focused restore SDK graph')
    result = subprocess.run([str(host), '--version'], cwd=root, timeout=10,
                            capture_output=True, text=True, check=True)
    if result.stdout.strip() != EXPECTED:
        raise ValueError('Unexpected SDK selected after focused validation')
    print(f'{project} restore SDK graph {EXPECTED}, selected SDK after validation {EXPECTED}')


if __name__ == '__main__':
    require_focused_sdk(SERVICE)
