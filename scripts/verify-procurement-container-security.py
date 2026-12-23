"""Audit the actual native container build graph; reject absent/incomplete reports."""
import json
from pathlib import Path
import sys

def need(condition, message):
    if not condition:
        raise ValueError(message)

def verify(assets, report):
    libraries = assets.get("libraries", {})
    versions = [name for name in libraries if name.split("/", 1)[0].casefold() == "microsoft.bcl.cryptography"]
    need(versions == ["Microsoft.Bcl.Cryptography/10.0.16"], "Container must resolve only audited Bcl.Cryptography 10.0.16")
    need(report.get("version") == 1, "Expected NuGet version-1 vulnerability report")
    problems = []
    projects = report.get("projects")
    need(isinstance(projects, list) and len(projects) == 1, "Require exact one audited API project")
    frameworks = projects[0].get("frameworks")
    need(isinstance(frameworks, list) and frameworks, "Require actual audited target framework")
    need(any(str(x.get("framework")).startswith("net11.0") for x in frameworks), "Require .NET 11 audit")
    for framework in frameworks:
        for key in ("topLevelPackages", "transitivePackages"):
            for package in framework.get(key, []):
                for vulnerability in package.get("vulnerabilities", []):
                    problems.append((package.get("id"), vulnerability.get("advisoryUrl")))
    need(not problems, "Container dependency vulnerability audit is not clean: " + repr(problems))
    print(json.dumps({"auditedResolvedPackage":"Microsoft.Bcl.Cryptography/10.0.16",
                      "advisory":"GHSA-jhxf-6qff-p2jg",
                      "vulnerabilityCount":len(problems),"published":False},sort_keys=True))

if __name__ == "__main__":
    verify(*(json.loads(Path(path).read_text()) for path in sys.argv[1:]))
