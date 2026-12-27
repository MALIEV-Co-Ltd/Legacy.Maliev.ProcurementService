# Procurement .NET 11 image verification

The [protected image job](https://github.com/MALIEV-Co-Ltd/Legacy.Maliev.ProcurementService/actions/runs/51455669514/job/159007967598) checked installed runtimes by replacing the command and audited the SDK stage. It left the API's own startup unobserved. This separate diagnostic checks the original image entry point and one anonymous liveness response. The existing tests, audits and release gates continue to apply.

## Source and package identity

| Input | Exact revision | Tracked files |
| --- | --- | ---: |
| Procurement | `3508a5a2b4b9e125fbbda07cf56db9d6a41e6502` | 374 |
| ServiceDefaults | `2ae77236d9c61dbe25b77693e5fd46e9c1867b65` | 164 |
| CompatibilityContracts | `78e48ffc4ee000df0510cba5e7c7a3c4c4d539d7` | 19 |

The caller verifies three clean checkouts against their commits, trees, Git indexes, file bytes and expected PowerShell CRLF conversions. It copies the verified files into a private build directory. The peers occupy `.dependencies/Legacy.Maliev.ServiceDefaults` and `.dependencies/Legacy.Maliev.CompatibilityContracts` as required by the [original Dockerfile](../../Legacy.Maliev.ProcurementService.Api/Dockerfile). Git metadata and the diagnostic are excluded. Tracked archives stay opaque. The caller checks the combined 557-file inventory, original recipe and [.dockerignore](../../.dockerignore) and verifies the inputs again before startup.

The original job resolved SDK 11.0.101 and runtime 11.0.1. The check binds the observed BuildKit frontend, the Microsoft image indexes and their Linux AMD64 manifests. A changed floating tag stops the comparison. The local tag must resolve to an image identity from the same build.

[runtime-packages.json](runtime-packages.json) records 60 runtime package versions, asset paths, NuGet content hashes and DLL SHA-256 values from the exact Procurement restore and the matching public package archives. The probe checks the deployed graph and package DLLs and records all six project assembly hashes. The EF Core analyzer is compile-only.

## Offline controls

Run both commands from this directory with Git and Python 3.11 or newer on Linux with POSIX ACL support. These tests use a local Git fixture and simulated Docker responses. They require no daemon, SDK, network or running service.

```sh
python3 -B -W error -m unittest discover
python3 -B -O -W error -m unittest discover
```

## Isolated diagnostic

Keep this branch off main. A draft targeting `codex/procurement-net11-boot-review-20261227` is passive. The [workflow](../../.github/workflows/procurement-net11-isolated-image-proof.yml) accepts only the opening of a same-repository draft from `codex/procurement-net11-boot-evidence-20261227` to `codex/procurement-net11-boot-input-20261227` at the protected source above. Compare the exact reviewed head, workflow and provider checks before opening that draft. Reopening, synchronization and dispatch cannot activate the workflow. A repeat attempt stops at the scope check.

A disposable Ubuntu runner uses a local builder and public images and NuGet packages. It publishes no image. The default user 1654 and original command run with a read-only root, 16 MiB temporary filesystem, one CPU, 512 MiB memory, 128 tasks, no external network, no published ports and no added capabilities. The read-only fixture supplies only a one-use public verification key, inert local settings and separate unused loopback addresses for Supplier and PurchaseOrder databases. Redis and telemetry are disabled.

The sole application request is an anonymous loopback GET of `/procurement/liveness`. Require HTTP 200 and the exact body `Healthy`. Check the configured and effective limits, PID 1 identity, installed and loaded .NET and ASP.NET Core 11.0.1, settings and package evidence. Readiness, authenticated operations, business data and deployment remain outside this check.

Compare `diagnostic.txt`, `build.json` and `probe.json` with the first run, job, exact tree and reviewed workflow. Require matching image IDs and probe digest, successful cleanup of the owned container, fixture and tag, and successful completion of the job. Treat missing receipts and cleanup failures as inconclusive. Runner disposal covers build cache and hard interruption. No layer, application log, setting, verification fixture or raw build output belongs in the artifact.
