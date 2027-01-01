"""Pure dependency admission controls; mocked Git metadata is not hosted HEAD proof."""
import ast
import copy
import importlib.util
import json
import os
import datetime
from pathlib import Path
import shutil
import tempfile
import unittest
from unittest import mock
import procurement_dependency_consumer as d

REAL=Path(__file__).resolve().parents[1]
LANES=dict([('file-metadata','procurement-file-metadata-binding-contract.json'),('supplier-identity','procurement-supplier-identity-contract.json'),
 ('metadata-identity','procurement-metadata-identity-contract.json'),('metadata-ignored-audits','procurement-metadata-ignored-audits-contract.json'),
 ('header-ignored-fields','procurement-header-ignored-fields-contract.json'),('supplier-ignored-audits','procurement-supplier-ignored-audits-contract.json')])

class DependencyConsumerControls(unittest.TestCase):
    def setUp(self):
        self.owner=tempfile.TemporaryDirectory(prefix='.procurement-dependency-control-',dir=REAL.parent);self.addCleanup(self.owner.cleanup)
        (Path(self.owner.name)/'task-owner.json').write_text(json.dumps(dict(task='Procurement59-dependency-controls',process=d.process_identity(),createdUtc=datetime.datetime.now(datetime.timezone.utc).isoformat(),leaseSeconds=120,controlSha256=d.record(Path(__file__).read_bytes())['sha256'])))
        self.root=Path(self.owner.name)/'source'
        shutil.copytree(REAL,self.root,ignore=shutil.ignore_patterns('.git','.dependencies','__pycache__','bin','obj'))
        self.git_rows={}
        for name in d.ORIGINAL:
            raw=d.transformed(self.root,name) if name in d.TRANSFORMS else d.read(self.root,name)
            self.git_rows[name]='100644 blob '+d.canonical_blob(name,raw)
        for name in {d.MODULE,d.CONTROLS,d.PROFILE}|{r['archive'] for r in d.ARCHIVES.values()}:
            self.git_rows[name]='100644 blob '+d.blob_bytes(d.read(self.root,name))

        for name,digest in d._AUDITED_SUPPLIER_VALIDATION.items():
            self.git_rows[name]='100644 blob '+digest

    def test_supplier_validation_requires_exact_both_files_and_blob_modes(self):
        for name in d._AUDITED_SUPPLIER_VALIDATION:
            tree_entry=self.git_rows.pop(name)
            with self.assertRaisesRegex(ValueError,'exact tracked source roster'):
                self.check()
            self.git_rows[name]=tree_entry.replace('100644 ','100755 ',1)
            with self.assertRaisesRegex(ValueError,'current working/HEAD source differs'):
                self.check()
            self.git_rows[name]=tree_entry
            path=self.root/name
            original=path.read_bytes()
            path.write_bytes(original+b'\n')
            with self.assertRaisesRegex(ValueError,'exact Supplier validation input'):
                self.check()
            path.write_bytes(original)
        self.assertIs(False,self.check()['executionGranted'])

    def git(self,root,*args):
        self.assertEqual(self.root,root);self.assertEqual(('ls-tree','-r','-z','HEAD'),args)
        return b''.join((v+'\t'+p+'\0').encode() for p,v in sorted(self.git_rows.items()))

    def check(self):return d.authenticate_dependency(self.root,self.git)

    def module(self,lane):
        spec=importlib.util.spec_from_file_location('_dependency_'+lane,self.root/f'scripts/prepare-{lane}-baseline.py')
        value=importlib.util.module_from_spec(spec);spec.loader.exec_module(value);return value

    def profile(self):return d.parse(d.read(self.root,d.PROFILE))
    def save(self,p):
        (self.root/d.PROFILE).write_bytes((json.dumps(p,indent=2)+'\n').encode())
        self.git_rows[d.PROFILE]='100644 blob '+d.blob_bytes(d.read(self.root,d.PROFILE))

    def reseal(self,path,raw):
        (self.root/path).write_bytes(raw);profile=self.profile()
        for row in profile['currentChanges']:
            if row['path']==path:row['current']=d.record(raw)
        for row in profile['additionalInputs']:
            if row['path']==path:row.update(d.record(raw))
        self.git_rows[path]='100644 blob '+d.blob_bytes(raw);self.save(profile)

    def test_publisher_and_wire_successor_cannot_be_mutated(self):
        self.assertEqual(d.record(d.archived(self.root,d._PUBLISH_WORKFLOW)),d.ORIGINAL[d._PUBLISH_WORKFLOW])
        self.assertIn(b"legacy-service-defaults-ref: 2ae77236d9c61dbe25b77693e5fd46e9c1867b65",d.read(self.root,d._PUBLISH_WORKFLOW))
        original=d.read(self.root,d._PUBLISH_WORKFLOW)
        (self.root/d._PUBLISH_WORKFLOW).write_bytes(d.archived(self.root,d._PUBLISH_WORKFLOW))
        with self.assertRaisesRegex(ValueError,"fixed current source"):
            self.check()
        (self.root/d._PUBLISH_WORKFLOW).write_bytes(original)
        def blob(root,path):return d.blob_bytes(d.read(root,path))
        def git(root,*cmd):return (blob(root,cmd[-1].split(':',1)[1])+'\n').encode()
        self.assertIn(d._RAW_KES_TEST,d.require_native_compiled_test_successors(self.root,blob,git))
        raw=d.read(self.root,d._RAW_KES_TEST)
        (self.root/d._RAW_KES_TEST).write_bytes(raw+b' ')
        with self.assertRaisesRegex(ValueError,'exact raw Kestrel compiled test'):
            d.require_native_compiled_test_successors(self.root,blob,git)

    def test_publisher_permission_contract_exact_successor_and_mutation_rejection(self):
        name=d._PUBLISH_PERMISSION_TEST
        old=d.archived(self.root,name)
        new=d.read(self.root,name)
        self.assertEqual(d.ORIGINAL[name],d.record(old))
        self.assertEqual(new,old.replace(b"ecb05cbbd68717e415f69df2ac488c1d323b1da3",b"2ae77236d9c61dbe25b77693e5fd46e9c1867b65",1))
        def blob(root,path):return d.blob_bytes(d.read(root,path))
        def git(root,*cmd):return (blob(root,cmd[-1].split(':',1)[1])+'\n').encode()
        self.assertIn(name,d.require_native_compiled_test_successors(self.root,blob,git))
        (self.root/name).write_bytes(old)
        with self.assertRaisesRegex(ValueError,'exact publisher permission compiled test'):
            d.require_native_compiled_test_successors(self.root,blob,git)

    def test_container_workflow_uses_exact_publisher_and_validation_dependency_pins(self):
        import re
        publisher=d.read(self.root,d._PUBLISH_WORKFLOW).decode()
        workflow=d.read(self.root,'.github/workflows/procurement-container-security.yml').decode()
        validation=d.read(self.root,'.github/workflows/_build-and-test.yml').decode()
        for env,key in (("DEFAULTS_REF","legacy-service-defaults-ref"),("CONTRACTS_REF","compatibility-contracts-ref")):
            pin=re.search(r"^      "+env+r": (\S+)$",workflow,re.M).group(1)
            expected=re.search(r"^      "+key+r": (\S+)$",publisher,re.M).group(1)
            self.assertRegex(pin,r"^[0-9a-f]{40}$")
            self.assertEqual(expected,pin)
            self.assertIn("          ref: "+pin+"\n",validation)

    def test_container_security_report_requires_audited_graph_and_no_findings(self):
        spec=importlib.util.spec_from_file_location("container_audit",self.root/"scripts/verify-procurement-container-security.py")
        module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
        assets={"libraries":{"Microsoft.Bcl.Cryptography/10.0.16":{}}}
        path="/src/Legacy.Maliev.ProcurementService.Api/Legacy.Maliev.ProcurementService.Api.csproj"
        inventory={"version":1,"projects":[{"path":path,"frameworks":[{"framework":"net11.0","transitivePackages":[{"id":"Microsoft.Bcl.Cryptography","resolvedVersion":"10.0.16"}]}]}]}
        report={"version":1,"projects":[{"path":path}]}
        module.verify(assets,inventory,report)
        for bad in ({"libraries":{"Microsoft.Bcl.Cryptography/10.0.15":{}}},{"libraries":{}}):
            with self.assertRaises(ValueError):module.verify(bad,inventory,report)
        for bad in ({},{"version":1,"projects":[]},{"version":1,"projects":[{"path":path,"frameworks":[{"framework":"net10.0"}]}]}):
            with self.assertRaises(ValueError):module.verify(assets,bad,report)
        for bad in ({},{"version":1,"projects":[]},{"version":1,"projects":[{"path":"unexpected-project.csproj"}]},{"version":1,"projects":[{"path":path}],"problems":[{"text":"audit unavailable"}]},{"version":1,"projects":[{"path":path,"frameworks":[{"framework":"net11.0","transitivePackages":[{"id":"Microsoft.Bcl.Cryptography","vulnerabilities":[{"advisoryUrl":"https://github.com/advisories/GHSA-jhxf-6qff-p2jg"}]}]}]}]}):
            with self.assertRaises(ValueError):module.verify(assets,inventory,bad)

    def test_exact_current_source_and_mock_metadata_admission(self):
        self.assertIs(False,self.check()['executionGranted'])
        self.assertEqual(58,len(d.TRANSFORMS));self.assertEqual(3,len(d.DEPENDENCIES))
        additions={
            '.github/workflows/_build-and-test.yml',
            'Legacy.Maliev.ProcurementService.Api/Dockerfile',
            'Legacy.Maliev.ProcurementService.Application/Legacy.Maliev.ProcurementService.Application.csproj',
            'Legacy.Maliev.ProcurementService.Domain/Legacy.Maliev.ProcurementService.Domain.csproj',
            'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementAddressAndFileCreateLiteralSourceTests.cs',
            'Legacy.Maliev.ProcurementService.Tests/Legacy.Maliev.ProcurementService.Tests.csproj',
            'Legacy.Maliev.ProcurementService.Tests/Workflows/WorkflowContractTests.cs',
            'tools/ProcurementAuthProgram.Tests/Procurement.AuthProgram.Tests.csproj',
            'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementChildLifecycleTests.cs',
        }
        self.assertEqual(additions,set(d._net11_archives))
        self.assertEqual(additions,set(d._net11_transform_roster))
        self.assertEqual(58,len(d.ARCHIVES))
        for name in additions:
            self.assertEqual(d.ORIGINAL[name],d.record(d.archived(self.root,name)))

    def test_canonical_audited_workflows_require_exact_successors(self):
        for name in d._canonical_audited_workflows:
            path = self.root / name
            current = path.read_bytes()
            predecessor = d.archived(self.root, name)
            self.assertEqual(d.ORIGINAL[name], d.record(predecessor))
            self.assertNotEqual(current, predecessor)
            self.assertEqual(current, d.transformed(self.root, name))
            path.write_bytes(predecessor)
            with self.assertRaisesRegex(ValueError, 'fixed current source'):
                self.check()
            path.write_bytes(current)
        self.assertIs(False, self.check()['executionGranted'])

    def test_utf16_uri_fixture_is_exact_in_archive_worktree_and_head(self):
        name=d._UTF16_URI_TEST
        archive=d.archived(self.root,name)
        current=d.read(self.root,name)
        self.assertEqual(d.ORIGINAL[name],d.record(archive))
        self.assertEqual(d._UTF16_URI_POSTIMAGE,d.blob_bytes(current))
        self.assertEqual(current,d.transformed(self.root,name))
        self.git_rows[name]='100644 blob '+d.blob_bytes(archive)
        with self.assertRaisesRegex(ValueError,'current working/HEAD source differs'):
            self.check()
        self.git_rows[name]='100644 blob '+d.blob_bytes(current)
        (self.root/name).write_bytes(archive)
        with self.assertRaisesRegex(ValueError,'fixed current source'):
            self.check()
        (self.root/name).write_bytes(current)
        self.assertIs(False,self.check()['executionGranted'])

    def test_current_candidate_test_project_accepts_only_reviewed_predecessor(self):
        path='Legacy.Maliev.ProcurementService.Tests/Legacy.Maliev.ProcurementService.Tests.csproj'
        prior,current=d._net11_consumer_map_successor[path]
        self.assertEqual(current,d.dependency_runtime_blob(path,prior))
        for bad in (current,'69b4ebf74c1a85d0949321360e81105db0f671a6','0'*40,None):
            with self.assertRaisesRegex(ValueError,'exact current candidate test project preimage'):
                d.dependency_runtime_blob(path,bad)

    def test_auth_workflow_transport_requires_exact_predecessor_and_current_git(self):
        from procurement_artifact_transport_consumer import PREVIOUS_BLOB, CURRENT_BLOB, WORKFLOW
        runtime=d._SETUP_PAIRS[WORKFLOW][1]
        def current(root,path):return d.record(d.read(root,path))['gitBlob']
        def tree(root,*cmd):return (runtime+'\n').encode()
        self.assertEqual(runtime,d.current_workflow_binding(self.root,WORKFLOW,PREVIOUS_BLOB,current,tree))
        self.assertEqual('non-target',d.current_workflow_binding(self.root,'other.cs','non-target',current,tree))
        with self.assertRaisesRegex(ValueError,'binding must remain exact'):
            d.current_workflow_binding(self.root,WORKFLOW,CURRENT_BLOB,current,tree)
        with self.assertRaisesRegex(ValueError,'working/HEAD identity differs'):
            d.current_workflow_binding(self.root,WORKFLOW,PREVIOUS_BLOB,current,lambda *_:(CURRENT_BLOB+'\n').encode())
        with self.assertRaisesRegex(ValueError,'working/HEAD identity differs'):
            stale=d._AUDITED_WORKFLOW_CONTRACT_GIT_BLOB_POSTIMAGE
            d.current_workflow_binding(self.root,WORKFLOW,PREVIOUS_BLOB,current,lambda *_:(stale+'\n').encode())
        prior=d.archived(self.root,WORKFLOW)
        live=d.read(self.root,WORKFLOW)
        try:
            (self.root/WORKFLOW).write_bytes(prior)
            with self.assertRaisesRegex(ValueError,'exact native Auth workflow source'):
                d.current_workflow_binding(self.root,WORKFLOW,PREVIOUS_BLOB,current,tree)
        finally:
            (self.root/WORKFLOW).write_bytes(live)

    def test_central_workflow_matches_exact_reviewed_provider_and_sdk_contract(self):
        for name, row in d._central_workflow_successor.items():
            self.assertEqual(d.record(d.archived(self.root,name)),d.ORIGINAL[name])
            self.assertEqual(d.blob_bytes(d._audited_auth_contract_transform_prior(self.root,name)),row['current'])
            prior=d._central_previous_transform(self.root,name)
            self.assertEqual(d.blob_bytes(prior),row['prior'])
            result=self.before_setup(name,d.read(self.root,name))
            if name==d._CENTRAL_CONTRACT:
                self.assertEqual(d.blob_bytes(result),d._AUDITED_WORKFLOW_CONTRACT_GIT_BLOB_POSTIMAGE)
                for edit in reversed(d._audited_auth_contract_edits):
                    before,after=edit['before'].encode(),edit['after'].encode()
                    self.assertEqual(result.count(after),1)
                    result=result.replace(after,before,1)
                self.assertEqual(d.blob_bytes(result),row['current'])
            for before,after,count in reversed(row['edits']):
                self.assertEqual(result.count(after),count)
                result=result.replace(after,before,count)
            self.assertEqual(result,prior)
        workflow=d.read(self.root,d._CENTRAL_WORKFLOW)
        self.assertIn(b'python3 -B scripts/procurement_dependency_consumer.py --require-live-restore-provider',workflow)
        self.assertIn(b'--filter "FullyQualifiedName~ProcurementPurchaseOrderHeaderBindingTests"',workflow)
        self.assertEqual(workflow.count(b'dotnet-version: 11.0.101'),2)
        self.assertNotIn(b'NuGetAudit=false',workflow)
        self.assertIs(False,self.check()['executionGranted'])

    def test_dual_sdk_successor_preserves_historical_source_and_case_order(self):
        self.assertEqual(set(d._dual_sdk_workflows), set(d._live_provider_workflows))
        self.assertIs(False,self.check()['executionGranted'])
        for name, row in d._dual_sdk_workflows.items():
            with self.subTest(workflow=name):
                old=d.archived(self.root,name)
                current=self.before_upload(name, d.read(self.root,name))
                active=d._yaml_baseline_workflow_previous_transform(self.root,name)
                successor=d._yaml_baseline_workflows[name]
                self.assertEqual(d.blob_bytes(current),successor['current'])
                self.assertEqual(current.replace(successor['after'],successor['before'],1),active)
                self.assertEqual(d.record(old),d.ORIGINAL[name])
                self.assertEqual(d.blob_bytes(active),row['current'])
                self.assertIn(b'          dotnet-version: 10.0.x',old)
                self.assertEqual(active.count(d._DUAL_SDK_HISTORICAL),1)
                self.assertEqual(active.count(d._DUAL_SDK_CANDIDATE),1)
                self.assertLess(active.index(d._DUAL_SDK_HISTORICAL),active.index(b'Build immutable baseline before execution'))
                self.assertLess(active.index(d._DUAL_SDK_CANDIDATE),active.index(b'Build reviewed candidate before execution'))
                restored=active.replace(d._DUAL_SDK_CANDIDATE,b'',1).replace(d._DUAL_SDK_HISTORICAL,d._DUAL_SDK_BEFORE,1)
                self.assertEqual(d.blob_bytes(restored),row['prior'])
                self.assertNotIn(b'NuGetAudit=false',active)
                self.assertEqual(restored.replace(d.after_ref,d.before_ref,1),old)

    def test_live_provider_hook_and_workflow_use_separate_exact_build_input(self):
        prior = d._LIVE_PROVIDER_PARENT
        active = d._LIVE_PROVIDER_COMMIT
        self.assertNotEqual(prior, active)
        self.assertEqual(6, len(d._live_provider_workflows))
        for name, current in d._live_provider_workflows.items():
            with self.subTest(path=name):
                self.assertIn(prior.encode(), d.archived(self.root, name))
                self.assertNotIn(active.encode(), d.archived(self.root, name))
                self.assertEqual(current, d._dual_sdk_workflows[name]["prior"])
                self.assertNotIn(prior.encode(), d.read(self.root, name))
                self.assertEqual(d.record(d.archived(self.root, name)),d.ORIGINAL[name])
        self.assertEqual(6, len(d._live_provider_hooks))
        for name in d._live_provider_hooks:
            current=d.read(self.root,name)
            self.assertIn(b'proof["liveRestoreProvider"] = live_provider',current)
            self.assertIn(b'live_provider = require_live_restore_provider(candidate, git)',current)
        with self.assertRaisesRegex(ValueError,'provider checkout must be inside'):
            d.require_live_restore_provider(self.root,lambda *_: b'')

    def test_live_provider_fails_closed_on_wrong_parent_dirty_or_extra_change(self):
        root=self.root/'.dependencies'/'Legacy.Maliev.ServiceDefaults'
        root.mkdir(parents=True)
        expected={
            'parent': 'live provider commit, exact parent and tree',
            'dirty': 'clean live provider checkout',
            'extra': 'sole live provider project path changed',
        }
        for kind,message in expected.items():
            def git(repo,*args):
                self.assertEqual(repo,root.resolve())
                if args[0]=='rev-parse':
                    parent='0'*40 if kind=='parent' else d._LIVE_PROVIDER_PARENT
                    return ('\n'.join((d._LIVE_PROVIDER_COMMIT,parent,d._LIVE_PROVIDER_TREE))+'\n').encode()
                if args[0]=='status':
                    return b'?? unexpected\n' if kind=='dirty' else b''
                if args[0]=='diff':
                    self.assertEqual(kind,'extra')
                    return ('M\t'+d._LIVE_PROVIDER_PROJECT+'\nA\tunrelated\n').encode()
                self.fail('Reached unexpected provider Git command: '+str(args))
            with self.subTest(control=kind), self.assertRaisesRegex(ValueError,message):
                d.require_live_restore_provider(self.root,git)

    def test_native_header_binding_is_candidate_only_and_preserves_baseline_profile(self):
        path=self.root/d._HEADER_PHASE_VERIFIER
        spec=importlib.util.spec_from_file_location("_native_header_evidence_tests",path)
        evidence=importlib.util.module_from_spec(spec);spec.loader.exec_module(evidence)
        contract=d.parse(d.read(self.root,'docs/procurement-header-ignored-fields-contract.json'))
        recorded=contract['assemblyBindings']['candidate']
        baseline=contract['assemblyBindings']['baseline']
        native=evidence.ASSEMBLY_WORKSPACE+'/'+evidence.NATIVE_CANDIDATE_ASSEMBLY_SUFFIX
        olddef={'storage':recorded['storage']}
        oldmethod={k:recorded[k] for k in ('codeBase','adapterTypeName')}
        native_def={'storage':native.lower()}
        native_method={'codeBase':native,'adapterTypeName':recorded['adapterTypeName']}
        evidence.require_assembly(olddef,oldmethod,contract,'candidate')
        evidence.require_assembly(native_def,native_method,contract,'candidate',native_candidate=True)
        evidence.require_assembly({'storage':baseline['storage']},
            {k:baseline[k] for k in ('codeBase','adapterTypeName')},contract,'baseline')
        for definition,method,phase,live in [
            (olddef,oldmethod,'candidate',True),
            (native_def,native_method,'candidate',False),
            (native_def,native_method,'baseline',True),
            (native_def,dict(native_method,adapterTypeName='unreviewed'),'candidate',True),
            ({'storage':native_def['storage'].replace('/net11.0/','/net9.0/')},native_method,'candidate',True),
        ]:
            with self.subTest(definition=definition,method=method,phase=phase,live=live),self.assertRaises(ValueError):
                evidence.require_assembly(definition,method,contract,phase,native_candidate=live)

    def test_native_red_diagnostic_rejects_cross_profile_and_wrong_token(self):
        path=self.root/d._NATIVE_RED_VERIFY_PATH
        spec=importlib.util.spec_from_file_location("_native_red_evidence_tests",path)
        red=importlib.util.module_from_spec(spec);spec.loader.exec_module(red)
        contract=d.parse(d.read(self.root,'docs/procurement-po-header-hosted-red-contract.json'))
        category=contract['failureCategory']
        case=next(case for case in contract['cases'] if case['token']=='-42')['bindingFailure']
        stack='\n'.join('   at '+frame+'(String token)' for frame in category['requiredFrames'])
        diagnostic=("System.Text.Json.JsonException : The JSON value could not be converted to System.String."
                    " Path: $.SupplierContactPerson | LineNumber: 0 | BytePositionInLine: 28.\n"
                    "---- System.InvalidOperationException : Cannot get the value of a token type 'Number' as a string.")
        red.binder_failure(diagnostic,stack,category,case,red.NATIVE_RED_RUNTIME)
        historical=diagnostic.replace('converted to System.String','converted to '+category['outerTarget'])
        red.binder_failure(historical,stack,category,case)
        for message,runtime,bound_stack in [
            (diagnostic,None,stack),(historical,red.NATIVE_RED_RUNTIME,stack),
            (diagnostic,'11.0.2',stack),(diagnostic.replace("token type 'Number'","token type 'False'"),red.NATIVE_RED_RUNTIME,stack),
            (diagnostic.replace('PositionInLine: 28','PositionInLine: 30'),red.NATIVE_RED_RUNTIME,stack),
            (diagnostic,red.NATIVE_RED_RUNTIME,'bogus frame'),
        ]:
            with self.subTest(runtime=runtime,message=message),self.assertRaises(ValueError):
                red.binder_failure(message,bound_stack,category,case,runtime)

    def test_transport_fixture_successor_keeps_archive_and_native_binding_separate(self):
        import procurement_artifact_transport_consumer as transport
        name=d._FROZEN_TRANSPORT_TEST
        self.assertEqual(d.blob_bytes(d.transformed(self.root,name)),d._FROZEN_TRANSPORT_TEST_CURRENT)
        self.assertEqual(d.record(d.archived(self.root,name)),d.ORIGINAL[name])
        self.assertEqual(transport.git_blob(d.archived(self.root,transport.WORKFLOW)),transport.CURRENT_BLOB)
        current = d.read(self.root,transport.WORKFLOW)
        self.assertEqual(d.blob_bytes(current),d._SETUP_PAIRS[transport.WORKFLOW][1])
        self.assertEqual(d.blob_bytes(self.before_setup(transport.WORKFLOW,current)),d._AUDITED_WORKFLOW_CONTRACT_GIT_BLOB_POSTIMAGE)
        self.assertNotEqual(d._AUDITED_WORKFLOW_CONTRACT_GIT_BLOB_POSTIMAGE,transport.CURRENT_BLOB)
        self.assertIs(False,self.check()['executionGranted'])

    def test_audited_auth_contract_preserves_central_preimage_and_exact_successor(self):
        name=d._CENTRAL_CONTRACT
        prior=d._audited_auth_contract_transform_prior(self.root,name)
        self.assertEqual(d.blob_bytes(prior),d._CENTRAL_CONTRACT_CURRENT)
        self.assertEqual(d.blob_bytes(self.before_setup(name,d.transformed(self.root,name))),d._AUDITED_WORKFLOW_CONTRACT_GIT_BLOB_POSTIMAGE)
        self.assertIs(self.check()['auditedAuthWorkflowContract']['auditSuppressed'],False)

    def test_candidate_test_project_servicing_matches_api_and_retains_archived_identity(self):
        name=d._NET11_GUARD_TEST_PROJECT
        expected=d.transformed(self.root,name)
        previous=d._test_mvc_previous_transform(self.root,name)
        prior,reviewed=d._net11_consumer_map_successor[name]
        self.assertEqual(d.blob_bytes(previous),d._TEST_MVC_PREDECESSOR)
        self.assertEqual(d.blob_bytes(expected),reviewed)
        self.assertEqual(d.record(d.archived(self.root,name)),d.ORIGINAL[name])
        pin=b'Microsoft.AspNetCore.Mvc.NewtonsoftJson" Version="10.0.16'
        self.assertIn(pin,expected)
        self.assertIn(pin,d.read(self.root,d._MVC_SECURITY_PROJECT))
        self.assertEqual(d.dependency_runtime_blob(name,prior),reviewed)
        with self.assertRaisesRegex(ValueError,'exact current candidate test project preimage'):
            d.dependency_runtime_blob(name,d._TEST_MVC_PREDECESSOR)
        try:
            (self.root/name).write_bytes(previous)
            with self.assertRaisesRegex(ValueError,'fixed current source: '+name):self.check()
        finally:
            (self.root/name).write_bytes(expected)

    def test_yaml_security_successor_rejects_stale_and_unreviewed_test_project(self):
        name=d._NET11_GUARD_TEST_PROJECT
        previous=d._test_yaml_security_previous_transform(self.root,name)
        current=d.transformed(self.root,name)
        self.assertEqual(d.blob_bytes(previous),d._TEST_MVC_CURRENT)
        self.assertEqual(d.blob_bytes(current),d._TEST_YAML_CURRENT)
        before=b'YamlDotNet" Version="16.3.0'
        after=b'YamlDotNet" Version="18.1.2'
        self.assertEqual(previous.count(before),1)
        self.assertEqual(current,previous.replace(before,after,1))
        self.assertEqual(d.record(d.archived(self.root,name)),d.ORIGINAL[name])
        self.assertEqual(d.dependency_runtime_blob(name,d.ORIGINAL[name]['gitBlob']),d._TEST_YAML_CURRENT)
        self.assertIs(False,self.check()['testYamlSecuritySuccessor']['auditSuppressed'])
        try:
            for bad in (previous,current.replace(after,b'YamlDotNet" Version="18.1.1',1),current+b' '):
                (self.root/name).write_bytes(bad)
                with self.assertRaisesRegex(ValueError,'fixed current source: '+name):
                    self.check()
        finally:
            (self.root/name).write_bytes(current)

    def test_historical_yaml_build_restores_original_bytes_on_success_and_failure(self):
        import subprocess
        import hashlib
        name=d._NET11_GUARD_TEST_PROJECT
        raw=b'<Project>\n    <PackageReference Include="YamlDotNet" Version="16.3.0" />\n</Project>\n'
        patched=raw.replace(b'16.3.0',b'18.1.2')
        head='unit-baseline'
        root=Path(self.owner.name)/'baseline'
        target=root/name;target.parent.mkdir(parents=True);target.write_bytes(raw)
        def git(repo,*args):
            if args==('rev-parse','HEAD'):return (head+'\n').encode()
            if args==('show',head+':'+name):return raw
            if args in [('diff','--name-only'),('diff','--cached','--name-only')]:
                return b'' if target.read_bytes()==raw else name.encode()+b'\n'
            self.fail('unexpected metadata query: '+str(args))
        assets=target.parent/'obj'/'project.assets.json'
        def run(command,**kwargs):
            self.assertEqual(patched,target.read_bytes())
            self.assertNotIn('NuGetAudit=false',' '.join(command))
            assets.parent.mkdir(exist_ok=True);assets.write_text(json.dumps({'libraries':{'YamlDotNet/18.1.2':{}}}))
        with mock.patch.dict(d._YAML_BASELINE_PROJECT_BLOBS,{head:d.blob_bytes(raw)},clear=True), mock.patch.object(d,'metadata_git',side_effect=git):
            self.assertEqual(patched,d.baseline_yaml_overlay_bytes(raw,head))
            with self.assertRaisesRegex(ValueError,'historical test project identity'):
                d.baseline_yaml_overlay_bytes(raw+b' ',head)
            with mock.patch.object(d.subprocess,'run',side_effect=run) as commands:
                d.build_yaml_secured_baseline(root,True)
                self.assertEqual(2,commands.call_count)
                self.assertIn('--disable-build-servers',commands.call_args.args[0])
            self.assertEqual(raw,target.read_bytes())
            with mock.patch.object(d.subprocess,'run',side_effect=subprocess.CalledProcessError(1,['dotnet','restore'])):
                with self.assertRaises(subprocess.CalledProcessError):
                    d.build_yaml_secured_baseline(root)
            self.assertEqual(raw,target.read_bytes())
            def stale(command,**kwargs):
                self.assertEqual(patched,target.read_bytes())
                assets.write_text(json.dumps({'libraries':{'YamlDotNet/18.1.1':{}}}))
            with mock.patch.object(d.subprocess,'run',side_effect=stale):
                with self.assertRaisesRegex(ValueError,'exact resolved YamlDotNet'):
                    d.build_yaml_secured_baseline(root)
            self.assertEqual(raw,target.read_bytes())

    def test_baseline_security_workflows_change_only_the_frozen_build_pair(self):
        self.assertEqual(8,len(d._yaml_baseline_workflows))
        for name,row in d._yaml_baseline_workflows.items():
            with self.subTest(workflow=name):
                path=self.root/name
                active=path.read_bytes()
                current=self.before_upload(name, active)
                self.assertEqual(d.blob_bytes(current),row['current'])
                predecessor=current.replace(row['after'],row['before'],1)
                self.assertEqual(d.blob_bytes(predecessor),row['prior'])
                self.assertEqual(current.count(row['after']),1)
                self.assertNotIn(b'NuGetAudit=false',current)
                try:
                    path.write_bytes(active.replace(row['after'],row['before'],1))
                    with self.assertRaisesRegex(ValueError,'exact Supplier validation input|fixed current source'):
                        self.check()
                finally:
                    path.write_bytes(active)
        self.assertIs(False,self.check()['historicalYamlValidationSuccessor']['auditSuppressed'])

    def test_focused_roster_successor_keeps_all_28_original_ids_and_four_native_negatives(self):
        name='docs/procurement-focused-workflow-contract.json'
        old=d.parse(d.archived(self.root,name))
        active=d.parse(d.transformed(self.root,name))
        self.assertEqual(28,old['expectedCases'])
        self.assertEqual(32,active['expectedCases'])
        self.assertEqual(old['cases'],active['cases'][:28])
        self.assertEqual(4,len({row['id'] for row in active['cases'][28:]}))
        self.assertTrue(all('ActualAuthProgramJoin_RejectsUnreviewedAuditedOverlayChanges' in row['name'] for row in active['cases'][28:]))
        self.assertIs(False,self.check()['focusedRosterSuccessor']['productionEnrollmentProven'])

    def test_supplier_causal_contract_successor_binds_original_and_explicit_canonical_transform(self):
        name=d._SUPPLIER_CAUSAL_TEST
        old=d.archived(self.root,name)
        active=d.transformed(self.root,name)
        self.assertEqual(d.ORIGINAL[name],d.record(old))
        self.assertEqual(d._supplier_causal_test_successor['postimage'],d.record(self.before_upload(name, active)))
        self.assertIn(b'ecb05cbbd68717e415f69df2ac488c1d323b1da3',old)
        self.assertIn(b'AuditedDefaults = "2ae77236d9c61dbe25b77693e5fd46e9c1867b65"',active)
        self.assertIn(b'--build-yaml-secured-baseline',active)
        self.assertEqual(active,d.read(self.root,name))
        self.assertIs(False,self.check()['supplierCausalContractSuccessor']['productionEnrollmentProven'])

    def test_supplier_causal_contract_successor_refuses_stale_or_resealed_candidate(self):
        name=d._SUPPLIER_CAUSAL_TEST
        original=d.read(self.root,name)
        profile=self.profile()
        for invalid in (d.archived(self.root,name),original+b' '):
            with self.subTest():
                self.reseal(name,invalid)
                try:
                    with self.assertRaisesRegex(ValueError,'closed source profile|fixed current source'):
                        self.check()
                finally:
                    (self.root/name).write_bytes(original)
                    self.git_rows[name]='100644 blob '+d.blob_bytes(original)
                    self.save(profile)

    def test_supplier_causal_contract_successor_refuses_resealed_historical_archive(self):
        name=d._SUPPLIER_CAUSAL_TEST
        path=d.ARCHIVES[name]['archive']
        original=d.read(self.root,path)
        self.reseal(path,original+b' ')
        with self.assertRaisesRegex(ValueError,'immutable predecessor'):
            self.check()

    def test_metrics_runtime_preserves_exact_exporter_and_preimage(self):
        name=d._MVC_SECURITY_PROJECT
        current=d.read(self.root,name)
        pin=b'    <PackageReference Include="OpenTelemetry.Exporter.Prometheus.AspNetCore" Version="[1.19.1-beta.1]" />\n'
        self.assertEqual(1,current.count(pin))
        previous=current.replace(pin,b'',1)
        self.assertEqual(d._MVC_SECURITY_AFTER,d.blob_bytes(previous))
        self.assertEqual(d.blob_bytes(current),d.dependency_runtime_blob(name,d.ORIGINAL[name]['gitBlob']))
        self.assertEqual(current,d.transformed(self.root,name))
        with self.assertRaisesRegex(ValueError,'exact dependency preimage'):
            d.dependency_runtime_blob(name,d._MVC_SECURITY_AFTER)
        try:
            for bad in (previous,current.replace(b'[1.19.1-beta.1]',b'1.19.1-beta.1')):
                (self.root/name).write_bytes(bad)
                with self.assertRaisesRegex(ValueError,'fixed current source: '+name):
                    self.check()
        finally:
            (self.root/name).write_bytes(current)

    def test_metrics_regression_requires_exact_source_and_head(self):
        name='Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementMetricsHttpTests.cs'
        current=d.read(self.root,name)
        def blob(root,path):return d.blob_bytes(d.read(root,path))
        def git(root,*cmd):return (self.git_rows[cmd[-1].split(':',1)[1]].split()[-1]+'\n').encode()
        self.assertIn(name,d.require_native_compiled_test_successors(self.root,blob,git))
        head=self.git_rows[name]
        try:
            self.git_rows[name]='100644 blob '+'0'*40
            with self.assertRaisesRegex(ValueError,'exact metrics compiled test source and HEAD'):
                d.require_native_compiled_test_successors(self.root,blob,git)
            self.git_rows[name]=head
            (self.root/name).write_bytes(current+b' ')
            with self.assertRaisesRegex(ValueError,'exact metrics compiled test source and HEAD'):
                d.require_native_compiled_test_successors(self.root,blob,git)
        finally:
            (self.root/name).write_bytes(current)
            self.git_rows[name]=head

    def test_mvc_security_successor_keeps_exact_runtime_and_historical_inputs(self):
        name=d._MVC_SECURITY_PROJECT
        self.assertEqual(d.blob_bytes(d._metrics_previous_transform(self.root,name)),d._MVC_SECURITY_AFTER)
        self.assertEqual(d.dependency_runtime_blob(name,d.ORIGINAL[name]['gitBlob']),d._METRICS_PROJECT_GIT_BLOB)
        with self.assertRaisesRegex(ValueError,'exact dependency preimage'):
            d.dependency_runtime_blob(name,d._MVC_SECURITY_BEFORE)
        self.assertIn(b'Microsoft.AspNetCore.Mvc.NewtonsoftJson" Version="10.0.16',d.read(self.root,name))
        self.assertEqual(d.record(d.archived(self.root,name)),d.ORIGINAL[name])
        original=d.read(self.root,name)
        try:
            (self.root/name).write_bytes(original.replace(b'Microsoft.AspNetCore.Mvc.NewtonsoftJson" Version="10.0.16',
                                                         b'Microsoft.AspNetCore.Mvc.NewtonsoftJson" Version="10.0.17'))
            with self.assertRaisesRegex(ValueError,'fixed current source: '+name):
                self.check()
        finally:
            (self.root/name).write_bytes(original)

    def test_compiled_roster_adds_only_four_exact_candidates(self):
        expected={
            'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementAddressAndFileCreateLiteralSourceTests.cs',
            'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementChildLifecycleTests.cs',
            'Legacy.Maliev.ProcurementService.Tests/Integration/PurchaseOrderFileBucketWriteGuardTests.cs',
            'Legacy.Maliev.ProcurementService.Tests/Workflows/SupplierAddressCausalWorkflowTests.cs',
        }
        def blob(root,path):return d.blob_bytes(d.read(root,path))
        def git(root,*cmd):return (blob(root,cmd[-1].split(':',1)[1])+'\n').encode()
        previous=expected | {d._RAW_KES_TEST,d._PUBLISH_PERMISSION_TEST}
        self.assertEqual(d._metrics_previous_compiled(self.root,blob,git),previous)
        self.assertEqual(d.require_native_compiled_test_successors(self.root,blob,git),previous | {d._METRICS_TEST})
        for name in expected:
            with self.subTest(path=name):
                original=d.read(self.root,name)
                try:
                    (self.root/name).write_bytes(d.archived(self.root,name))
                    failure = ('exact UTF-16 URI native compiled test source and HEAD'
                               if name == d._UTF16_URI_TEST else 'exact native compiled test source and HEAD')
                    with self.assertRaisesRegex(ValueError,failure):
                        d.require_native_compiled_test_successors(self.root,blob,git)
                finally:
                    (self.root/name).write_bytes(original)

    def test_native_focused_callers_request_the_reviewed_sdk(self):
        paths=set(d._defaults_restore_checkout_roster) | {
            '.github/workflows/procurement-auth-program-validation.yml',
            '.github/workflows/procurement-auth-program-audited-defaults.yml',
        }
        sdk=b'          dotnet-version: 11.0.101\n'
        self.assertEqual(10,len(paths))
        for name in sorted(paths):
            with self.subTest(path=name):
                current=d.read(self.root,name)
                self.assertEqual(1,current.count(sdk+b"          use-local-maliev-dependencies: 'true'\n"))
                self.assertEqual(1,current.count(b'dotnet-version:'))
                requested=current
                if name in d._defaults_restore_checkout_roster:
                    self.assertTrue(current.endswith(d._SDK_STEP))
                    requested=current[:-len(d._SDK_STEP)]
                old=requested.replace(sdk,b'',1)
                historical = self.before_upload(name, current)
                if name in d._defaults_restore_checkout_roster:
                    historical = historical[:-len(d._SDK_STEP)]
                self.assertEqual((d.blob_bytes(historical.replace(sdk,b'',1)), d.blob_bytes(historical)),
                                 d._focused_sdk_workflows[name])
                profile=self.profile()
                head=self.git_rows[name]
                try:
                    self.reseal(name,old)
                    with self.assertRaises(ValueError):
                        self.check()
                finally:
                    (self.root/name).write_bytes(current)
                    self.git_rows[name]=head
                    self.save(profile)

    def test_focused_sdk_matches_the_validated_project_and_resolver(self):
        import json
        import subprocess
        path=self.root/'scripts/verify_focused_sdk.py'
        spec=importlib.util.spec_from_file_location('_focused_sdk',path)
        probe=importlib.util.module_from_spec(spec)
        spec.loader.exec_module(probe)
        host=self.root/'host/dotnet'
        graph=self.root/'host/sdk/11.0.101/PortableRuntimeIdentifierGraph.json'
        graph.parent.mkdir(parents=True)
        graph.touch()
        host.touch()
        for project in (probe.SERVICE,probe.AUTH):
            with self.subTest(project=project):
                output=(self.root/project).parent/'obj/project.assets.json'
                output.parent.mkdir(parents=True,exist_ok=True)
                framework={'runtimeIdentifierGraphPath':str(graph)}
                assets={'restore':{'projectPath':str(self.root/project)},'frameworks':{'net11.0':framework}}
                def write():output.write_text(json.dumps({'project':assets}))
                write()
                with mock.patch.object(probe.shutil,'which',return_value=str(host)), \
                     mock.patch.object(probe.subprocess,'run') as run, mock.patch('builtins.print') as log:
                    run.return_value.stdout='11.0.101\n'
                    probe.require_focused_sdk(project)
                    run.assert_called_once_with([str(host),'--version'],cwd=self.root,timeout=10,
                                                capture_output=True,text=True,check=True)
                    log.assert_called_once()
                    log.reset_mock()
                    run.return_value.stdout='11.0.100\n'
                    with self.assertRaisesRegex(ValueError,'Unexpected SDK selected'):
                        probe.require_focused_sdk(project)
                    run.side_effect=subprocess.TimeoutExpired('dotnet',10)
                    with self.assertRaises(subprocess.TimeoutExpired):
                        probe.require_focused_sdk(project)
                    run.reset_mock()
                    framework['runtimeIdentifierGraphPath']=str(graph).replace('11.0.101','11.0.100')
                    write()
                    with self.assertRaisesRegex(ValueError,'restore SDK graph'):
                        probe.require_focused_sdk(project)
                    framework['runtimeIdentifierGraphPath']=str(graph)
                    assets['restore']['projectPath']=str(self.root/'other.csproj')
                    write()
                    with self.assertRaisesRegex(ValueError,'focused project'):
                        probe.require_focused_sdk(project)
                    run.assert_not_called()
                    log.assert_not_called()

    def test_defaults_restore_updates_exact_validation_checkouts_only(self):
        self.assertEqual(len(d._defaults_restore_checkout_roster), 8)
        for path, entry in d._defaults_restore_checkout_roster.items():
            with self.subTest(path=path):
                original=d.archived(self.root,path)
                result=d.transformed(self.root,path)
                self.assertEqual(result,d.read(self.root,path))
                sdk=b'          dotnet-version: 11.0.101\n'
                self.assertEqual(1,result.count(sdk))
                self.assertTrue(result.endswith(d._SDK_STEP))
                result=self.before_upload(path, result)[:-len(d._SDK_STEP)].replace(sdk,b'',1)
                self.assertEqual(d.record(result),entry['postimage'])
                self.assertEqual(result.replace(d._defaults_restore_secured_checkout,
                                                d._defaults_restore_legacy_checkout),original)
                self.assertEqual(original.count(d._defaults_restore_legacy_checkout),1)
                self.assertEqual(result.count(d._defaults_restore_secured_checkout),1)
        for filename in ('publish-image','procurement-auth-program-validation',
                         'procurement-pagination-source-qualification','procurement-supplier-address-causal-validation'):
            self.assertNotIn(f'.github/workflows/{filename}.yml',d._defaults_restore_checkout_roster)

    def before_setup(self, name, current):
        if name not in d._SETUP_PAIRS:
            return current
        previous = d._previous_setup(name, current)
        if name == '.github/workflows/commerce-source-intake.yml':
            old = b'actions/setup-python@5fda3b95a4ea91299a34e894583c3862153e4b97'
            new = b'actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0'
        else:
            old = b'actions/setup-dotnet@a98b56852c35b8e3190ac28c8c2271da59106c68'
            new = b'actions/setup-dotnet@0f4a354dd5547a28c70b7853dbd95d5b67886e73'
        self.assertEqual(previous.count(old), 2 if name in d._dual_sdk_workflows else 1)
        self.assertEqual(previous.replace(old, new), current)
        return previous

    def test_setup_pins_keep_sdk_order_historical_sources_and_disable_execution(self):
        profile = self.check()
        self.assertEqual(31, profile['schemaVersion'])
        self.assertIs(False, profile['executionGranted'])
        self.assertIs(False, profile['sdkGranted'])
        self.assertIs(False, profile['runtimeQualified'])
        paths = set(d._dual_sdk_workflows) | set(d._UPLOAD_DIRECT) | {
            d._CENTRAL_WORKFLOW, d._CENTRAL_CONTRACT, d._SUPPLIER_CAUSAL_TEST,
            '.github/workflows/procurement-supplier-address-audited-defaults.yml',
            '.github/workflows/procurement-supplier-address-causal-validation.yml',
        }
        self.assertEqual(paths, set(d._SETUP_PAIRS))
        with d.historical_view(self.root) as historical:
            for name in sorted(paths):
                with self.subTest(path=name):
                    previous = self.before_setup(name, d.read(self.root, name))
                    if name in d.TRANSFORMS:
                        self.assertEqual(previous, d._setup_previous_transform(self.root, name))
                    elif name in d._UPLOAD_DIRECT:
                        self.assertEqual(d.ORIGINAL[name], d.record(d._previous_upload(name, previous)))
                    else:
                        self.assertEqual('91a9990a11c24e4fe4a327b4c6f530bd588db770', d.blob_bytes(previous))
                    if name in d.ORIGINAL:
                        self.assertEqual(d.ORIGINAL[name], d.record(d.read(historical, name)))

    def test_setup_rejects_resealed_stale_partial_and_edited_sources(self):
        saved = self.profile()
        for name in d._SETUP_PAIRS:
            with self.subTest(path=name):
                current = d.read(self.root, name)
                previous = self.before_setup(name, current)
                head = self.git_rows[name]
                try:
                    self.git_rows[name] = '100644 blob ' + d.blob_bytes(previous)
                    with self.assertRaisesRegex(ValueError, 'current working/HEAD source differs'):
                        self.check()
                    variants = [previous, current + b'\n']
                    if name in d._dual_sdk_workflows:
                        old, new = d._SETUP_DOTNET
                        variants.extend([current.replace(new, old, 1), previous.replace(old, new, 1)])
                    for invalid in variants:
                        self.reseal(name, invalid)
                        with self.assertRaises(ValueError):
                            self.check()
                finally:
                    (self.root / name).write_bytes(current)
                    self.git_rows[name] = head
                    self.save(saved)

    def before_upload(self, name, current):
        current = self.before_setup(name, current)
        if name not in d._UPLOAD_PAIRS:
            return current
        previous = d._previous_upload(name, current)
        pin = (b'actions/upload-artifact@043fb46d1a93c77aae656e7c1c64a875d1fc6a0a'
               if name.endswith('/procurement-health-aliases.yml') else
               b'actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02')
        latest = b'actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9'
        self.assertEqual(previous.count(pin), 1)
        self.assertEqual(previous.replace(pin, latest, 1), current)
        return previous

    def test_upload_change_keeps_exact_workflows_and_historical_checkout(self):
        profile = self.check()
        self.assertEqual(30, d._setup_previous_profile(self.root)['schemaVersion'])
        self.assertEqual(31, profile['schemaVersion'])
        self.assertEqual(len(d._UPLOAD_PAIRS), 12)
        self.assertIn(d._SUPPLIER_CAUSAL_TEST, d._UPLOAD_PAIRS)
        self.assertEqual(len(d.ARCHIVES), 58)
        with d.historical_view(self.root) as historical:
            for name in d._UPLOAD_PAIRS:
                current = d.read(self.root, name)
                previous = self.before_upload(name, current)
                if name in d._UPLOAD_DIRECT:
                    self.assertEqual(d.ORIGINAL[name], d.record(previous))
                else:
                    self.assertEqual(previous, d._upload_previous_transform(self.root, name))
                self.assertEqual(d.ORIGINAL[name], d.record(d.read(historical, name)))

    def test_upload_change_rejects_resealed_old_pin_or_extra_edits_and_stale_head(self):
        saved = self.profile()
        for name in d._UPLOAD_PAIRS:
            with self.subTest(path=name):
                current = d.read(self.root, name)
                previous = self.before_upload(name, current)
                head = self.git_rows[name]
                try:
                    self.git_rows[name] = '100644 blob ' + d.blob_bytes(previous)
                    with self.assertRaisesRegex(ValueError, 'current working/HEAD source differs'):
                        self.check()
                    for invalid in (previous, current.replace(d._UPLOAD_TARGET, d._UPLOAD_PAIRS[name][2], 1),
                                    current.replace(d._UPLOAD_TARGET, b'actions/upload-artifact@v7'),
                                    current + b'\n'):
                        self.reseal(name, invalid)
                        with self.assertRaises(ValueError):
                            self.check()
                finally:
                    (self.root / name).write_bytes(current)
                    self.git_rows[name] = head
                    self.save(saved)

    def test_compiled_uri_fixture_rejects_stale_head(self):
        name = d._UTF16_URI_TEST
        def blob(root,path):return d.blob_bytes(d.read(root,path))
        def git(root,*cmd):
            path=cmd[-1].split(':',1)[1]
            result=d._utf16_uri_archive['gitBlob'] if path == name else blob(root,path)
            return (result+'\n').encode()
        with self.assertRaisesRegex(ValueError,'exact UTF-16 URI native compiled test source and HEAD'):
            d.require_native_compiled_test_successors(self.root,blob,git)

    def test_candidate_guard_successor_hooks_cannot_be_resealed(self):
        bindings=(
            (d._net11_guard_successor,
             b'dependency_runtime_blob(TEST_PROJECT, manifest["joinTestProject"]["gitBlob"])',
             b'manifest["joinTestProject"]["gitBlob"]'),
            (d._net11_auth_guard_hooks,
             b'from procurement_dependency_consumer import current_workflow_binding',
             b'from procurement_artifact_transport_consumer import current_workflow_binding'),
        )
        for roster,source,replacement in bindings:
            for name in roster:
                with self.subTest(path=name,source=source):
                    current=d.read(self.root,name)
                    profile=self.profile()
                    head=self.git_rows[name]
                    self.assertEqual(current.count(source),1)
                    bad=current.replace(source,replacement,1)
                    try:
                        (self.root/name).write_bytes(bad)
                        with self.assertRaisesRegex(ValueError,'fixed current source: '+name):
                            self.check()
                        self.reseal(name,bad)
                        with self.assertRaisesRegex(ValueError,'closed source profile/false grants'):
                            self.check()
                    finally:
                        (self.root/name).write_bytes(current)
                        self.git_rows[name]=head
                        self.save(profile)
                    self.assertNotEqual(d.archived(self.root,name),current)

    def test_new_transform_paths_reject_resealed_working_edits_and_wrong_head(self):
        for path in sorted(d._net11_archives):
            with self.subTest(path=path):
                original=d.read(self.root,path);profile=self.profile();head=self.git_rows[path]
                try:
                    self.reseal(path,original+b' ')
                    with self.assertRaises(ValueError):self.check()
                finally:
                    (self.root/path).write_bytes(original);self.git_rows[path]=head;self.save(profile)
                try:
                    self.git_rows[path]='100644 blob '+'0'*40
                    with self.assertRaisesRegex(ValueError,'current working/HEAD source differs'):
                        self.check()
                finally:
                    self.git_rows[path]=head

    def test_net11_current_inventory_does_not_relax_predecessor(self):
        previous={path:'100644 blob '+row['before'] for path,row in d.DEPENDENCIES.items()}
        previous.update({path:'100644 blob '+pair[0] for path,pair in d._net11_consumer_map_successor.items()})
        previous.update({f'untouched-{i}':'100644 blob '+'3'*40 for i in range(67)})
        candidate=d.dependency_consumer_inputs(previous)
        self.assertEqual(set(previous),set(candidate))
        self.assertEqual(74,len(candidate))
        for path,(before,after) in d._net11_consumer_map_successor.items():
            self.assertEqual('100644 blob '+after,candidate[path])
            for reject in (None,'100644 blob '+after,'100644 blob '+'0'*40,'100755 blob '+before):
                changed=dict(previous)
                if reject is None:changed.pop(path)
                else:changed[path]=reject
                with self.assertRaises(ValueError):d.dependency_consumer_inputs(changed)

    def test_all_six_actual_current_binding_layers(self):
        self.check()
        for lane,contract in LANES.items():
            with self.subTest(lane=lane):
                guard=self.module(lane);manifest=d.parse(d.read(self.root,'docs/'+contract))
                actual=lambda root,p:d.blob_bytes(d.read(root,p))
                guard.blob=actual
                if hasattr(guard,'require_runtime_postimages'):guard.require_runtime_postimages(self.root,manifest)
                else:
                    expected=guard.supplier_parent_audit_consumer_inputs(guard.supplier_mutation_consumer_inputs(guard.address_consumer_inputs(manifest['reviewedInputs'])))
                    current=d.dependency_consumer_inputs(expected)
                    self.assertEqual(74,len(current))
                    for path,value in current.items():self.assertEqual(value.split()[-1],d.canonical_blob(path,d.read(self.root,path)))
                    api=guard.BUILD_PROJECT
                    self.assertEqual(d.DEPENDENCIES[api]['after'],d.dependency_runtime_blob(api,manifest['buildProject']['gitBlob']))
                runtime=d.require_dependency_runtime(self.root,actual,self.git)
                self.assertEqual({
                    'Legacy.Maliev.ProcurementService.Api/Dockerfile',
                    'Legacy.Maliev.ProcurementService.Application/Legacy.Maliev.ProcurementService.Application.csproj',
                    'Legacy.Maliev.ProcurementService.Data/Legacy.Maliev.ProcurementService.Data.csproj',
                    'Legacy.Maliev.ProcurementService.Domain/Legacy.Maliev.ProcurementService.Domain.csproj',
                },runtime)
                project='Legacy.Maliev.ProcurementService.Tests/Legacy.Maliev.ProcurementService.Tests.csproj'
                self.assertNotIn(project,runtime)
                binding=manifest.get('candidateJoinTestProject',manifest.get('joinTestProject'))
                if binding is not None:
                    self.assertEqual(actual(self.root,project),d.dependency_runtime_blob(project,binding['gitBlob']))
                if hasattr(guard,'require_script_bindings'):
                    # Original function also queries rev-parse; use a bounded
                    # pure fixture callback for those exact paths, not real HEAD.
                    def query(root,*args):
                        if args[:1]==('rev-parse',):return (self.git_rows[args[1][5:]].split()[-1]+'\n').encode()
                        return self.git(root,*args)
                    guard.git=query;guard.require_script_bindings(self.root,manifest)

    def test_auth_actual_current_consumer_equality(self):
        path=self.root/'scripts/verify-procurement-auth-program.py'
        spec=importlib.util.spec_from_file_location('_dependency_auth',path);guard=importlib.util.module_from_spec(spec);spec.loader.exec_module(guard)
        manifest=d.parse(d.read(self.root,'tools/ProcurementAuthProgram.Tests/public-graph-supplier-omitted-size.json'))
        producer=manifest['intentionalSourceChanges']['reviewedInputs']
        binding=guard.require_consumer_binding(manifest);expected=dict(producer)
        for name,row in binding['changedInputs'].items():expected[name]=row['reviewedMetadata']
        expected=guard.supplier_parent_audit_consumer_inputs(guard.supplier_mutation_consumer_inputs(guard.address_consumer_inputs(guard.observation_consumer_inputs(expected))))
        current=d.dependency_consumer_inputs(expected)
        current[guard.HEALTH_ALIAS_RUNTIME if hasattr(guard,'HEALTH_ALIAS_RUNTIME') else 'Legacy.Maliev.ProcurementService.Api/Controllers/LegacyProcurementHealthController.cs']='100644 blob 4d81008ab101f21125dc4c6da7146453cc343bbf'
        guard.require_consumer_inputs(current,producer,manifest)
        changed=dict(current);changed['Directory.Build.props']='100644 blob '+'0'*40
        with self.assertRaises(ValueError):guard.require_consumer_inputs(changed,producer,manifest)

    def test_authenticated_historical_view_is_removed(self):
        with d.historical_view(self.root) as view:
            for name in d.TRANSFORMS:self.assertEqual(d.archived(self.root,name),(view/name).read_bytes())
        self.assertFalse(view.exists())

    def test_stale_dependency_file_even_after_reseal_is_refused(self):
        path='Directory.Build.props';self.reseal(path,d.archived(self.root,path))
        with self.assertRaises(ValueError):self.check()

    def test_unreviewed14_version_reseal_is_refused(self):
        path='Directory.Build.props'
        before=d.read(self.root,path); after=before.replace(b'10.0.15',b'10.0.14')
        self.assertNotEqual(before,after,'The negative case must actually change the active version')
        self.reseal(path,after)
        with self.assertRaises(ValueError):self.check()

    def test_removed_explicit_api_reference_is_refused(self):
        path='Legacy.Maliev.ProcurementService.Api/Legacy.Maliev.ProcurementService.Api.csproj'
        before=d.read(self.root,path)
        expected=b'    <PackageReference Include="Microsoft.EntityFrameworkCore" Version="10.0.15" />\n'
        self.assertEqual(before.count(expected),1,'Exactly one explicit reference must be removed')
        self.reseal(path,before.replace(expected,b'',1))
        with self.assertRaises(ValueError):self.check()

    def test_changed_runtime_or_producer_graph_is_refused(self):
        for path in ['Legacy.Maliev.ProcurementService.Api/Program.cs','tools/ProcurementAuthProgram.Tests/public-graph-supplier-omitted-size.json']:
            raw=d.read(self.root,path);self.reseal(path,raw+b' ')
            with self.assertRaises(ValueError):self.check()
            (self.root/path).write_bytes(raw)

    def test_changed_original_manifest_or_existing_consumer_is_refused(self):
        for path in ['docs/procurement-metadata-identity-contract.json','scripts/procurement_artifact_transport_consumer.py','scripts/procurement_address_null_consumer.py']:
            raw=d.read(self.root,path);self.reseal(path,raw+b' ')
            with self.assertRaises(ValueError):self.check()
            (self.root/path).write_bytes(raw)

    def test_changed_hook_assertion_or_baseline_is_refused(self):
        path='scripts/prepare-metadata-identity-baseline.py';self.reseal(path,d.read(self.root,path).replace(b'"Wrong immutable source baseline"',b'"Changed baseline"'))
        # Use a guaranteed byte change even if this spelling changes upstream.
        self.reseal(path,d.read(self.root,path)+b'\n# removed assertion\n')
        with self.assertRaises(ValueError):self.check()

    def test_archive_reseal_is_refused(self):
        path=next(iter(d.ARCHIVES.values()))['archive'];self.reseal(path,d.read(self.root,path)+b' ')
        with self.assertRaises(ValueError):self.check()

    def test_consistently_resealed_loaded_helper_is_refused(self):
        self.reseal(d.MODULE,d.read(self.root,d.MODULE)+b'\n')
        with self.assertRaisesRegex(ValueError,'loaded dependency verifier changed'):self.check()

    def test_resealed_new_controls_are_refused(self):
        self.reseal(d.CONTROLS,d.read(self.root,d.CONTROLS)+b'\n')
        with self.assertRaises(ValueError):self.check()

    def test_false_grant_types_and_duplicate_keys(self):
        profile=self.profile()
        for value in [True,0]:
            bad=copy.deepcopy(profile);bad['sdkGranted']=value;self.save(bad)
            with self.assertRaises(ValueError):self.check()
        self.save(profile);path=self.root/d.PROFILE;raw=path.read_bytes();path.write_bytes(b'{"schemaVersion":1,'+raw.lstrip()[1:])
        with self.assertRaises(ValueError):self.check()

    def test_unknown_current_source_and_wrong_head_are_refused(self):
        self.git_rows['unknown.cs']='100644 blob '+'0'*40
        with self.assertRaises(ValueError):self.check()
        self.git_rows.pop('unknown.cs');self.git_rows['Directory.Build.props']='100644 blob '+'0'*40
        with self.assertRaises(ValueError):self.check()

    def test_actual_working_file_change_without_reseal_is_refused(self):
        (self.root/'Directory.Build.props').write_bytes(b'changed')
        with self.assertRaises(ValueError):self.check()

    def test_hardlink_refused(self):
        import os
        os.link(self.root/'Directory.Build.props',self.root/'same-source')
        with self.assertRaises(ValueError):d.read(self.root,'Directory.Build.props')

    def test_baseline_values_cannot_use_current_dependency_adapter(self):
        path='Legacy.Maliev.ProcurementService.Api/Legacy.Maliev.ProcurementService.Api.csproj'
        with self.assertRaises(ValueError):d.dependency_runtime_blob(path,'bd8fdadcbee41805eedd7a43c6eb8a02099e17d7')
        for script in [p for p in d.TRANSFORMS if '/prepare-' in p]:
            raw=d.read(self.root,script).decode()
            self.assertNotIn('dependency_runtime_blob(path, binding["gitBlob"])',raw)
            def baseline_calls(data):
                return [ast.dump(node,include_attributes=False) for node in ast.walk(ast.parse(data)) if isinstance(node,ast.Call)
                    and isinstance(node.func,ast.Name) and node.func.id in ('blob','git','read_bounded','tracked_inputs') and node.args
                    and any(isinstance(n,ast.Name) and n.id=='baseline' for n in ast.walk(node.args[0]))]
            self.assertEqual(baseline_calls(d.archived(self.root,script)),baseline_calls(raw))

    def test_actual_po_acquisition_and_all_eleven_restorations(self):
        path=self.root/'scripts/verify-po-header-hosted-red.py'
        spec=importlib.util.spec_from_file_location('_dependency_po',path);guard=importlib.util.module_from_spec(spec);spec.loader.exec_module(guard)
        contract=d.parse(d.read(self.root,'docs/procurement-po-header-hosted-red-contract.json'))
        def query(root,*args):
            if args==('rev-parse','HEAD'):return b'unit-head\n'
            if args==('status','--porcelain','--untracked-files=no'):return b''
            if args[:1]==('rev-parse',):return (self.git_rows[args[1][5:]].split()[-1]+'\n').encode()
            if args[:1]==('show',):return d.read(root,args[1][5:])
            return self.git(root,*args)
        guard.git=query
        sources=guard.candidate_sources(self.root,contract)
        self.assertEqual(11,len(sources))
        program=contract['baseline']['programPath'];absent=contract['baseline']['absentPath']
        (self.root/program).write_bytes(b'unit baseline replacement');(self.root/absent).unlink()
        evidence=Path(self.owner.name)/'evidence';evidence.mkdir()
        guard.restore(self.root,contract,sources,evidence,'unit-head')
        restored=d.parse((evidence/'restoration.json').read_bytes())
        self.assertEqual(11,len(restored['restored']))
        api='Legacy.Maliev.ProcurementService.Api/Legacy.Maliev.ProcurementService.Api.csproj'
        tests='Legacy.Maliev.ProcurementService.Tests/Legacy.Maliev.ProcurementService.Tests.csproj'
        self.assertEqual(set(contract['candidateBindings']),set(restored['restored']))
        for name in (api,tests):
            self.assertEqual(d.record(d.read(self.root,name))['sha256'],restored['restored'][name]['sha256'])
        for name in ['Directory.Build.props','Legacy.Maliev.ProcurementService.Data/Legacy.Maliev.ProcurementService.Data.csproj',tests]:
            raw=d.read(self.root,name);(self.root/name).write_bytes(raw+b' ')
            with self.assertRaises(ValueError):guard.restore(self.root,contract,sources,evidence,'unit-head')
            (self.root/name).write_bytes(raw)

if __name__=='__main__':unittest.main()
