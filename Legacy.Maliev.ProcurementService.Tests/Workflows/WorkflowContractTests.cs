using System.Text.RegularExpressions;

using YamlDotNet.Core;
using YamlDotNet.RepresentationModel;

namespace Legacy.Maliev.ProcurementService.Tests.Workflows;

public sealed class WorkflowContractTests
{
    private const string ReviewedProducerVersion = "b27fbef06a3aa58c1f4fc0e75d7c70b32be76266";
    private const string HistoricalProcurementVersion = "c40fd246c17b738879c9345c6bcca44d96faf025";
    private const string PreviousProcurementVersion = "99049bab2c100ffdf6606bf11a2f50980c0cf3cf";
    private const string PreviousSupplierIdentityProcurementVersion = "f7f6930a84278c50f878898169123fe7641211ac";
    private const string PreviousMetadataIdentityProcurementVersion = "56a6b8d8576b71cfd8e76216118684839c8ea102";
    private const string PreviousHeaderDraftVersion = "9e8f243f9813b7b2b232fe2525a2fba819a6c97c";
    private const string PreviousHeaderContactVersion = "4f655c9394c20e5968d8bf6f1d77fdba3f77c7f4";
    private const string PreviousSupplierAuditVersion = "d159befd91d7bed196d045366870b5bb60c21725";
    private const string PreviousMetadataAuditVersion = "22e307d936993c2976d8f64819d37c5035b4b1de";
    private const string PreviousCountryVersion = "d997f2a527a478110ac3bd96c915f4d0f6ab734a";
    private const string CurrentProcurementVersion = "e45300a59be9804775761bd3ba7826406da534d8";
    private static readonly string Workflow = File.ReadAllText(FindRepositoryFile(".github", "workflows", "_build-and-test.yml"));
    private static readonly string ApiProject = File.ReadAllText(
        FindRepositoryFile("Legacy.Maliev.ProcurementService.Api", "Legacy.Maliev.ProcurementService.Api.csproj"));
    private static readonly string DataProject = File.ReadAllText(
        FindRepositoryFile("Legacy.Maliev.ProcurementService.Data", "Legacy.Maliev.ProcurementService.Data.csproj"));

    private static void BuildAndTest_RejectsPreviousUploadArtifactPins()
    {
        foreach (var previousPin in new[] { "ea165f8d65b6e75b540449e92b4886f43607fa02", "043fb46d1a93c77aae656e7c1c64a875d1fc6a0a" })
        {
            var previous = Workflow.Replace("actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9", "actions/upload-artifact@" + previousPin, StringComparison.Ordinal);
            Assert.NotEqual(Workflow, previous);
            Assert.Throws<InvalidOperationException>(() => WorkflowContractValidator.Validate(previous));
        }
    }

    [Fact]
    public void BuildAndTest_SatisfiesStructuralContract()
    {
        BuildAndTest_RejectsPreviousUploadArtifactPins();
        WorkflowContractValidator.Validate(Workflow);
        foreach (var (original, replacement) in new[]
        {
            ("name: Report redacted secret-scan locations after failure", "name: Omitted secret-scan diagnostic"),
            ("if: failure()", "if: always()"),
            ("--redact=100", "--redact=0"),
            ("stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60", "stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=60"),
            ("--no-restore -warnaserror", "--no-restore"),
            ("-p:UseLocalMalievDependencies=true", "-p:UseLocalMalievDependencies=false"),
            ("export GITHUB_ACTIONS=false", "export GITHUB_ACTIONS=true"),
            ("name: Set up SDK for mandatory focused workflow checks", "name: Omitted mandatory SDK"),
            ("name: Build before mandatory focused workflow checks", "name: Execute mandatory focused workflow checks"),
            ("name: Execute mandatory focused workflow checks", "name: Execute mandatory focused workflow checks\n        if: false"),
            ("FullyQualifiedName~ActualAuthProgramJoin|FullyQualifiedName~ReviewedImagePreload|FullyQualifiedName=Legacy.Maliev.ProcurementService.Tests.Workflows.WorkflowContractTests.BuildAndTest_SatisfiesStructuralContract", "FullyQualifiedName~ReviewedImagePreload"),
            ("path: focused-workflow-results", "path: runner-results"),
            ("name: Require every focused workflow execution\n        if: always()", "name: Require every focused workflow execution\n        if: success()"),
            ("name: Preserve focused workflow evidence\n        if: always()", "name: Preserve focused workflow evidence\n        if: success()"),
            ("name: Build before mandatory focused workflow checks", "name: Build before mandatory focused workflow checks\n        continue-on-error: true"),
        })
            AssertMutationRejected(original, replacement);

        for (var index = 8; index <= 14; index++)
        {
            var proofIndex = index;
            AssertHeaderMutationRejected(steps => steps.Children.RemoveAt(proofIndex));
            AssertHeaderMutationRejected(steps =>
            {
                var moved = steps.Children[proofIndex];
                steps.Children.RemoveAt(proofIndex);
                steps.Children.Insert(15, moved);
            });
            foreach (var key in new[] { "if", "continue-on-error", "env" })
                AssertHeaderMutationRejected(steps =>
                {
                    var step = (YamlMappingNode)steps.Children[proofIndex];
                    step.Children[new YamlScalarNode(key)] = new YamlScalarNode("false");
                });
            var yaml = new YamlStream();
            yaml.Load(new StringReader(Workflow));
            var jobs = (YamlMappingNode)ReadNode((YamlMappingNode)yaml.Documents.Single().RootNode, "jobs");
            var originalSteps = (YamlSequenceNode)ReadNode((YamlMappingNode)ReadNode(jobs, "validate"), "steps");
            var original = (YamlMappingNode)originalSteps.Children[proofIndex];
            foreach (var entry in original.Children)
            {
                var outerKey = ((YamlScalarNode)entry.Key).Value!;
                if (entry.Value is YamlMappingNode nested)
                {
                    foreach (var nestedEntry in nested.Children)
                    {
                        var innerKey = ((YamlScalarNode)nestedEntry.Key).Value!;
                        AssertHeaderMutationRejected(steps =>
                        {
                            var step = (YamlMappingNode)steps.Children[proofIndex];
                            var values = (YamlMappingNode)ReadNode(step, outerKey);
                            var value = (YamlScalarNode)ReadNode(values, innerKey);
                            value.Value += " drift";
                        });
                    }
                }
                else
                    AssertHeaderMutationRejected(steps =>
                    {
                        var step = (YamlMappingNode)steps.Children[proofIndex];
                        var value = (YamlScalarNode)ReadNode(step, outerKey);
                        value.Value += " drift";
                    });
            }
        }
    }

    [Theory]
    [InlineData(false)]
    [InlineData(true)]
    public void ReviewedImagePreload_PreservesValidationAndSeparateEvidence(bool auth)
    {
        var source = ReadReviewedPreload(auth);
        ValidateReviewedPreload(source, auth);
        var currentPin = source.Replace("actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02", "actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9", StringComparison.Ordinal);
        Assert.NotEqual(source, currentPin);
        Assert.Throws<InvalidOperationException>(() => ValidateReviewedPreload(currentPin, auth));
    }

    [Theory]
    [InlineData(false, "timeout-minutes: 5", "timeout-minutes: 6")]
    [InlineData(true, "timeout-minutes: 5", "timeout-minutes: 6")]
    [InlineData(false, "timeout-minutes: 2", "timeout-minutes: 3")]
    [InlineData(true, "timeout-minutes: 2", "timeout-minutes: 3")]
    [InlineData(false, "python3 -B -O scripts/ci-postgres-preload/test_preload_official_postgres.py", "python3 -B scripts/ci-postgres-preload/test_preload_official_postgres.py")]
    [InlineData(true, "python3 -B -O scripts/ci-postgres-preload/test_preload_official_postgres.py", "python3 -B scripts/ci-postgres-preload/test_preload_official_postgres.py")]
    [InlineData(false, "preload_official_postgres.py cleanup", "preload_official_postgres.py cleanup --all")]
    [InlineData(true, "preload_official_postgres.py cleanup", "preload_official_postgres.py cleanup --all")]
    [InlineData(false, "name: Release owned image preload tags\n        if: always()", "name: Release owned image preload tags\n        if: success()")]
    [InlineData(true, "name: Release owned image preload tags\n        if: always()", "name: Release owned image preload tags\n        if: success()")]
    [InlineData(false, "name: Preserve image custody evidence\n        if: always()", "name: Preserve image custody evidence\n        if: success()")]
    [InlineData(true, "name: Preserve image custody evidence\n        if: always()", "name: Preserve image custody evidence\n        if: success()")]
    [InlineData(false, "${{ runner.temp }}/procurement-postgres-preload.json", "${{ runner.temp }}/foreign.json")]
    [InlineData(true, "${{ runner.temp }}/procurement-postgres-preload.json", "${{ runner.temp }}/foreign.json")]
    [InlineData(false, "retention-days: 7", "retention-days: 30")]
    [InlineData(true, "retention-days: 7", "retention-days: 30")]
    [InlineData(false, "timeout-minutes: 5\n        run:", "timeout-minutes: 5\n        env:\n          GITHUB_ACTIONS: 'false'\n        run:")]
    [InlineData(true, "timeout-minutes: 5\n        run:", "timeout-minutes: 5\n        env:\n          GITHUB_ACTIONS: 'false'\n        run:")]
    public void ReviewedImagePreload_RejectsControlCleanupAndCustodyDrift(bool auth, string original, string replacement)
    {
        var source = ReadReviewedPreload(auth);
        Assert.Contains(original, source, StringComparison.Ordinal);
        Assert.Throws<InvalidOperationException>(() => ValidateReviewedPreload(source.Replace(original, replacement, StringComparison.Ordinal), auth));
    }

    private static string ReadReviewedPreload(bool auth) => File.ReadAllText(FindRepositoryFile(
        "Legacy.Maliev.ProcurementService.Tests", "Workflows", "Fixtures", auth ? "reviewed-preload-auth.yml" : "reviewed-preload-build.yml"));

    private static void ValidateReviewedPreload(string source, bool auth)
    {
        if (auth) ValidateAuthProgramJoin(source, historicalFixture: true);
        else WorkflowContractValidator.Validate(source, historicalFixture: true);
    }

    [Fact]
    public void DependabotConfiguration_ScansOnlyIndependentlyResolvableProjectDirectories()
    {
        var source = File.ReadAllText(FindRepositoryFile(".github", "dependabot.yml"));
        var yaml = new YamlStream();
        yaml.Load(new StringReader(source));

        var root = Assert.IsType<YamlMappingNode>(Assert.Single(yaml.Documents).RootNode);
        var updates = Assert.IsType<YamlSequenceNode>(ReadNode(root, "updates"));
        var nuget = updates.Children
            .Select(Assert.IsType<YamlMappingNode>)
            .Single(update => ReadScalar(update, "package-ecosystem") == "nuget");
        var directories = Assert.IsType<YamlSequenceNode>(ReadNode(nuget, "directories"));

        Assert.Equal(
            [
                "/Legacy.Maliev.ProcurementService.Application",
                "/Legacy.Maliev.ProcurementService.Data",
                "/Legacy.Maliev.ProcurementService.Domain",
            ],
            directories.Children.Select(Assert.IsType<YamlScalarNode>).Select(node => node.Value));
        Assert.False(nuget.Children.ContainsKey(new YamlScalarNode("directory")));
        Assert.False(nuget.Children.ContainsKey(new YamlScalarNode("exclude-paths")));
    }

    [Fact]
    public void DependabotConfiguration_AllowsCoordinatedEfUpdatesAndDefersSharedRuntimePackages()
    {
        var source = File.ReadAllText(FindRepositoryFile(".github", "dependabot.yml"));
        var yaml = new YamlStream();
        yaml.Load(new StringReader(source));

        var root = Assert.IsType<YamlMappingNode>(Assert.Single(yaml.Documents).RootNode);
        var updates = Assert.IsType<YamlSequenceNode>(ReadNode(root, "updates"));
        var nuget = updates.Children
            .Select(Assert.IsType<YamlMappingNode>)
            .Single(update => ReadScalar(update, "package-ecosystem") == "nuget");
        var ignored = Assert.IsType<YamlSequenceNode>(ReadNode(nuget, "ignore"));
        var rules = ignored.Children.Select(Assert.IsType<YamlMappingNode>).ToArray();

        Assert.Equal(
            [
                "Legacy.Maliev.ServiceDefaults",
                "Legacy.Maliev.CompatibilityContracts",
            ],
            rules.Select(rule => ReadScalar(rule, "dependency-name")));
    }

    [Fact]
    public void BuildAndTest_RejectsSharedActionMainWithPinnedShaComment()
    {
        AssertMutationRejected(
            "MALIEV-Co-Ltd/Legacy.Maliev.Workflows/actions/dotnet-validate@e3a6093324a24968876782153286f52db8b29fd8",
            "MALIEV-Co-Ltd/Legacy.Maliev.Workflows/actions/dotnet-validate@main # e3a6093324a24968876782153286f52db8b29fd8");
    }

    [Fact]
    public void BuildAndTest_RejectsCommentedDependencySha()
    {
        AssertMutationRejected(
            "ref: 2ae77236d9c61dbe25b77693e5fd46e9c1867b65",
            "ref: main # 2ae77236d9c61dbe25b77693e5fd46e9c1867b65");
    }

    [Fact]
    public void BuildAndTest_RejectsMissingOwnedCoverageGate()
    {
        AssertMutationRejected(
            "      - name: Gate owned production coverage\n        run: python3 scripts/verify-runner-coverage.py runner-results\n",
            string.Empty);
    }

    [Fact]
    public void BuildAndTest_RejectsEvidenceThatDoesNotSurviveFailure()
    {
        AssertMutationRejected("        if: always()", "        if: success()");
    }

    [Fact]
    public void ApiProject_UsesOnlyLegacyServiceDefaults()
    {
        Assert.Contains("Legacy.Maliev.ServiceDefaults", ApiProject, StringComparison.Ordinal);
        Assert.DoesNotContain("Maliev.Aspire\\Maliev.Aspire.ServiceDefaults", ApiProject, StringComparison.Ordinal);
        Assert.DoesNotContain("Include=\"Maliev.Aspire.ServiceDefaults\"", ApiProject, StringComparison.Ordinal);
    }

    [Fact]
    public void EfDesignDependency_IsOwnedByDataProjectOnly()
    {
        Assert.DoesNotContain("Microsoft.EntityFrameworkCore.Design", ApiProject, StringComparison.Ordinal);
        Assert.Contains("Microsoft.EntityFrameworkCore.Design", DataProject, StringComparison.Ordinal);
    }

    [Fact]
    public void BuildAndTest_RejectsJobPermissionEscalation()
    {
        AssertMutationRejected(
            "  validate:\n    name: validate",
            "  validate:\n    permissions:\n      contents: write\n    name: validate");
    }

    [Fact]
    public void BuildAndTest_RejectsSecretReferenceAnywhere()
    {
        var mutated = $"{Workflow}\n# ${{{{ secrets.X }}}}\n";

        Assert.Throws<InvalidOperationException>(() => WorkflowContractValidator.Validate(mutated));
    }

    [Theory]
    [InlineData("${{secrets.X}}")]
    [InlineData("${{ secrets['X'] }}")]
    public void BuildAndTest_RejectsSecretExpressionInJobEnvironment(string expression)
    {
        AssertMutationRejected(
            "    env:\n      MalievWorkspaceRoot: ${{ github.workspace }}/.dependencies",
            $"    env:\n      MalievWorkspaceRoot: ${{{{ github.workspace }}}}/.dependencies\n      REVIEW_TOKEN: {expression}");
    }

    [Fact]
    public void BuildAndTest_RejectsWhitespaceObfuscatedRestoreCommand()
    {
        AssertMutationRejected(
            "          solution: Legacy.Maliev.ProcurementService.slnx",
            "          solution: Legacy.Maliev.ProcurementService.slnx\n      - run: dotnet  restore Legacy.Maliev.ProcurementService.slnx");
    }

    [Fact]
    public void BuildAndTest_RejectsMissingLocalDependencyOptIn()
    {
        AssertMutationRejected(
            "          use-local-maliev-dependencies: 'true'\n",
            string.Empty);
    }

    [Fact]
    public void BuildAndTest_RejectsReservedGitHubActionsOverride()
    {
        AssertMutationRejected(
            "          use-local-maliev-dependencies: 'true'\n",
            "          use-local-maliev-dependencies: 'true'\n        env:\n          GITHUB_ACTIONS: 'false'\n");
    }

    [Fact]
    public void ActualAuthProgramJoin_RequiresImmutableProducersAndAlwaysRetainedEvidence()
    {
        Assert.NotEqual(PreviousSupplierIdentityProcurementVersion, CurrentProcurementVersion);
        Assert.NotEqual(PreviousMetadataIdentityProcurementVersion, CurrentProcurementVersion);
        Assert.NotEqual(PreviousHeaderDraftVersion, CurrentProcurementVersion);
        Assert.NotEqual(PreviousHeaderContactVersion, CurrentProcurementVersion);
        Assert.NotEqual(PreviousSupplierAuditVersion, CurrentProcurementVersion);
        Assert.NotEqual(PreviousMetadataAuditVersion, CurrentProcurementVersion);
        Assert.NotEqual(PreviousCountryVersion, CurrentProcurementVersion);
        var source = File.ReadAllText(FindRepositoryFile(".github", "workflows", "procurement-auth-program-validation.yml"));
        ValidateAuthProgramJoin(source);
        Assert.Throws<InvalidOperationException>(() => ValidateAuthProgramJoin(
            source.Replace(CurrentProcurementVersion, PreviousMetadataIdentityProcurementVersion, StringComparison.Ordinal)));
        Assert.Throws<InvalidOperationException>(() => ValidateAuthProgramJoin(
            source.Replace(CurrentProcurementVersion, PreviousHeaderDraftVersion, StringComparison.Ordinal)));
        Assert.Throws<InvalidOperationException>(() => ValidateAuthProgramJoin(
            source.Replace(CurrentProcurementVersion, PreviousHeaderContactVersion, StringComparison.Ordinal)));
        Assert.Throws<InvalidOperationException>(() => ValidateAuthProgramJoin(
            source.Replace(CurrentProcurementVersion, PreviousSupplierAuditVersion, StringComparison.Ordinal)));
        Assert.Throws<InvalidOperationException>(() => ValidateAuthProgramJoin(
            source.Replace(CurrentProcurementVersion, PreviousMetadataAuditVersion, StringComparison.Ordinal)));
        Assert.Throws<InvalidOperationException>(() => ValidateAuthProgramJoin(
            source.Replace(CurrentProcurementVersion, PreviousCountryVersion, StringComparison.Ordinal)));
    }

    [Theory]
    [InlineData("b27fbef06a3aa58c1f4fc0e75d7c70b32be76266", "main")]
    [InlineData("ecb05cbbd68717e415f69df2ac488c1d323b1da3", "7edcd961024868513fd5f373cab3dcb261197f77")]
    [InlineData("c40fd246c17b738879c9345c6bcca44d96faf025", "main")]
    [InlineData("99049bab2c100ffdf6606bf11a2f50980c0cf3cf", "main")]
    [InlineData("if: always()", "if: failure()")]
    [InlineData("python3 -B scripts/verify-procurement-auth-program.py results auth-program-results", "python3 -c 'print(0)'")]
    public void ActualAuthProgramJoin_RejectsMutableProducerOrMissingAcceptanceGate(string original, string replacement)
    {
        var historical = original == HistoricalProcurementVersion;
        var source = historical ? ReadReviewedPreload(auth: true)
            : File.ReadAllText(FindRepositoryFile(".github", "workflows", "procurement-auth-program-validation.yml"));
        var activePin = original == PreviousProcurementVersion ? CurrentProcurementVersion : original;
        Assert.Contains(activePin, source, StringComparison.Ordinal);
        Assert.Throws<InvalidOperationException>(() => ValidateAuthProgramJoin(source.Replace(activePin, replacement, StringComparison.Ordinal), historicalFixture: historical));
    }

    private static void ValidateAuthProgramJoin(string source, bool historicalFixture = false)
    {
        var yaml = new YamlStream();
        yaml.Load(new StringReader(source));
        var root = (YamlMappingNode)yaml.Documents.Single().RootNode;
        var job = (YamlMappingNode)ReadNode((YamlMappingNode)ReadNode(root, "jobs"), "auth-program");
        var steps = ((YamlSequenceNode)ReadNode(job, "steps")).Children.Cast<YamlMappingNode>().ToArray();
        var auditedDefaults = !historicalFixture && steps.Length == 13
            && steps[5].Children.TryGetValue(new YamlScalarNode("name"), out var auditedStepName)
            && auditedStepName is YamlScalarNode { Value: "Check out only the audited dependency successor" };
        if (auditedDefaults)
        {
            if (ReadScalar(job, "timeout-minutes") != "30")
                throw new InvalidOperationException("Audited Auth join must retain the bounded deadline.");
            ValidateAuditedAuthDefaultsOverlay(steps[5], steps[8], steps[9]);
        }
        else if (steps.Length == 13)
        {
            if (ReadScalar(job, "timeout-minutes") != "30")
                throw new InvalidOperationException("Image preload must retain the bounded job deadline.");
            WorkflowContractValidator.ValidateImagePreloadGroup(steps[7], steps[11], steps[12], historicalFixture);
        }
        else if (steps.Length != 10)
        {
            throw new InvalidOperationException("Auth join must contain only its original steps or the reviewed image preload group.");
        }
        var expected = new (string Repository, string Commit)[]
        {
            ("MALIEV-Co-Ltd/Legacy.Maliev.AuthService", ReviewedProducerVersion),
            ("MALIEV-Co-Ltd/Legacy.Maliev.ServiceDefaults", "ecb05cbbd68717e415f69df2ac488c1d323b1da3"),
            ("MALIEV-Co-Ltd/Legacy.Maliev.CompatibilityContracts", "78e48ffc4ee000df0510cba5e7c7a3c4c4d539d7"),
            ("MALIEV-Co-Ltd/Legacy.Maliev.ProcurementService", historicalFixture ? HistoricalProcurementVersion : CurrentProcurementVersion),
        }.ToDictionary(entry => entry.Repository, entry => entry.Commit);
        var checkouts = steps.Where(step => (!auditedDefaults || !ReferenceEquals(step, steps[5]))
            && step.Children.TryGetValue(new YamlScalarNode("with"), out var node)
            && node is YamlMappingNode settings && settings.Children.ContainsKey(new YamlScalarNode("repository"))).ToArray();
        if (checkouts.Length != expected.Count) throw new InvalidOperationException("Require exactly the four reviewed producer checkouts.");
        foreach (var checkout in checkouts)
        {
            var settings = (YamlMappingNode)ReadNode(checkout, "with");
            if (!expected.TryGetValue(ReadScalar(settings, "repository"), out var pin) || ReadScalar(settings, "ref") != pin
                || ReadScalar(settings, "persist-credentials") != "false")
                throw new InvalidOperationException("Producer checkout must retain its reviewed hard pin without credentials.");
        }
        var results = steps.Single(step => step.Children.TryGetValue(new YamlScalarNode("run"), out var run)
            && ((YamlScalarNode)run).Value == "python3 -B scripts/verify-procurement-auth-program.py results auth-program-results");
        var artifactReference = historicalFixture
            ? "actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"
            : "actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9";
        var artifact = steps.Single(step => step.Children.TryGetValue(new YamlScalarNode("uses"), out var uses)
            && ((YamlScalarNode)uses).Value == artifactReference
            && step.Children.TryGetValue(new YamlScalarNode("with"), out var settings)
            && settings is YamlMappingNode inputs
            && inputs.Children.TryGetValue(new YamlScalarNode("path"), out var path)
            && path is YamlScalarNode { Value: "auth-program-results" });
        if (ReadScalar(results, "if") != "always()" || ReadScalar(artifact, "if") != "always()"
            || ReadScalar((YamlMappingNode)ReadNode(artifact, "with"), "path") != "auth-program-results")
            throw new InvalidOperationException("Joined executions and failure evidence must always be checked/retained.");
    }


    private static void ValidateAuditedAuthDefaultsOverlay(YamlMappingNode checkout, YamlMappingNode swap, YamlMappingNode patch)
    {
        RequireExactKeys(checkout, "name", "uses", "with");
        RequireValue(checkout, "uses", "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1");
        var settings = (YamlMappingNode)ReadNode(checkout, "with");
        RequireExactKeys(settings, "repository", "ref", "fetch-depth", "path", "persist-credentials");
        RequireValue(settings, "repository", "MALIEV-Co-Ltd/Legacy.Maliev.ServiceDefaults");
        RequireValue(settings, "ref", "2ae77236d9c61dbe25b77693e5fd46e9c1867b65");
        RequireValue(settings, "fetch-depth", "2");
        RequireValue(settings, "path", ".joined-audited-defaults");
        RequireValue(settings, "persist-credentials", "false");
        VerifyReviewedRun(swap, "Substitute exactly the audited package-only checkout for validation", "1351E5181663145C3BB037464871CF832A7B2EBDB7F8E144CAE25DD9EB5E9C1A");
        VerifyReviewedRun(patch, "Apply the exact reviewed Auth Infrastructure package overlay", "981473443EB5EA90A109FDD8B7D13F5C6325283BA753B375A9FCC5094AA97C24");

        static void RequireExactKeys(YamlMappingNode node, params string[] keys)
        {
            if (node.Children.Count != keys.Length || keys.Any(key => !node.Children.ContainsKey(new YamlScalarNode(key))))
                throw new InvalidOperationException("Audited Auth steps must retain only reviewed properties.");
        }

        static void RequireValue(YamlMappingNode node, string key, string expected)
        {
            if (!node.Children.TryGetValue(new YamlScalarNode(key), out var actual)
                || actual is not YamlScalarNode scalar || scalar.Value != expected)
                throw new InvalidOperationException($"Audited Auth step changed '{key}'.");
        }

        static void VerifyReviewedRun(YamlMappingNode node, string name, string expectedHash)
        {
            RequireExactKeys(node, "name", "run");
            RequireValue(node, "name", name);
            var command = ReadScalar(node, "run").Replace("\r\n", "\n", StringComparison.Ordinal).TrimEnd('\n');
            var hash = Convert.ToHexString(System.Security.Cryptography.SHA256.HashData(System.Text.Encoding.UTF8.GetBytes(command)));
            if (hash != expectedHash)
                throw new InvalidOperationException("Audited Auth commands differ from the reviewed exact input.");
        }
    }

    [Theory]
    [InlineData("ref: 2ae77236d9c61dbe25b77693e5fd46e9c1867b65", "ref: main")]
    [InlineData("path: .joined-audited-defaults", "path: .joined-audited-defaults\n          token: unreviewed")]
    [InlineData("mkdir -p auth-program-results", "mkdir -p different-results")]
    [InlineData("exact one-package Infrastructure delta", "unreviewed overlay")]
    public void ActualAuthProgramJoin_RejectsUnreviewedAuditedOverlayChanges(string original, string replacement)
    {
        var source = File.ReadAllText(FindRepositoryFile(".github", "workflows", "procurement-auth-program-validation.yml"));
        Assert.Contains(original, source, StringComparison.Ordinal);
        Assert.Throws<InvalidOperationException>(() => ValidateAuthProgramJoin(source.Replace(original, replacement, StringComparison.Ordinal)));
    }

    private static void AssertHeaderMutationRejected(Action<YamlSequenceNode> mutation)
    {
        var yaml = new YamlStream();
        yaml.Load(new StringReader(Workflow));
        var jobs = (YamlMappingNode)ReadNode((YamlMappingNode)yaml.Documents.Single().RootNode, "jobs");
        var steps = (YamlSequenceNode)ReadNode((YamlMappingNode)ReadNode(jobs, "validate"), "steps");
        mutation(steps);
        using var writer = new StringWriter();
        yaml.Save(writer, assignAnchors: false);
        Assert.Throws<InvalidOperationException>(() => WorkflowContractValidator.Validate(writer.ToString()));
    }

    private static void AssertMutationRejected(string original, string replacement)
    {
        Assert.Contains(original, Workflow, StringComparison.Ordinal);
        var mutated = Workflow.Replace(original, replacement, StringComparison.Ordinal);

        Assert.Throws<InvalidOperationException>(() => WorkflowContractValidator.Validate(mutated));
    }

    private static YamlNode ReadNode(YamlMappingNode mapping, string key)
    {
        return mapping.Children[new YamlScalarNode(key)];
    }

    private static string ReadScalar(YamlMappingNode mapping, string key)
    {
        return Assert.IsType<YamlScalarNode>(ReadNode(mapping, key)).Value
            ?? throw new InvalidOperationException($"Expected '{key}' to have a scalar value.");
    }

    private static string FindRepositoryFile(params string[] segments)
    {
        DirectoryInfo? directory = new(AppContext.BaseDirectory);

        while (directory is not null)
        {
            var candidate = Path.Combine([directory.FullName, .. segments]);
            if (File.Exists(candidate))
            {
                return candidate;
            }

            directory = directory.Parent;
        }

        throw new FileNotFoundException($"Could not find repository file '{Path.Combine(segments)}'.");
    }
}

internal static partial class WorkflowContractValidator
{
    private const string CheckoutAction = "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1";
    private const string SharedValidationAction = "MALIEV-Co-Ltd/Legacy.Maliev.Workflows/actions/dotnet-validate@e3a6093324a24968876782153286f52db8b29fd8";

    public static void Validate(string workflow, bool historicalFixture = false)
    {
        if (SecretExpression().IsMatch(workflow))
        {
            throw new InvalidOperationException("Workflow must not reference secrets.");
        }

        var yaml = new YamlStream();
        try
        {
            yaml.Load(new StringReader(workflow));
        }
        catch (Exception exception)
        {
            throw new InvalidOperationException("Workflow must be valid YAML.", exception);
        }

        if (yaml.Documents.Count != 1 || yaml.Documents[0].RootNode is not YamlMappingNode root)
        {
            throw new InvalidOperationException("Workflow must contain exactly one mapping document.");
        }

        var workflowPermissions = RequireExactReadOnlyPermissions(RequireMapping(root, "permissions"), "workflow");
        var jobs = RequireMapping(root, "jobs");
        if (jobs.Children.Count != 1)
        {
            throw new InvalidOperationException("Workflow must define only the validate job.");
        }

        var validateJob = RequireMapping(jobs, "validate");
        var jobPermissionsNode = GetOptional(validateJob, "permissions");
        var effectiveJobPermissions = jobPermissionsNode is null
            ? workflowPermissions
            : RequireExactReadOnlyPermissions(RequireMapping(jobPermissionsNode, "jobs.validate.permissions"), "validate job");
        if (!effectiveJobPermissions.SequenceEqual(workflowPermissions, StringComparer.Ordinal))
        {
            throw new InvalidOperationException("Validate job permissions must not differ from workflow permissions.");
        }

        RequireScalarValue(validateJob, "name", "validate");

        var steps = RequireSequence(validateJob, "steps");
        if (!historicalFixture)
        {
            steps = ValidateHeaderProofGroup(steps);
            ValidateFocusedWorkflowGroup(steps);
            steps = new YamlSequenceNode(steps.Children.Where((_, index) => index is < 3 or > 7));
        }
        RejectDuplicatedValidationActionsAndCommands(steps);
        if (steps.Children.Count == 9)
        {
            RequireScalarValue(validateJob, "timeout-minutes", "30");
            ValidateImagePreloadGroup(steps.Children[3], steps.Children[7], steps.Children[8], historicalFixture);
            steps = new YamlSequenceNode(steps.Children.Where((_, index) => index is not (3 or 7 or 8)));
        }
        if (steps.Children.Count != 6)
        {
            throw new InvalidOperationException("Validate job must contain four validation and two evidence steps.");
        }

        var environment = RequireMapping(validateJob, "env");
        if (environment.Children.Count != 4)
        {
            throw new InvalidOperationException("Validate environment must contain only dependency root and evidence properties.");
        }

        RequireScalarValue(environment, "MalievWorkspaceRoot", "${{ github.workspace }}/.dependencies");
        RequireScalarValue(environment, "VSTestCollect", "XPlat Code Coverage");
        RequireScalarValue(environment, "VSTestLogger", "trx");
        RequireScalarValue(environment, "VSTestResultsDirectory", "${{ github.workspace }}/runner-results");

        var gate = RequireMapping(steps.Children[4], "coverage gate");
        if (gate.Children.Count != 2)
        {
            throw new InvalidOperationException("Coverage gate must contain only name and run.");
        }

        RequireScalarValue(gate, "name", "Gate owned production coverage");
        RequireScalarValue(gate, "run", "python3 scripts/verify-runner-coverage.py runner-results");
        var evidence = RequireMapping(steps.Children[5], "evidence upload");
        if (evidence.Children.Count != 4)
        {
            throw new InvalidOperationException("Evidence upload must contain exactly name, if, uses and with.");
        }

        RequireScalarValue(evidence, "name", "Preserve validation evidence");
        RequireScalarValue(evidence, "if", "always()");
        RequireScalarValue(evidence, "uses", historicalFixture
            ? "actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"
            : "actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9");
        var evidenceInputs = RequireMapping(evidence, "with");
        if (evidenceInputs.Children.Count != 4)
        {
            throw new InvalidOperationException("Evidence upload must have exactly four bounded inputs.");
        }

        RequireScalarValue(evidenceInputs, "name", "procurement-validation-${{ github.sha }}");
        RequireScalarValue(evidenceInputs, "path", "runner-results");
        RequireScalarValue(evidenceInputs, "if-no-files-found", "warn");
        RequireScalarValue(evidenceInputs, "retention-days", "7");

        ValidateStep(
            steps.Children[0],
            CheckoutAction,
            new Dictionary<string, string>(StringComparer.Ordinal)
            {
                ["persist-credentials"] = "false",
            });
        var defaultsInputs = new Dictionary<string, string>(StringComparer.Ordinal)
        {
            ["repository"] = "MALIEV-Co-Ltd/Legacy.Maliev.ServiceDefaults",
            ["ref"] = historicalFixture ? "ecb05cbbd68717e415f69df2ac488c1d323b1da3" : "2ae77236d9c61dbe25b77693e5fd46e9c1867b65",
            ["path"] = ".dependencies/Legacy.Maliev.ServiceDefaults",
            ["persist-credentials"] = "false",
        };
        if (!historicalFixture)
            defaultsInputs.Add("fetch-depth", "2");
        ValidateStep(steps.Children[1], CheckoutAction, defaultsInputs);
        ValidateStep(
            steps.Children[2],
            CheckoutAction,
            new Dictionary<string, string>(StringComparer.Ordinal)
            {
                ["repository"] = "MALIEV-Co-Ltd/Legacy.Maliev.CompatibilityContracts",
                ["ref"] = "78e48ffc4ee000df0510cba5e7c7a3c4c4d539d7",
                ["path"] = ".dependencies/Legacy.Maliev.CompatibilityContracts",
                ["persist-credentials"] = "false",
            });
        var sharedInputs = new Dictionary<string, string>(StringComparer.Ordinal)
        {
            ["solution"] = "Legacy.Maliev.ProcurementService.slnx",
            ["use-local-maliev-dependencies"] = "true",
        };
        if (!historicalFixture)
            sharedInputs.Add("dotnet-version", "11.0.101");
        ValidateStep(steps.Children[3], SharedValidationAction, sharedInputs);
    }


    private static YamlSequenceNode ValidateHeaderProofGroup(YamlSequenceNode steps)
    {
        if (steps.Children.Count != 19)
            throw new InvalidOperationException("Primary validation must retain the exact failure-only redacted diagnostic.");
        const string diagnosticSource = """
            - name: Report redacted secret-scan locations after failure
              if: failure()
              timeout-minutes: 2
              run: |
                python3 -B - <<'PY'
                import json
                import os
                import pathlib
                import re
                import shutil
                import subprocess
                import tempfile
            
                def refuse(category):
                    print(json.dumps({"category": category}))
                    raise SystemExit(1)
            
                binary = shutil.which("gitleaks")
                go = shutil.which("go")
                if not binary or not go:
                    refuse("secret-scan-diagnostic-installed-binary-unavailable")
                try:
                    identity = subprocess.run([go, "version", "-m", binary], check=False,
                        stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=10)
                except (OSError, subprocess.TimeoutExpired):
                    refuse("secret-scan-diagnostic-binary-identity-unavailable")
                module = [line.split() for line in identity.stdout.splitlines() if line.split()[:1] == [b"mod"]]
                expected_binary = pathlib.Path.home() / "go" / "bin" / "gitleaks"
                if (identity.returncode != 0 or len(identity.stdout) > 65536
                        or pathlib.Path(binary).resolve() != expected_binary.resolve()
                        or len(module) != 1 or len(module[0]) < 3
                        or module[0][1:3] != [b"github.com/zricethezav/gitleaks/v8", b"v8.30.0"]):
                    refuse("secret-scan-diagnostic-binary-identity-unknown")
                root = os.environ.get("RUNNER_TEMP")
                if not root or not pathlib.Path(root).is_dir():
                    refuse("secret-scan-diagnostic-private-directory-unavailable")
                try:
                    with tempfile.TemporaryDirectory(prefix="procurement-secret-locations-", dir=root) as directory:
                        os.chmod(directory, 0o700)
                        report = pathlib.Path(directory) / "report.json"
                        descriptor = os.open(report, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
                        os.close(descriptor)
                        try:
                            result = subprocess.run([binary, "git", "--redact=100", "--exit-code", "1",
                                "--report-format", "json", "--report-path", str(report)],
                                check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=60)
                            if result.returncode not in (0, 1):
                                refuse("secret-scan-diagnostic-scan-unavailable")
                            with report.open("rb") as stream:
                                raw = stream.read(1024 * 1024 + 1)
                            if not 0 < len(raw) <= 1024 * 1024:
                                refuse("secret-scan-diagnostic-report-size-invalid")
                            rows = json.loads(raw)
                            if not isinstance(rows, list) or len(rows) > 100:
                                refuse("secret-scan-diagnostic-report-roster-invalid")
                            if (result.returncode == 1 and not rows) or (result.returncode == 0 and rows):
                                refuse("secret-scan-diagnostic-report-outcome-invalid")
                            locations = []
                            for row in rows:
                                if not isinstance(row, dict):
                                    refuse("secret-scan-diagnostic-report-row-invalid")
                                rule, file = row.get("RuleID"), row.get("File")
                                start, end = row.get("StartLine"), row.get("EndLine")
                                if (not isinstance(rule, str) or not re.fullmatch(r"[a-z0-9][a-z0-9._-]{0,127}", rule)
                                        or not isinstance(file, str) or not 0 < len(file) <= 1024
                                        or any(ord(char) < 32 or ord(char) == 127 for char in file)
                                        or "\\" in file or pathlib.PurePosixPath(file).is_absolute()
                                        or any(part in ("", ".", "..") for part in file.split("/"))
                                        or type(start) is not int or type(end) is not int
                                        or not 1 <= start <= end <= 10000000):
                                    refuse("secret-scan-diagnostic-location-invalid")
                                locations.append({"category": "secret-scan-location", "RuleID": rule,
                                    "file": file, "StartLine": start, "EndLine": end})
                            for location in locations:
                                print(json.dumps(location, ensure_ascii=True))
                        finally:
                            report.unlink(missing_ok=True)
                except (OSError, ValueError, subprocess.TimeoutExpired):
                    refuse("secret-scan-diagnostic-report-unavailable")
                PY

            """;
        var diagnostic = new YamlStream();
        diagnostic.Load(new StringReader(diagnosticSource));
        var diagnosticSteps = (YamlSequenceNode)diagnostic.Documents.Single().RootNode;
        RequireExactProofNode(steps.Children[16], diagnosticSteps.Children.Single());
        steps = new YamlSequenceNode(steps.Children.Where((_, index) => index != 16));
        if (steps.Children.Count != 18)
            throw new InvalidOperationException("Primary validation must retain exactly seven ordered header proof steps.");
        const string expectedSource = """
            - name: Verify PO header RED guard using synthetic TRX
              timeout-minutes: 1
              run: python3 -B -m unittest discover -s scripts -p test_po_header_hosted_red.py
            - name: Prove PO header baseline RED with exact nine-case joins
              timeout-minutes: 12
              run: python3 -B scripts/verify-po-header-hosted-red.py run
            - name: Restore reviewed candidate and require Release zero warnings and errors
              if: always()
              timeout-minutes: 6
              run: python3 -B scripts/verify-po-header-hosted-red.py rebuild
            - name: Preserve isolated PO header RED and restoration evidence
              if: always()
              uses: actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9
              with:
                name: procurement-po-header-red-${{ github.sha }}
                path: po-header-red-control-results
                if-no-files-found: error
                retention-days: 7
            - name: Verify consumed purchase-order header binding through actual MVC
              timeout-minutes: 10
              env:
                VSTestResultsDirectory: ${{ github.workspace }}/purchase-order-header-results
              run: |
                export GITHUB_ACTIONS=false
                dotnet test Legacy.Maliev.ProcurementService.Tests/Legacy.Maliev.ProcurementService.Tests.csproj --configuration Release --no-build --no-restore -p:UseLocalMalievDependencies=true --filter "FullyQualifiedName~ProcurementPurchaseOrderHeaderBindingTests"
            - name: Require all 135 header binding executions
              if: always()
              run: |
                python3 -B scripts/verify-purchase-order-header-results.py --self-test
                python3 -B scripts/verify-purchase-order-header-results.py purchase-order-header-results
            - name: Preserve focused header binding evidence
              if: always()
              uses: actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9
              with:
                name: procurement-header-binding-${{ github.sha }}
                path: purchase-order-header-results
                if-no-files-found: error
                retention-days: 7
            """;
        var expected = new YamlStream();
        expected.Load(new StringReader(expectedSource));
        var proof = (YamlSequenceNode)expected.Documents.Single().RootNode;
        for (var index = 0; index < proof.Children.Count; index++)
            RequireExactProofNode(steps.Children[index + 8], proof.Children[index]);
        return new YamlSequenceNode(steps.Children.Where((_, index) => index is < 8 or > 14));
    }

    private static void RequireExactProofNode(YamlNode actual, YamlNode expected)
    {
        if (actual is YamlScalarNode scalar && expected is YamlScalarNode expectedScalar)
        {
            if (scalar.Value != expectedScalar.Value)
                throw new InvalidOperationException("Header proof values and commands must remain exact.");
            return;
        }
        if (actual is YamlMappingNode mapping && expected is YamlMappingNode expectedMapping
            && mapping.Children.Count == expectedMapping.Children.Count)
        {
            foreach (var entry in expectedMapping.Children)
            {
                if (!mapping.Children.TryGetValue(entry.Key, out var value))
                    throw new InvalidOperationException("Header proof properties must remain exact.");
                RequireExactProofNode(value, entry.Value);
            }
            return;
        }
        throw new InvalidOperationException("Header proof structure must remain exact.");
    }

    private static void ValidateFocusedWorkflowGroup(YamlSequenceNode steps)
    {
        if (steps.Children.Count != 11)
            throw new InvalidOperationException("Primary validation must retain the mandatory focused workflow group.");
        ValidateStep(steps.Children[3], "actions/setup-dotnet@a98b56852c35b8e3190ac28c8c2271da59106c68",
            new Dictionary<string, string>(StringComparer.Ordinal) { ["dotnet-version"] = "11.0.101" });
        RequireScalarValue(RequireMapping(steps.Children[3], "focused SDK"), "name", "Set up SDK for mandatory focused workflow checks");
        var build = RequireMapping(steps.Children[4], "focused build");
        RequireStepKeys(build, "name", "timeout-minutes", "run");
        RequireScalarValue(build, "name", "Build before mandatory focused workflow checks");
        RequireScalarValue(build, "timeout-minutes", "5");
        RequireCommands(build, "test \"$(dotnet --version)\" = \"11.0.101\"\n"
            + "dotnet --list-runtimes | grep -F 'Microsoft.NETCore.App 11.0.1 '\n"
            + "dotnet --list-runtimes | grep -F 'Microsoft.AspNetCore.App 11.0.1 '\n"
            + "python3 -B scripts/procurement_dependency_consumer.py --require-live-restore-provider\n"
            + "export GITHUB_ACTIONS=false\n"
            + "dotnet restore Legacy.Maliev.ProcurementService.slnx -p:UseLocalMalievDependencies=true\n"
            + "dotnet build Legacy.Maliev.ProcurementService.slnx --configuration Release --no-restore -warnaserror -p:UseLocalMalievDependencies=true");
        var test = RequireMapping(steps.Children[5], "focused tests");
        RequireStepKeys(test, "name", "timeout-minutes", "env", "run");
        RequireScalarValue(test, "name", "Execute mandatory focused workflow checks");
        RequireScalarValue(test, "timeout-minutes", "2");
        var testEnv = RequireMapping(test, "env");
        RequireStepKeys(testEnv, "VSTestResultsDirectory");
        RequireScalarValue(testEnv, "VSTestResultsDirectory", "${{ github.workspace }}/focused-workflow-results");
        RequireCommands(test, "export GITHUB_ACTIONS=false\n"
            + "dotnet test Legacy.Maliev.ProcurementService.Tests/Legacy.Maliev.ProcurementService.Tests.csproj --configuration Release --no-build --no-restore -p:UseLocalMalievDependencies=true --filter \"FullyQualifiedName~ActualAuthProgramJoin|FullyQualifiedName~ReviewedImagePreload|FullyQualifiedName=Legacy.Maliev.ProcurementService.Tests.Workflows.WorkflowContractTests.BuildAndTest_SatisfiesStructuralContract\"");
        var gate = RequireMapping(steps.Children[6], "focused gate");
        RequireStepKeys(gate, "name", "if", "run");
        RequireScalarValue(gate, "name", "Require every focused workflow execution");
        RequireScalarValue(gate, "if", "always()");
        RequireCommands(gate, "python3 -B -m unittest discover -s scripts -p test_focused_workflow_results.py\n"
            + "python3 -B scripts/verify-focused-workflow-results.py focused-workflow-results");
        var evidence = RequireMapping(steps.Children[7], "focused custody");
        RequireStepKeys(evidence, "name", "if", "uses", "with");
        RequireScalarValue(evidence, "name", "Preserve focused workflow evidence");
        RequireScalarValue(evidence, "if", "always()");
        RequireScalarValue(evidence, "uses", "actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9");
        var inputs = RequireMapping(evidence, "with");
        RequireStepKeys(inputs, "name", "path", "if-no-files-found", "retention-days");
        RequireScalarValue(inputs, "name", "procurement-focused-workflow-${{ github.sha }}");
        RequireScalarValue(inputs, "path", "focused-workflow-results");
        RequireScalarValue(inputs, "if-no-files-found", "warn");
        RequireScalarValue(inputs, "retention-days", "7");
    }

    private static void RequireCommands(YamlMappingNode step, string commands)
    {
        var actual = RequireScalar(GetRequired(step, "run")).Replace("\r\n", "\n", StringComparison.Ordinal).TrimEnd('\n');
        if (actual != commands)
            throw new InvalidOperationException("Mandatory focused commands must remain exact and ordered.");
    }

    internal static void ValidateImagePreloadGroup(YamlNode preloadNode, YamlNode cleanupNode, YamlNode custodyNode, bool historicalFixture)
    {
        var preload = RequireMapping(preloadNode, "reviewed image preload");
        RequireStepKeys(preload, "name", "timeout-minutes", "run");
        RequireScalarValue(preload, "name", "Preload exact official PostgreSQL images");
        RequireScalarValue(preload, "timeout-minutes", "5");
        const string commands = "python3 -B scripts/ci-postgres-preload/test_preload_official_postgres.py\n"
            + "python3 -B -O scripts/ci-postgres-preload/test_preload_official_postgres.py\n"
            + "python3 -B scripts/ci-postgres-preload/preload_official_postgres.py";
        var actualCommands = RequireScalar(GetRequired(preload, "run")).Replace("\r\n", "\n", StringComparison.Ordinal).TrimEnd('\n');
        if (actualCommands != commands)
            throw new InvalidOperationException("Image preload must retain exactly the normal and optimized controls and reviewed command.");

        var cleanup = RequireMapping(cleanupNode, "reviewed image cleanup");
        RequireStepKeys(cleanup, "name", "if", "timeout-minutes", "run");
        RequireScalarValue(cleanup, "name", "Release owned image preload tags");
        RequireScalarValue(cleanup, "if", "always()");
        RequireScalarValue(cleanup, "timeout-minutes", "2");
        RequireScalarValue(cleanup, "run", "python3 -B scripts/ci-postgres-preload/preload_official_postgres.py cleanup");

        var custody = RequireMapping(custodyNode, "reviewed image custody evidence");
        RequireStepKeys(custody, "name", "if", "uses", "with");
        RequireScalarValue(custody, "name", "Preserve image custody evidence");
        RequireScalarValue(custody, "if", "always()");
        RequireScalarValue(custody, "uses", historicalFixture
            ? "actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02"
            : "actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9");
        var inputs = RequireMapping(custody, "with");
        RequireStepKeys(inputs, "name", "path", "if-no-files-found", "retention-days");
        RequireScalarValue(inputs, "name", "postgres-preload-${{ github.job }}-${{ github.run_id }}-${{ github.run_attempt }}");
        RequireScalarValue(inputs, "path", "${{ runner.temp }}/procurement-postgres-preload.json");
        RequireScalarValue(inputs, "if-no-files-found", "warn");
        RequireScalarValue(inputs, "retention-days", "7");
    }

    private static void RequireStepKeys(YamlMappingNode step, params string[] expected)
    {
        var actual = step.Children.Keys.Select(RequireScalar).ToHashSet(StringComparer.Ordinal);
        if (!actual.SetEquals(expected))
            throw new InvalidOperationException("Reviewed image preload steps must retain only their exact declared properties.");
    }

    private static IReadOnlyList<string> RequireExactReadOnlyPermissions(YamlMappingNode permissions, string scope)
    {
        if (permissions.Children.Count != 1)
        {
            throw new InvalidOperationException($"{scope} permissions must contain only contents: read.");
        }

        RequireScalarValue(permissions, "contents", "read");
        return ["contents:read"];
    }

    private static void ValidateStep(
        YamlNode node,
        string expectedAction,
        IReadOnlyDictionary<string, string> expectedInputs)
    {
        var step = RequireMapping(node, "workflow step");
        var allowedKeys = new HashSet<string>(["name", "uses", "with"], StringComparer.Ordinal);

        var actualKeys = step.Children.Keys.Select(RequireScalar).ToHashSet(StringComparer.Ordinal);
        if (!actualKeys.SetEquals(allowedKeys))
        {
            throw new InvalidOperationException("Each workflow step must contain exactly name, uses, and with.");
        }

        var name = RequireScalar(GetRequired(step, "name"));
        if (string.IsNullOrWhiteSpace(name))
        {
            throw new InvalidOperationException("Workflow step name must not be empty.");
        }

        RequireScalarValue(step, "uses", expectedAction);
        var inputs = RequireMapping(step, "with");
        if (inputs.Children.Count != expectedInputs.Count)
        {
            throw new InvalidOperationException($"Action {expectedAction} has an unexpected input count.");
        }

        foreach (var expectedInput in expectedInputs)
        {
            RequireScalarValue(inputs, expectedInput.Key, expectedInput.Value);
        }

        var environment = GetOptional(step, "env");
        if (environment is not null)
        {
            throw new InvalidOperationException("Workflow action steps must not override reserved environment variables.");
        }

        if (expectedInputs.ContainsKey("use-local-maliev-dependencies"))
        {
            var useLocalDependencies = GetRequired(inputs, "use-local-maliev-dependencies") as YamlScalarNode;
            if (useLocalDependencies?.Style != ScalarStyle.SingleQuoted)
            {
                throw new InvalidOperationException("use-local-maliev-dependencies must use the single-quoted string value 'true'.");
            }
        }
    }

    private static void RejectDuplicatedValidationActionsAndCommands(YamlSequenceNode steps)
    {
        foreach (var stepNode in steps.Children.OfType<YamlMappingNode>())
        {
            if (GetOptional(stepNode, "uses") is YamlScalarNode usesNode)
            {
                var action = usesNode.Value ?? string.Empty;
                if (action.StartsWith("actions/setup-dotnet@", StringComparison.OrdinalIgnoreCase)
                    || action.StartsWith("actions/cache@", StringComparison.OrdinalIgnoreCase))
                    throw new InvalidOperationException($"Caller duplicates shared action {action}.");
            }
            if (GetOptional(stepNode, "run") is YamlScalarNode runNode)
                RejectDuplicatedDotNetCommand(runNode.Value ?? string.Empty);
        }
    }

    private static void RejectDuplicatedDotNetCommand(string command)
    {
        var tokens = command
            .Split((char[]?)null, StringSplitOptions.RemoveEmptyEntries | StringSplitOptions.TrimEntries)
            .Select(token => token.Trim('"', '\'', ';', '&', '|').ToLowerInvariant())
            .Where(token => token.Length > 0)
            .ToArray();

        for (var index = 0; index < tokens.Length - 1; index++)
        {
            if (!string.Equals(tokens[index], "dotnet", StringComparison.Ordinal))
            {
                continue;
            }

            var verb = tokens[index + 1];
            if (verb is "restore" or "build" or "test" or "format" or "list"
                || tokens[(index + 1)..].Any(token => token is "audit" or "--vulnerable"))
            {
                throw new InvalidOperationException($"Caller duplicates shared dotnet validation command: {verb}.");
            }
        }
    }

    private static YamlMappingNode RequireMapping(YamlMappingNode parent, string key) =>
        RequireMapping(GetRequired(parent, key), key);

    private static YamlMappingNode RequireMapping(YamlNode node, string description)
    {
        return node as YamlMappingNode
            ?? throw new InvalidOperationException($"{description} must be a mapping.");
    }

    private static YamlSequenceNode RequireSequence(YamlMappingNode parent, string key)
    {
        return GetRequired(parent, key) as YamlSequenceNode
            ?? throw new InvalidOperationException($"{key} must be a sequence.");
    }

    private static void RequireScalarValue(YamlMappingNode parent, string key, string expected)
    {
        var actual = RequireScalar(GetRequired(parent, key));
        if (!string.Equals(actual, expected, StringComparison.Ordinal))
        {
            throw new InvalidOperationException($"{key} must equal '{expected}', but was '{actual}'.");
        }
    }

    private static string RequireScalar(YamlNode node)
    {
        return (node as YamlScalarNode)?.Value
            ?? throw new InvalidOperationException("Expected a scalar YAML value.");
    }

    private static YamlNode GetRequired(YamlMappingNode parent, string key)
    {
        return GetOptional(parent, key)
            ?? throw new InvalidOperationException($"Missing required YAML key '{key}'.");
    }

    private static YamlNode? GetOptional(YamlMappingNode parent, string key)
    {
        foreach (var child in parent.Children)
        {
            if (child.Key is YamlScalarNode scalar && string.Equals(scalar.Value, key, StringComparison.Ordinal))
            {
                return child.Value;
            }
        }

        return null;
    }

    [GeneratedRegex(@"\$\{\{\s*secrets\s*(?:\.|\[)", RegexOptions.IgnoreCase | RegexOptions.CultureInvariant)]
    private static partial Regex SecretExpression();
}
