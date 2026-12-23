"""Audit the actual container build graph and independent complete package inventory."""
import json
from pathlib import Path
import sys

def need(condition, message):
    if not condition:
        raise ValueError(message)

def audited_project(report):
    need(report.get("version") == 1, "Expected NuGet version-1 report")
    need(not report.get("problems"), "NuGet reported diagnostics")
    projects = report.get("projects")
    need(isinstance(projects, list) and len(projects) == 1, "Require exact one audited API project")
    project = projects[0]
    need(isinstance(project, dict) and not project.get("problems"), "NuGet project reported diagnostics")
    need(str(project.get("path", "")).endswith("Legacy.Maliev.ProcurementService.Api/Legacy.Maliev.ProcurementService.Api.csproj"),
         "Require the exact Procurement API project")
    return project

def verify(assets, inventory, report):
    libraries = assets.get("libraries", {})
    versions = [name for name in libraries if name.split("/", 1)[0].casefold() == "microsoft.bcl.cryptography"]
    need(versions == ["Microsoft.Bcl.Cryptography/10.0.16"], "Container must resolve only audited Bcl.Cryptography 10.0.16")
    actual = audited_project(inventory)
    audited = audited_project(report)
    need(actual["path"] == audited["path"], "Inventory and vulnerability report project identities differ")
    frameworks = actual.get("frameworks")
    need(isinstance(frameworks, list) and len(frameworks)==1, "Require complete single-target package inventory")
    framework = frameworks[0]
    need(str(framework.get("framework")).startswith("net11.0"), "Require .NET 11 inventory")
    crypto = [package.get("resolvedVersion") for package in framework.get("transitivePackages", [])
              if str(package.get("id")).casefold() == "microsoft.bcl.cryptography"]
    need(crypto == ["10.0.16"], "Complete inventory must independently resolve patched transitive Bcl")
    # NuGet's vulnerable-only JSON intentionally omits frameworks when there
    # are no vulnerable references. The complete inventory and strict audit
    # restore are mandatory preceding independent evidence for that case.
    findings = audited.get("frameworks", [])
    need(isinstance(findings, list), "Malformed vulnerability framework report")
    problems = []
    for entry in findings:
        for key in ("topLevelPackages", "transitivePackages"):
            for package in entry.get(key, []):
                for vulnerability in package.get("vulnerabilities", []):
                    problems.append((package.get("id"), vulnerability.get("advisoryUrl")))
    need(not problems, "Container dependency vulnerability audit is not clean: " + repr(problems))
    print(json.dumps({"auditedResolvedPackage":"Microsoft.Bcl.Cryptography/10.0.16",
                      "advisory":"GHSA-jhxf-6qff-p2jg",
                      "vulnerabilityCount":len(problems),"published":False},sort_keys=True))

if __name__ == "__main__":
    verify(*(json.loads(Path(path).read_text()) for path in sys.argv[1:]))
