"""Closed ordinary EF13 consumer; historical graphs and capabilities stay unchanged."""
import atexit
import ctypes
import contextlib
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import tempfile
import time

# BEGIN CLOSED CONSTANTS
MAIN = 'ebf0b2d77c5afde5844fdecdbb7dc53adf77393f'
MAIN_TREE = "8c9cd5a55f112b45eeae889d225cd6c2a63225b1"
ORIGINAL = {'.dockerignore': {'bytes': 335,
                   'gitBlob': '93eb303fe856a3343eccd4a5f81ed67e5b3319da',
                   'sha256': '9dcff9fae6bd9b9bbf1f4ea9593407a8ae5f2191951c46bfebde2e21a2ad5101'},
 '.gitattributes': {'bytes': 39,
                    'gitBlob': 'eb143e5370a2461f96f4610df1f6e30828c5639f',
                    'sha256': '91c171a7f4e295966f6e40aba83b0a11a56b4c99b59b9c55fcf54f15df207bc0'},
 '.github/dependabot.yml': {'bytes': 1189,
                            'gitBlob': 'fdb8f2d01a6ba1344f9cc7336055d049e2338ea3',
                            'sha256': '00c0921059adb3657db22507ce2df29e37505fbfebbe7992b9dc697630c384de'},
 '.github/workflows/_build-and-test.yml': {'bytes': 10563,
                                           'gitBlob': '362019e8979fd6268c439d9be724cb51fe7eb6ef',
                                           'sha256': '426f4a7e5b36a52f23b6799860b3115605af51e567659289ac27c13c982af1ad'},
 '.github/workflows/ci-develop.yml': {'bytes': 247,
                                      'gitBlob': 'c1bf874ecf39eab2864889fb4f2d8b38d1017bb0',
                                      'sha256': '55438892e1be3a3f5ff3e3e96aa69d74fc50884f1f465ce0ef1bc7e733ff825f'},
 '.github/workflows/ci-main.yml': {'bytes': 241,
                                   'gitBlob': '56aa263726fd6b3f767e4044c9037b0c7b54d7d5',
                                   'sha256': '4a5aeebe5da345b1fd15ff1a81197914a8bcd2fdb4c478bf04166ceeca273892'},
 '.github/workflows/ci-staging.yml': {'bytes': 246,
                                      'gitBlob': 'a069e91ab4fbd614302a6a1f73e1182a181ebb2c',
                                      'sha256': '5436292ba9523f34ca9f3801fdd674ed6e7d18b4e4d6e0b72bdb9c2d2fa1c1cd'},
 '.github/workflows/commerce-source-intake.yml': {'bytes': 2917,
                                                  'gitBlob': '6ec8c5005e07828aefb9f40d0c9f34e9e301fb80',
                                                  'sha256': '43b2464293f55f96d8a6e067119709f773df7aca7664e9387d3019940d414ab0'},
 '.github/workflows/pr-validation.yml': {'bytes': 293,
                                         'gitBlob': '49b784875dd9275866012396c3ff51a0b1f9dee2',
                                         'sha256': '8645e3bae51218b468c15c026360f8b2befd29813236e10d30def30bcee68cff'},
 '.github/workflows/procurement-auth-program-validation.yml': {'bytes': 3584,
                                                               'gitBlob': 'a1e63d16116e2468653845640b5cbb21177c6d48',
                                                               'sha256': '00532d335b48d1ef8c7c08cd567c11d13569f7816394ba9f67ac3bce2f6d843d'},
 '.github/workflows/procurement-defaults-owner-deadline.yml': {'bytes': 2267,
                                                               'gitBlob': '3559f1e7f466231ed569123e8ffd0e8a77b08f70',
                                                               'sha256': '2256f685463e4496a53bb1cb5f9e43542db75b209f0c095d489b874b39e12632'},
 '.github/workflows/procurement-file-metadata-binding.yml': {'bytes': 5370,
                                                             'gitBlob': 'a69ec42ad7ca662ed8cbe47b10109ddb30b87ca3',
                                                             'sha256': '4bd915baad206cfce16b7ac43e7dadb815bc5f6b89ed61421a4f4b068595f2f0'},
 '.github/workflows/procurement-header-ignored-fields.yml': {'bytes': 6482,
                                                             'gitBlob': '4bfecc0451accbf0a32e0b1a376a200a23dc90f5',
                                                             'sha256': '2a5a1d6d8c9ccb57c5adcc7083b2be34127a49e7588ed0cc7c2fad19c86c05db'},
 '.github/workflows/procurement-health-aliases.yml': {'bytes': 2480,
                                                      'gitBlob': 'c3e8a65839f44d60a291e2ab64fb423567a24309',
                                                      'sha256': 'a0cb07d8d265fe77b5cd99dea9204ca3a71159ea7e9a85c0054bbb247cceb51f'},
 '.github/workflows/procurement-lifecycle-focused-validation.yml': {'bytes': 2794,
                                                                    'gitBlob': '52df14a3f6905b7e6443ad490dbe46ab81d90e91',
                                                                    'sha256': '72026b3271e795fe5a24743af6563c8a60f6c9fd0d83b9db8e90467ddd10df8f'},
 '.github/workflows/procurement-literal-boundaries.yml': {'bytes': 2336,
                                                          'gitBlob': '0b03662ff4013dbca4abf49ed699360b0d0af321',
                                                          'sha256': 'b22d5a102487b0f698e6f86a6b1a8f0c01310548b7eee29cd3b22b74e87df731'},
 '.github/workflows/procurement-master-query-validation.yml': {'bytes': 2536,
                                                               'gitBlob': 'e9f8e78bd38746094a18210c8b4a7f592bb5c7fb',
                                                               'sha256': 'ee72aad2b4e66a0cbcc075a396089178319ca50df2246e2283d959ca496ac0b8'},
 '.github/workflows/procurement-metadata-identity.yml': {'bytes': 6386,
                                                         'gitBlob': 'def71e595a946d1ff7a7fe74fcc0ba640916872f',
                                                         'sha256': '153d8b1b9491536ec4aa377c741c1efb42e1d7a381cbeaa42e8b0ee12762df2d'},
 '.github/workflows/procurement-metadata-ignored-audits.yml': {'bytes': 6559,
                                                               'gitBlob': '2a5864e3f15f97ffd6b8eb5335dda36cc575780e',
                                                               'sha256': 'f143836d95615d378e28c2c0e5ba58f5c976ddbbbe4f2e9026a30aa7b35a840c'},
 '.github/workflows/procurement-nullable-sort-source.yml': {'bytes': 2261,
                                                            'gitBlob': '800609ac83accd77b9834e3f785ce2fba06155ba',
                                                            'sha256': '6521a20c8e70b23c9e67b50313241571048eee0d5305de26ed867efed2a3bdfd'},
 '.github/workflows/procurement-pagination-source-qualification.yml': {'bytes': 9045,
                                                                       'gitBlob': '24ea85ab07b69908026e92f7444755ec0bc03671',
                                                                       'sha256': 'ad1a36921a70949aba42a3709c4391cadc1fc3e94425319c040f2029c40c96be'},
 '.github/workflows/procurement-string-boundaries.yml': {'bytes': 2546,
                                                         'gitBlob': 'a43e13c07060e107986960d07f191ef4ba409dc8',
                                                         'sha256': 'd9e7ec70b4644a14194b07c1b16011528416722d082e171b9a4eae82f15eec7b'},
 '.github/workflows/procurement-supplier-address-causal-validation.yml': {'bytes': 5018,
                                                                          'gitBlob': 'bb72c837b0c9f9e0f16e7e61167218313b1c867f',
                                                                          'sha256': '1631f3c161b4e5c982107db1c5685f7cf9c1ec2298ebac87b3b3d6591ecbcb93'},
 '.github/workflows/procurement-supplier-identity.yml': {'bytes': 6468,
                                                         'gitBlob': 'b85d9a641345b69e0e2cb2f006b80511ed6b45cc',
                                                         'sha256': '5761be7389a4eb085c84ae2eb9597c167c430c57106a919e733777765160aaa3'},
 '.github/workflows/procurement-supplier-ignored-audits.yml': {'bytes': 6575,
                                                               'gitBlob': '2a274d3e9c0272a76cdf5516e034a5b314ff2223',
                                                               'sha256': 'db4acafd90548d1c8f0a11dd14e9e8f0375a799a0b3f8c6976e98372c05f9ffa'},
 '.github/workflows/publish-image.yml': {'bytes': 1279,
                                         'gitBlob': '226d1c7964c798b2d5d2018bb6ec521212eb3090',
                                         'sha256': '1f8789e555794dd7f0785cc1086f1db71609a43a6fe47f60d14ee5267bc08482'},
 '.github/workflows/supplier-address-parent-audit-source.yml': {'bytes': 2410,
                                                                'gitBlob': '394e0d3efb74dce7b8a4a01794c32a429c560e4a',
                                                                'sha256': '01f42c76d6e5ca807fe9ea5a90e8bca5812d6fabd6fb0d5515e78b9549166038'},
 '.gitignore': {'bytes': 124,
                'gitBlob': '1669114d7fb2bda83281049aa9e624dc24627c4f',
                'sha256': '119830ec1543e7d524a8c24f1414cceb81c4db869b3e3fcf095f1dd29a48c61c'},
 'AGENTS.md': {'bytes': 1975,
               'gitBlob': 'e2ffb807c7309a0499b91dd28db71dfb0e6774d0',
               'sha256': '075322946439684a0d368d1fbcff2694f160fa7cd19ecbb0f38be35a8f32ca75'},
 'Directory.Build.props': {'bytes': 515,
                           'gitBlob': 'b47c8d23651f11ea8366bb63f4520fb8de6c6df3',
                           'sha256': 'b03b93e505f9bd0f5d396c5041d9b35d6cfccb454384ba8151e55e05edf45083'},
 'Legacy.Maliev.ProcurementService.Api/Authorization/ProcurementIamComposition.cs': {'bytes': 4660,
                                                                                     'gitBlob': '1bad18d6797295124d84083ba7f5e93276124c1e',
                                                                                     'sha256': '730e0cfde2314b27403f3ed15e653d4436b06e268070b134e93e198ca9ba3d34'},
 'Legacy.Maliev.ProcurementService.Api/Authorization/ProcurementPermissions.cs': {'bytes': 3010,
                                                                                  'gitBlob': '58a5a184edc50559048dd4b0329b80b5a6a57b5f',
                                                                                  'sha256': '4af69a3b4f4c5ab015ac861370ab0d2064503e26432dd19f5011b9a802a59abb'},
 'Legacy.Maliev.ProcurementService.Api/Authorization/ProcurementWorkloadExchangeGuard.cs': {'bytes': 5240,
                                                                                            'gitBlob': '2cbafd5644b7653a1eb323788be8f95bd98337ad',
                                                                                            'sha256': 'dd7a1fe2ff08469f877ccde6f6d9f41594b248ddb23b48ca17586d8cd454e264'},
 'Legacy.Maliev.ProcurementService.Api/Controllers/FilesController.cs': {'bytes': 4444,
                                                                         'gitBlob': '5382d06a862ff843bbb01539ddd8822070e86757',
                                                                         'sha256': '813db30a96a4b1555d78d31350f1b50cd520f3598359cc2727e0c717757abb67'},
 'Legacy.Maliev.ProcurementService.Api/Controllers/LegacyProcurementHealthController.cs': {'bytes': 1990,
                                                                                           'gitBlob': '4d81008ab101f21125dc4c6da7146453cc343bbf',
                                                                                           'sha256': '559531d9d7badf5dd2111dfeb2a9872c45eefd3256d2a89c869a9135c16229f9'},
 'Legacy.Maliev.ProcurementService.Api/Controllers/OrderItemsController.cs': {'bytes': 3532,
                                                                              'gitBlob': 'd5e94258bed07bff6c4c915ab4cb1e34fa368902',
                                                                              'sha256': '5abd51a278d24b317122fc758ac71079be8f2e1ae3c79c1fbd3895c1936a6121'},
 'Legacy.Maliev.ProcurementService.Api/Controllers/PurchaseOrderAddressesController.cs': {'bytes': 3157,
                                                                                          'gitBlob': '4c7704ebc099c3e6cc2ee3596cbcc847d348ff16',
                                                                                          'sha256': 'f8fd7ed36a895cc78612ccff8226730a3c05311b3ccc180a515dcdb82b83cf8a'},
 'Legacy.Maliev.ProcurementService.Api/Controllers/PurchaseOrdersController.cs': {'bytes': 4158,
                                                                                  'gitBlob': '19530897851dcd97dbf52ee71d297f0b4cd0517c',
                                                                                  'sha256': 'a2c176ba75037413518e1a6583ca12ff1e9b13ecf14887f7d2dceaff7e6ab848'},
 'Legacy.Maliev.ProcurementService.Api/Controllers/SupplierAddressesController.cs': {'bytes': 3971,
                                                                                     'gitBlob': '2b0028e2498e1255203b17f74a62a9d4023a9c46',
                                                                                     'sha256': '1ecbe0590f07de2670a340eba5827f0e8a590de2caa2d0b5cdac08b3daa44ddf'},
 'Legacy.Maliev.ProcurementService.Api/Controllers/SuppliersController.cs': {'bytes': 4087,
                                                                             'gitBlob': 'f010e662b533449c49f8080be48ceb0a7dcfdc0f',
                                                                             'sha256': '24e5b3879cd790eece7f7a91caa3d2ac92769958b884c08b57d03ce12b0b9fb2'},
 'Legacy.Maliev.ProcurementService.Api/Dockerfile': {'bytes': 1330,
                                                     'gitBlob': 'b2c525d395006937f2faf1dbbe0ffa53b669e6d0',
                                                     'sha256': '34bb4f012e49dc09e03390cd383402aa56fbe72062ad57b86350ad7f14a68793'},
 'Legacy.Maliev.ProcurementService.Api/DurableChildCreateEndpoint.cs': {'bytes': 2984,
                                                                        'gitBlob': '84b6da4468a7a22ae10d81aed8b29f6dab15dfaf',
                                                                        'sha256': '8e09a36779eee8b5b844b391e3d6a9c8ce5ba083a21dac0d1ba03d5af627b283'},
 'Legacy.Maliev.ProcurementService.Api/DurableCreateEndpoint.cs': {'bytes': 4364,
                                                                   'gitBlob': '4a723a638129fbdb99a17758a06a8cd5c3f026ac',
                                                                   'sha256': '179bbadd53d3909a41fe08892b80df44b41cf9483333117c98859cad406c2c2e'},
 'Legacy.Maliev.ProcurementService.Api/IdempotentCreates.cs': {'bytes': 795,
                                                               'gitBlob': 'c8a0e7f92a10b833cd5a5254b0253f7537b67074',
                                                               'sha256': '14c9a0608a7e3f9c55a4ef98ce29c949ebb298c0f81ead3ccea1c56b6e7f5f63'},
 'Legacy.Maliev.ProcurementService.Api/Legacy.Maliev.ProcurementService.Api.csproj': {'bytes': 1572,
                                                                                      'gitBlob': '30c131eb10c554b445e878c0b148cbe79d8c7cd3',
                                                                                      'sha256': '27bbc5f9f020fde78ff975ad1bc653fa117eb822d3e32f981901b0e43cac5126'},
 'Legacy.Maliev.ProcurementService.Api/Program.cs': {'bytes': 4286,
                                                     'gitBlob': 'a82fb0b60ca92d2df1a39a3b82eaecdeef1f7505',
                                                     'sha256': 'a19bf446003715e73ab5161eda4c884e80a06ad2c12d0d23a5be6d670286720e'},
 'Legacy.Maliev.ProcurementService.Api/Properties/launchSettings.json': {'bytes': 618,
                                                                         'gitBlob': '5b49ab6aa8f800b7ed4a376abb9ccf0942625251',
                                                                         'sha256': '3d5744d3d6ffce5b0a1a1b30d81543bda5ddc6146fd7ee9d1592c3b769210a40'},
 'Legacy.Maliev.ProcurementService.Api/Serialization/ProcurementIgnoredBodyIdJsonOptions.cs': {'bytes': 11126,
                                                                                               'gitBlob': '112e92787f4c07d47cf0caa404abb392a3d8563b',
                                                                                               'sha256': '77d6145f30de7f47b9248eef11416efad888c315ab55ab572aaff23a8c07fe26'},
 'Legacy.Maliev.ProcurementService.Api/Serialization/ProcurementOriginalBodyModels.cs': {'bytes': 6445,
                                                                                         'gitBlob': 'e352494ce31eb5bead53a78cc4c950a7bae3e54e',
                                                                                         'sha256': 'bf51171f980f1e56a7023317c98a2313275d05d976264471d9df7ede65efc96f'},
 'Legacy.Maliev.ProcurementService.Api/Serialization/ProcurementSourceBodyInputFormatter.cs': {'bytes': 8072,
                                                                                               'gitBlob': '942a1b8f8f18ea3a9727691a05a784aec688614d',
                                                                                               'sha256': '65a05334d787e1f35031b72df13b59e43f2abd6046eaf898fe3122bf8cda6cc2'},
 'Legacy.Maliev.ProcurementService.Api/Serialization/PurchaseOrderFileMetadataRequestJsonConverter.cs': {'bytes': 1627,
                                                                                                         'gitBlob': '3aca6cb413f13945efc28e9e2cebeafbe351d8f3',
                                                                                                         'sha256': 'e7dae18e5cc6095eda6444239532455e85c8de3c359dc0514797cccf478e80f0'},
 'Legacy.Maliev.ProcurementService.Api/Serialization/PurchaseOrderHeaderRequestJsonConverter.cs': {'bytes': 8846,
                                                                                                   'gitBlob': 'b21e6fe697acdeb945dc0acbd3c80dee22a23a02',
                                                                                                   'sha256': '08acc76e39ad164565efdd4d61690c84fda773fd2067535812b95ece0d72fdbc'},
 'Legacy.Maliev.ProcurementService.Api/Serialization/SupplierIgnoredIdJsonConverter.cs': {'bytes': 4033,
                                                                                          'gitBlob': '87fd40bbe9072c8da0cc3567020d2872b05a107d',
                                                                                          'sha256': 'f3a83e73608ab207e41e3b9e7d3c47fb5da0c08232ce7ec786043574cf5e8f9b'},
 'Legacy.Maliev.ProcurementService.Api/appsettings.Development.json': {'bytes': 119,
                                                                       'gitBlob': '0c208ae9181e5e5717e47ec1bd59368aebc6066e',
                                                                       'sha256': '817db0bf2ecca78364c41dbaf7949bf2504cf47a1c3d0d54f3be8178fefc030b'},
 'Legacy.Maliev.ProcurementService.Api/appsettings.json': {'bytes': 398,
                                                           'gitBlob': 'b057873ee272efdfc5311a0179a6214f4e1768b7',
                                                           'sha256': 'd23c8ea8e5ec65dc0425ed341a99eb2d4460bc922b42a45b8201ddb6a68d3442'},
 'Legacy.Maliev.ProcurementService.Application/Interfaces/IDurableProcurementChildCreates.cs': {'bytes': 877,
                                                                                                'gitBlob': 'b3cda03315eb9e70d9264a5a50fbdbfeef6c3705',
                                                                                                'sha256': '6a4ecbf64a7ec283a3391ad9eb6c696e0930859527b8db9f285a84e240d71322'},
 'Legacy.Maliev.ProcurementService.Application/Interfaces/IDurableProcurementCreates.cs': {'bytes': 810,
                                                                                           'gitBlob': 'b91e35948db367bb5279029e5838a0e87617041c',
                                                                                           'sha256': '13e8791df7ade5ddbbb2e143bf6f07aaa669cf531771792d76d48dd202bb6464'},
 'Legacy.Maliev.ProcurementService.Application/Interfaces/IProcurementBoundaries.cs': {'bytes': 12036,
                                                                                       'gitBlob': '7d5f584a13022c56b13e4517748cc772658ba74c',
                                                                                       'sha256': '08aee896e0c774b7e5d0587709fb3e0b56959c1a5f6c463d15ed45c2d73e51cd'},
 'Legacy.Maliev.ProcurementService.Application/Legacy.Maliev.ProcurementService.Application.csproj': {'bytes': 482,
                                                                                                      'gitBlob': '8f5ac62cbd3b2f8cf8370a899a575e25d4a07dab',
                                                                                                      'sha256': '242674f76261bb05fc8e079c764a4e53c5c82c187a7f039b968b1d6e883a6ab8'},
 'Legacy.Maliev.ProcurementService.Application/Models/DurableCreateModels.cs': {'bytes': 1166,
                                                                                'gitBlob': '6fce05a93ea834e1fc661e0938456e92b908a003',
                                                                                'sha256': '0928b477c3ab8b58808368a9ff44a85a39281b3e731300b5078a741a40e338c1'},
 'Legacy.Maliev.ProcurementService.Application/Models/ProcurementModels.cs': {'bytes': 7105,
                                                                              'gitBlob': 'f20b6e2ac31e8a4e91567fca14cf6af449e3b3f0',
                                                                              'sha256': 'cb0e10f9eecf82f64fb389929c0c53a82b8461d3af918572fece2f4dbe51d679'},
 'Legacy.Maliev.ProcurementService.Application/Models/ProcurementTransactionUncertainException.cs': {'bytes': 423,
                                                                                                     'gitBlob': '6486a812e5e78ae8e8be9bcf54ee8683989e0615',
                                                                                                     'sha256': '5939e09abe4ddfdf0f48e77299cd3193f1401a62146958e5c8eda16016bebbf9'},
 'Legacy.Maliev.ProcurementService.Application/Models/PurchaseOrderAddressScalarStringJsonConverter.cs': {'bytes': 1736,
                                                                                                          'gitBlob': 'cdbfc2e43f4d8575006df249836145cf7ecb50d6',
                                                                                                          'sha256': '5daa71d1438641039589d708471e65d42de8e8ff1f2807416315eef409ec3ecf'},
 'Legacy.Maliev.ProcurementService.Application/Models/SupplierAddressScalarStringJsonConverter.cs': {'bytes': 1825,
                                                                                                     'gitBlob': 'a450e196d981d66aef98b6a5970e6f1f53bcef67',
                                                                                                     'sha256': '488b35a991d7310bf1d4737e35e2a0beaf032a598e06c84c33c3ffe4246d7db7'},
 'Legacy.Maliev.ProcurementService.Application/Models/SupplierScalarStringJsonConverter.cs': {'bytes': 1794,
                                                                                              'gitBlob': '25834e7c9705786777a707734b914fbf99987cfc',
                                                                                              'sha256': '745bc4e2f90e646b6a5b28286c995b6cc67dc2e3ee036d644e40d71d033c7681'},
 'Legacy.Maliev.ProcurementService.Application/Services/ProcurementApplicationServices.cs': {'bytes': 8328,
                                                                                             'gitBlob': '28204fc1402f836d1da3ae94542bb5ce249b1c1b',
                                                                                             'sha256': '838f3b9ad6392c1eb5471f2fcd070ec7c29adac43553c12472b4b656495d2af3'},
 'Legacy.Maliev.ProcurementService.Data/ChildReceiptRecords.cs': {'bytes': 1972,
                                                                  'gitBlob': '8974e76d5c72762828a0d32624a09faaafe8dda4',
                                                                  'sha256': '31e104d96b383995c0ea20b4cfb0ec42f0c91f2e960364b22a7f5e6747de3495'},
 'Legacy.Maliev.ProcurementService.Data/CreateReceiptRecord.cs': {'bytes': 2215,
                                                                  'gitBlob': '7df3a2a661854d928fb4ac6363596546419ffeb3',
                                                                  'sha256': 'bf5efa39a007eb20be00d2bdcfa08768ea8f8ca1553c916ba534f4d6937e7c91'},
 'Legacy.Maliev.ProcurementService.Data/DistributedProcurementCache.cs': {'bytes': 2947,
                                                                          'gitBlob': 'cd88f078148dadf470850b383874f2453c3ab146',
                                                                          'sha256': '177ceb574312365499b77fa3f417b1b574ad6cea4aae5773d8708d0cce011d21'},
 'Legacy.Maliev.ProcurementService.Data/DurableProcurementChildCreates.cs': {'bytes': 12064,
                                                                             'gitBlob': '0fe45073973624adcf21d6abcef8a23ced035f97',
                                                                             'sha256': '78062f135674bdf5e939ef92d9ae45a678e8e71c5ae1ac911d806e5224d12887'},
 'Legacy.Maliev.ProcurementService.Data/DurableProcurementCreates.cs': {'bytes': 7916,
                                                                        'gitBlob': 'd8e7d7f4182fc613a399990acf9109f0ca7a9e3a',
                                                                        'sha256': '059bf4f8a99c2c6bdeb40219b4101a27789baa71c8cf12b935da6898c1261b1b'},
 'Legacy.Maliev.ProcurementService.Data/Legacy.Maliev.ProcurementService.Data.csproj': {'bytes': 1182,
                                                                                        'gitBlob': 'c152c047af1ddb1bcedccf08b25d6a03320d34f3',
                                                                                        'sha256': 'd30612eef15d7e780e32dde8d14f4e7ad1ba821cc553f72a7e16930322185161'},
 'Legacy.Maliev.ProcurementService.Data/LegacyUtf16StringStorage.cs': {'bytes': 1381,
                                                                       'gitBlob': '2e68e9f383160dfe6082f7a23b859bfbf5b2d325',
                                                                       'sha256': 'bb8d7dc5fe86ef1aa33f960c7063ad50e4659e93608add55dcd54305524c92a7'},
 'Legacy.Maliev.ProcurementService.Data/Migrations/PurchaseOrder/20260715045323_InitialPurchaseOrderPostgresCompatibility.Designer.cs': {'bytes': 13207,
                                                                                                                                         'gitBlob': 'ff647d92152d6acaa1b5d54c2381711263a6e38a',
                                                                                                                                         'sha256': 'f3c9a57094fe51c54eb58b53471778776521ae79e15c4b21d385cd062d7b32de'},
 'Legacy.Maliev.ProcurementService.Data/Migrations/PurchaseOrder/20260715045323_InitialPurchaseOrderPostgresCompatibility.cs': {'bytes': 9438,
                                                                                                                                'gitBlob': 'f27917f143b0cbdf2809881b96c2ccce3b4dccb8',
                                                                                                                                'sha256': '03301e6f3b2c70983f2e87c94eb5a146edcff5d0f4f608e61942e992ea5afe4f'},
 'Legacy.Maliev.ProcurementService.Data/Migrations/PurchaseOrder/20260721031258_FixTimestampColumnType.Designer.cs': {'bytes': 13345,
                                                                                                                      'gitBlob': '2e9588ac6e0a9da4feaa4fb59a683f785560c713',
                                                                                                                      'sha256': 'df5ab1ddad179047b7152518eb21aaffee4706438f46fe6a7354739142285273'},
 'Legacy.Maliev.ProcurementService.Data/Migrations/PurchaseOrder/20260721031258_FixTimestampColumnType.cs': {'bytes': 1906,
                                                                                                             'gitBlob': '86049cb052f1390dad51c9800f301d2af411a87f',
                                                                                                             'sha256': 'ffb91646968102e48858dab840bb7c05365e201ac211493255cb7f423097eaeb'},
 'Legacy.Maliev.ProcurementService.Data/Migrations/PurchaseOrder/20261001013651_AddDurablePurchaseOrderCreateReceipts.Designer.cs': {'bytes': 15803,
                                                                                                                                     'gitBlob': '9ab941b4fbbc26b1bf4277328792cc594936e7ca',
                                                                                                                                     'sha256': '3f2b9ff40c627b0e7972efc173e9fbe1eabfd7ec59435b4d792841132a276d27'},
 'Legacy.Maliev.ProcurementService.Data/Migrations/PurchaseOrder/20261001013651_AddDurablePurchaseOrderCreateReceipts.cs': {'bytes': 2701,
                                                                                                                            'gitBlob': '8b1f910f078b8a4d13f15c6903a9825e0198bbbf',
                                                                                                                            'sha256': 'ce40e219e5a195a5a5f4f78df44d82e97b7e5e100fe2e9b771e897364d5bb2e9'},
 'Legacy.Maliev.ProcurementService.Data/Migrations/PurchaseOrder/20261006210000_PreservePurchaseOrderSourceStringBoundaries.Designer.cs': {'bytes': 20076,
                                                                                                                                           'gitBlob': '143e1ae02a1fd1100eb2d75dce9b8124188e4cd4',
                                                                                                                                           'sha256': '02b39a5cd8a0d7bede249eedac89633d77f232fb3babed2ea2c63f12088c52f5'},
 'Legacy.Maliev.ProcurementService.Data/Migrations/PurchaseOrder/20261006210000_PreservePurchaseOrderSourceStringBoundaries.cs': {'bytes': 7985,
                                                                                                                                  'gitBlob': '1663bacce0bf61de8db5688a82e48354c24ba658',
                                                                                                                                  'sha256': '67e8bca2aecc8c13dfaf15bcd28feeb73cad3ba0b2d99ebb050883ee0c6f2a01'},
 'Legacy.Maliev.ProcurementService.Data/Migrations/PurchaseOrder/20261011073000_AddDurablePurchaseOrderChildReceipts.Designer.cs': {'bytes': 24927,
                                                                                                                                    'gitBlob': '71271d8755686ea6609b0d794484ec8ae29e41eb',
                                                                                                                                    'sha256': '2666ab8dc452e07ce8f80637bb9858e3d150a6ec1cdc2fd8e80efefc75d684e8'},
 'Legacy.Maliev.ProcurementService.Data/Migrations/PurchaseOrder/20261011073000_AddDurablePurchaseOrderChildReceipts.cs': {'bytes': 2823,
                                                                                                                           'gitBlob': '2ba84b62673cd157fd53807eeb21bb9c59375422',
                                                                                                                           'sha256': '03088284cdabe2c0e4954275d42879276eb7551d2dfbf30076fac6f8ef998d21'},
 'Legacy.Maliev.ProcurementService.Data/Migrations/PurchaseOrder/PurchaseOrderDbContextModelSnapshot.cs': {'bytes': 24790,
                                                                                                           'gitBlob': 'b3477b7823f63b37bed92959f7100e3cd287baf9',
                                                                                                           'sha256': '52c5bae2143d22161a609f03b212ce321699728be55df592816e952d8492d28d'},
 'Legacy.Maliev.ProcurementService.Data/Migrations/Supplier/20260715045317_InitialSupplierPostgresCompatibility.Designer.cs': {'bytes': 6225,
                                                                                                                               'gitBlob': '84c0f1841ecd125e52dbdd8fff6d560cf26baab7',
                                                                                                                               'sha256': 'd5bfa2472a2078c0bdcf1c351463f1df8405d60ea154f22cd3241c7efc92cd3b'},
 'Legacy.Maliev.ProcurementService.Data/Migrations/Supplier/20260715045317_InitialSupplierPostgresCompatibility.cs': {'bytes': 4432,
                                                                                                                      'gitBlob': '2d36ff6600a6c973baf717fe07c61e72a3cad80e',
                                                                                                                      'sha256': '4a71fe849edb3af05e0b651b62aed2f6c5420b94557ec21708b5511b1e914608'},
 'Legacy.Maliev.ProcurementService.Data/Migrations/Supplier/20260721031252_FixTimestampColumnType.Designer.cs': {'bytes': 6285,
                                                                                                                 'gitBlob': '7edb0df2fe539c86629d0296e95ae428506d2a90',
                                                                                                                 'sha256': 'c5b64ab25e0551684838fafbd266c124ffc29bdc4442e77e7943872a15007e5e'},
 'Legacy.Maliev.ProcurementService.Data/Migrations/Supplier/20260721031252_FixTimestampColumnType.cs': {'bytes': 1721,
                                                                                                        'gitBlob': 'f6c70ffcb468140850659ff2dee07290d5b891b4',
                                                                                                        'sha256': 'f3061887f77e600e49bb779af6e004059c703bdfde7c4b08ec4c90a998cef9ea'},
 'Legacy.Maliev.ProcurementService.Data/Migrations/Supplier/20261001013648_AddDurableSupplierCreateReceipts.Designer.cs': {'bytes': 8703,
                                                                                                                           'gitBlob': '022a0c30e60b669e22b310ba6f589244f4d004fa',
                                                                                                                           'sha256': '2b192c95822c18916d93e40e5342d21c81cb390dda15c6c44311671971935190'},
 'Legacy.Maliev.ProcurementService.Data/Migrations/Supplier/20261001013648_AddDurableSupplierCreateReceipts.cs': {'bytes': 2661,
                                                                                                                  'gitBlob': '653202333c192a7c96844f639858f9e362524d77',
                                                                                                                  'sha256': '21e9659b30e9907d0deb78593294eabe79a1558504b10633f97085786f109ee1'},
 'Legacy.Maliev.ProcurementService.Data/Migrations/Supplier/20261006210000_PreserveSupplierSourceStringBoundaries.Designer.cs': {'bytes': 11405,
                                                                                                                                 'gitBlob': 'a36060169d6812f83f1fe764faddc0c0eeee2fea',
                                                                                                                                 'sha256': 'f215f333d633b30156f84f151d8453eb87f11a32e9be3eb10e672e3a3ae770ac'},
 'Legacy.Maliev.ProcurementService.Data/Migrations/Supplier/20261006210000_PreserveSupplierSourceStringBoundaries.cs': {'bytes': 6084,
                                                                                                                        'gitBlob': '8c82219082c3a6f2bb629a65d72d8a459b07b5d4',
                                                                                                                        'sha256': '1dd0bf5955b23f627b7c4820723a03fcf5607c265b98120f7f4b10b695df5cd3'},
 'Legacy.Maliev.ProcurementService.Data/Migrations/Supplier/SupplierDbContextModelSnapshot.cs': {'bytes': 11259,
                                                                                                 'gitBlob': 'e77cced2826569ba96cb46d659e0fb90be8ceb0e',
                                                                                                 'sha256': 'f902c87617ea1da7a1c376e34ea747c63362912cfca3199d4214a6d9abc2d4fd'},
 'Legacy.Maliev.ProcurementService.Data/ProcurementDbContextFactories.cs': {'bytes': 1307,
                                                                            'gitBlob': '0eadcec30749cdccde9c4a8eae39e5f9c9a0ec80',
                                                                            'sha256': 'a7dd48f0b8ed1e3eb89690e0678eb3d16711767bf803a9e11706061dd17b2463'},
 'Legacy.Maliev.ProcurementService.Data/ProcurementDbContexts.cs': {'bytes': 10046,
                                                                    'gitBlob': '1a8487f24a647a186258d487b84e1cc08fa7d83b',
                                                                    'sha256': 'cc5e7d769d39093a83e67f64b032a95f8bb88a53e73bf2a9a515d9a9e69a02c2'},
 'Legacy.Maliev.ProcurementService.Data/ProcurementRepositories.cs': {'bytes': 24843,
                                                                      'gitBlob': '54cb841a000af128f8cac90028966577983f3228',
                                                                      'sha256': '3677049303f907ab18a017575f481fba0a18b8cbd173a3d21ec737fa92ed56a4'},
 'Legacy.Maliev.ProcurementService.Data/PurchaseOrderFileSourceConstraints.cs': {'bytes': 423,
                                                                                 'gitBlob': 'c182f47f50e92fd3225c08d14bcb505e49d73ad5',
                                                                                 'sha256': '2c6d42895cbc600c0c0ef116fa8f3e15901bd605f1f57c9be3bc1fa71f2f056a'},
 'Legacy.Maliev.ProcurementService.Data/ReceiptReadiness.cs': {'bytes': 4931,
                                                               'gitBlob': '7e252a2a88928f12d421b10fe7cf831146268b9d',
                                                               'sha256': 'fd18f524bd30f2b00b282801a9e330987bbd3579829ffe45419db705938837ec'},
 'Legacy.Maliev.ProcurementService.Domain/Legacy.Maliev.ProcurementService.Domain.csproj': {'bytes': 327,
                                                                                            'gitBlob': '51addf44ecf979d69d9d77527d402f14c06a4fa5',
                                                                                            'sha256': '0aec8d23fc31d062753209091db0c1b51aef9b67e0ed3626bf0dee66e38dc118'},
 'Legacy.Maliev.ProcurementService.Domain/ProcurementEntities.cs': {'bytes': 7931,
                                                                    'gitBlob': '141a05708c3374afe8ad9471698a892addbf2531',
                                                                    'sha256': 'ed853669f5ea4c72b80aa2cc8d994f2a3cf795c86c63a7f924e8717d2932fbd1'},
 'Legacy.Maliev.ProcurementService.Tests/Application/ProcurementApplicationServiceTests.cs': {'bytes': 4566,
                                                                                              'gitBlob': 'e50a343850c2ef2357e9eb0d29c7ee74c5855717',
                                                                                              'sha256': '384dc735761f239f2fe0822a1878792117204d881b2468eed923285fe7801fae'},
 'Legacy.Maliev.ProcurementService.Tests/Caching/DistributedProcurementCacheTests.cs': {'bytes': 4416,
                                                                                        'gitBlob': '958df218aae0a34e0ce451008c31efc3181a28a6',
                                                                                        'sha256': '14e5e616659a54b834f3b75d3fc286a2182a82bcb01a73f79331e7326777972e'},
 'Legacy.Maliev.ProcurementService.Tests/Controllers/LegacyProcurementHealthHttpTests.cs': {'bytes': 14011,
                                                                                            'gitBlob': '50a8f89f606f574985eb259648158de75bb62b0e',
                                                                                            'sha256': '4e62e3218928bffa759130527149bcd48da1c30fee6ba52951bb50f530688152'},
 'Legacy.Maliev.ProcurementService.Tests/Controllers/ProcurementAddressNullBoundaryTests.cs': {'bytes': 5362,
                                                                                               'gitBlob': '43a7688f76cfe4a8b19d1e7171e070aaa6c31226',
                                                                                               'sha256': '7a5e7f4c5361791bd17071d5a33769d9a709e218699ae5e10b5cbc723972252c'},
 'Legacy.Maliev.ProcurementService.Tests/Controllers/ProcurementControllerContractTests.cs': {'bytes': 5005,
                                                                                              'gitBlob': '5cf23fcc448277d5a4fe86ac4fc5749502604de9',
                                                                                              'sha256': '8f8d8b32d34262a20f97cd5f4627d14d544e216c0c052897c49b47977c9e3286'},
 'Legacy.Maliev.ProcurementService.Tests/Controllers/ProcurementOpenApiHttpContractTests.cs': {'bytes': 13666,
                                                                                               'gitBlob': 'eb9a3cc0f299279ad4db1f305dd86519d69f5429',
                                                                                               'sha256': 'c497f82e1793ebd778ebd804db2cbeea6d0ec202d7b4e542361dcddab3109a11'},
 'Legacy.Maliev.ProcurementService.Tests/Controllers/ProcurementSupplierMutationSourceTests.cs': {'bytes': 4075,
                                                                                                  'gitBlob': '8a4f380fdba53512b48bb8e4c864f67ccc84584f',
                                                                                                  'sha256': '69ea2a807c3a9715e04c8b2aedafc3ed93d24331402ac5b4155d236c22f4456e'},
 'Legacy.Maliev.ProcurementService.Tests/Data/ProcurementModelCompatibilityTests.cs': {'bytes': 2823,
                                                                                       'gitBlob': 'e0c5f86b10f9f8b0208fe3c4ab3117c0bb4b78e1',
                                                                                       'sha256': '05b27d74d9dcec6f69f5dd5781e6fb908267d307955fa11f1a9972660618c18f'},
 'Legacy.Maliev.ProcurementService.Tests/Data/ProcurementPostgresMigrationTests.cs': {'bytes': 6651,
                                                                                      'gitBlob': 'c8c60dc1cf1fd050536bdffd35328605a9fe4147',
                                                                                      'sha256': '3a54b2d4c0c5fbbff249851397a4c511e5b0abe16f9374948519e809219b082f'},
 'Legacy.Maliev.ProcurementService.Tests/Data/ProcurementSourceStringMigrationTests.cs': {'bytes': 17605,
                                                                                          'gitBlob': '76a43cbe0d3d8fbb06a5067d8c8c7d3f1292e2e3',
                                                                                          'sha256': '2c1666b9f59adeb7c4e9e58f42e11c833702cb4abb01a9d663553e1661885065'},
 'Legacy.Maliev.ProcurementService.Tests/Data/TimestampMigrationContractTests.cs': {'bytes': 2434,
                                                                                    'gitBlob': 'aa609d2b04d574a7869bee7fa102e232de05450c',
                                                                                    'sha256': 'f6a3d4446ccb85bac559ee56ce5d1e2ea5870fd8fd1775fbbf5c030bfd117e66'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/HistoricalNullableSupplierModelCustomizer.cs': {'bytes': 790,
                                                                                                     'gitBlob': '57bfd8f09b3a0dd115e827b94d9dc466aa02d79e',
                                                                                                     'sha256': 'f65f8096ce4c71beab2247f9a37607debd157ba489bc4807c42617559af4e2ce'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementAddressAndFileCreateLiteralSourceTests.cs': {'bytes': 6014,
                                                                                                             'gitBlob': '887aac7c745dd09b7617aa656683c66f0e1f2720',
                                                                                                             'sha256': 'fafbd6c9d093ce6346bad827cfab7e565b8df6f8e355054b4e9d58b4eddc853f'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementAddressCountryIdBindingTests.cs': {'bytes': 29410,
                                                                                                   'gitBlob': 'b21c6970729ad6c7982d4a361ab81131d35a8120',
                                                                                                   'sha256': '7cc2dd94b9d81d8d7e235bda892a4b819947e97ea4442c33661dae39f049bd24'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementAddressLifecycleTests.cs': {'bytes': 23785,
                                                                                            'gitBlob': '5b672d53ada565182ef4656acbeb82cb40b8211f',
                                                                                            'sha256': 'b374f905c5973e66c7d7bfbfdbceee136e95c13c6f7fc36f344b1c9509225f63'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementAuthenticatedIamTests.cs': {'bytes': 19871,
                                                                                            'gitBlob': '5120d29dab2cc55c2b808ad25346b92c4a3ee7bc',
                                                                                            'sha256': '7ceee7178d81351bc2d96eb31a0720eb908c2721b5c63d377cd62efbdbfa47f9'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementChildLifecycleTests.cs': {'bytes': 13526,
                                                                                          'gitBlob': 'f9b4e2b337d1e2dce1f94a9c68c18f22ab444456',
                                                                                          'sha256': '2516124df5029a659fdb9a7e04d508a40ad9e835ff1f3eb0188d7e96da63be6e'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementDefaultsOwnerDeadlineTests.cs': {'bytes': 16187,
                                                                                                 'gitBlob': 'ab0a6f8420e95c6cfb824b465db3f174237ee8c7',
                                                                                                 'sha256': '29e438a64eeb7c166e3b69bc42e80578861479ac8d3151ca84a4590ae7b7a0de'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementDurableChildCreateTests.cs': {'bytes': 28333,
                                                                                              'gitBlob': 'b482c7ed604319943b17c20ced3c63784423108e',
                                                                                              'sha256': '267bd3842c55c5fce14ec4f0bd4de16351eeb1b4c9409e056b5ab3d7cb3ff541'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementDurableCreateTests.cs': {'bytes': 57381,
                                                                                         'gitBlob': 'c1ec0caa917ceb784142f28dc499c3ec61532258',
                                                                                         'sha256': '187bc8a0ffb8aa9ca6eb6f8597f59620b0e6bcba4aaff699170de9b2849eccc3'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementHeaderIgnoredFieldsTests.cs': {'bytes': 25553,
                                                                                               'gitBlob': '9511b108f50ffc625b4cb97caf04b57a926c03c6',
                                                                                               'sha256': '2eaa4ea3206710194cdcc4383d3c0d9110de6a242d427a8d8e862604c1b888cd'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementMasterQuerySourceTests.cs': {'bytes': 22080,
                                                                                             'gitBlob': 'e29fcc568be0d5b378c9a941484f9bda26d64b31',
                                                                                             'sha256': 'f23e6981bfb575d27d2b318c291c8c817ec97d878a0b8ae73ede2dc2563cf914'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementMetadataIgnoredAuditDateTests.cs': {'bytes': 29599,
                                                                                                    'gitBlob': 'd1f80a5bf248ae8dd51de591221a3fa3a3ace1c5',
                                                                                                    'sha256': 'c3b13c0db0e24b4db11a8bdef05aba3f206c3e5af8e52e396022e73497fc1ae5'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementMetadataIgnoredBodyIdTests.cs': {'bytes': 26393,
                                                                                                 'gitBlob': '2447ea79cf8e1b5692feea9479cb6beccafd18fc',
                                                                                                 'sha256': '6a2698da0cdfaace053d68340f97871934df9de30df1d36b4318f0c1fe02e223'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementMetadataOriginalModels.cs': {'bytes': 6295,
                                                                                             'gitBlob': '0f1751b705cf1b41fd3e7a489534eacece6e3e64',
                                                                                             'sha256': 'c74927f65af90ecacf2a76f4fd5ccc5c661c7494719b9cb9d28d00e2d2d1d04a'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementMetadataSourceOracle.cs': {'bytes': 6105,
                                                                                           'gitBlob': '26950761aedd6be196e09f04a02ab99565f5dcf6',
                                                                                           'sha256': '047605dd225a0052192f9f7adb6c19c8cdd9aa4b93524429c31154041a234cba'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementMetadataSourceProtocolTests.cs': {'bytes': 15474,
                                                                                                  'gitBlob': '16ce05f77ec4d3ca655046dbc76fbdfa0d92edad',
                                                                                                  'sha256': 'e5f51e493f42c38b12309ce0a7242276acabf5eb628b99c2697bddbeac1d79e7'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementNullableSortSourceTests.cs': {'bytes': 8784,
                                                                                              'gitBlob': '10448e793f4d4092471f584f02e4220d8181b12c',
                                                                                              'sha256': '9cd7177aa34a589d483e81752c00d2ceb464e71dfb06d209f80462294c136f12'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementPurchaseOrderAddressScalarStringTests.cs': {'bytes': 14341,
                                                                                                            'gitBlob': '28fc6c9bee72d454a74d773c6cc66668ad902854',
                                                                                                            'sha256': '6714c2885562b69a5ae7a2f8b78addf4f589bba44fa5aa27b7d86ab81b080ba8'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementPurchaseOrderHeaderBindingTests.cs': {'bytes': 23057,
                                                                                                      'gitBlob': '256f096c8a40de83ff096bdd1329ba0a2443924c',
                                                                                                      'sha256': '3860df546dbbae4154e06cf08273049e6e2733ce392b36ed2aa285a7edcac9f7'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementRequiredAndLiteralSourceTests.cs': {'bytes': 6346,
                                                                                                    'gitBlob': '8c909915ae7e2130bc7fc4c9148732c703e631ce',
                                                                                                    'sha256': '48accd9f3af6ccf204f7e49eb5f6aadb8f52665c94cccc48b86b9671aff443ab'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementRuntimeParityTests.cs': {'bytes': 25326,
                                                                                         'gitBlob': '13bef56d1b51a1df43fffe2e48967bd4e6f16ba2',
                                                                                         'sha256': '7a5823479455c30cac411b51cfed4ebbe247f2648e7d087167392e62be8efb20'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementSourceBodyAdmissionTests.cs': {'bytes': 43609,
                                                                                               'gitBlob': '0ead4f73792f03a1f037a10e6a3ec0c32860934a',
                                                                                               'sha256': 'd8b30328a03785386c35d22635fa5a453a9944928298d4ecc5ba57af2a39fbd8'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementSupplierAddressScalarStringTests.cs': {'bytes': 15826,
                                                                                                       'gitBlob': '7bdd29d8f13395e8acd851684fb3a1137f571047',
                                                                                                       'sha256': 'deadf1da6a6500cb32bfd941682694441692abef4e34327d92b9a3c240cf2de8'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementSupplierIgnoredAddressIdTests.cs': {'bytes': 12420,
                                                                                                    'gitBlob': '2cacdd316933b7f2ae287531b185518c9720e5c0',
                                                                                                    'sha256': '7917585412bce60365fdd849f8d0b84822cf3a7e0c8c675201bf61b806fb17aa'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementSupplierIgnoredAuditTests.cs': {'bytes': 23329,
                                                                                                'gitBlob': 'e312dfb12b4522139b23033f59d74f93ca2732dc',
                                                                                                'sha256': '74ce96d1ff2879e344e52909fff7c9f819f4b32c8f76f092a524873b14eeca8c'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementSupplierIgnoredIdTests.cs': {'bytes': 12289,
                                                                                             'gitBlob': 'cfc194be743bada8ebe45f40cec97fc5a1ba6581',
                                                                                             'sha256': '61efac246ec2f0ab4752b75df55632f35b96e0e004d2f1a0fc4ec9ceff0bcf87'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementSupplierMissingParentHttpTests.cs': {'bytes': 2140,
                                                                                                     'gitBlob': '4a816860f2910ade0c0c0d7319314382d7edcc65',
                                                                                                     'sha256': '37c1f1f0712c0ac02e64614b6c78f3bea594024e4dd374cb41d7e6d873fef4a8'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementSupplierScalarStringTests.cs': {'bytes': 17306,
                                                                                                'gitBlob': '19b545ae0a96fdc1541b74cd23c75e07d79c460c',
                                                                                                'sha256': 'b3f3f0ee121ebd946509cd7e703219761c45944c56c76ab1ae40457c2a3778bb'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementSupplierTransactionBoundaryTests.cs': {'bytes': 20008,
                                                                                                       'gitBlob': 'a5ecdb83358ec34bc0230feaf008446405f4daca',
                                                                                                       'sha256': '677df3256789b43e5d54c690c5a3baf2205f5e4228b8d8356349895e54dab166'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/PurchaseOrderFileBucketWriteGuardTests.cs': {'bytes': 10702,
                                                                                                  'gitBlob': '4053059853b34e541ea0e9bfc8a4c3178e7ec4d8',
                                                                                                  'sha256': '1dd7233e3b670f7da43db431c873abeabb8c5c0e9c215c3b7ec536b142d6f429'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/PurchaseOrderFileMetadataBindingTests.cs': {'bytes': 30474,
                                                                                                 'gitBlob': '7ad16b28e7b6b0129ec1423af4eb77e1d1f9a874',
                                                                                                 'sha256': '8630c4d80e92f7839b523d9a63f8bd9c047b9543b8f771abe93445374e6b846e'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/SupplierAddressParentAuditSourceHttpTests.cs': {'bytes': 8918,
                                                                                                     'gitBlob': '52aa910abfbbb7c19aa4e4cf84ac3c87e7975f00',
                                                                                                     'sha256': '1983a39bb24749a6a33c28408db529ea592e77a80fbdc08aa78ed65c20a69adc'},
 'Legacy.Maliev.ProcurementService.Tests/Legacy.Maliev.ProcurementService.Tests.csproj': {'bytes': 1798,
                                                                                          'gitBlob': 'af7ca6ae938ae85cac598a75852e38863fa6912a',
                                                                                          'sha256': '2cfb0dfb61be65baad2c1109954b8210b3be8b9d5648b31e5a2fcf38a5bb6d1c'},
 'Legacy.Maliev.ProcurementService.Tests/ProcurementFailureBoundaryTests.cs': {'bytes': 5867,
                                                                               'gitBlob': '174d7b6b539171ff0504930dcee5a90cb2277ea9',
                                                                               'sha256': 'db592667135263897d6e603997dc73794b1a5d52479aecd2e488c6155bee5887'},
 'Legacy.Maliev.ProcurementService.Tests/ProcurementJwtExternalizationTests.cs': {'bytes': 6374,
                                                                                  'gitBlob': '405bff44625c1e045cf5e4ae0bbd90640cf91495',
                                                                                  'sha256': 'd0f775869138188fa1a6f165981a5bac6291b37fdf232f32fa550785ac76fe4d'},
 'Legacy.Maliev.ProcurementService.Tests/PublishWorkflowPermissionContractTests.cs': {'bytes': 6315,
                                                                                      'gitBlob': '1909a03f285ceaaae0df1c4bccaa1e54f81f600a',
                                                                                      'sha256': 'b835d916d0808f566e71a63184be5fe8c608cae4a8e95d8669f14a036c12d7df'},
 'Legacy.Maliev.ProcurementService.Tests/Startup/DockerContextPrivacyTests.cs': {'bytes': 3855,
                                                                                 'gitBlob': 'd2eb962e388f53013ad8c403e7a139b8bf4c882d',
                                                                                 'sha256': '92082bea8cc22d5d6db07fc7e3f537164a6de4fcf8329a19766d8675640e3a2f'},
 'Legacy.Maliev.ProcurementService.Tests/Startup/ProcurementStartupLoggingTests.cs': {'bytes': 26159,
                                                                                      'gitBlob': 'bb88cc2a30db74a4f7cd1a972fcb2e81cf9a8218',
                                                                                      'sha256': '71c8612b5350b539f4c216d307e608673d94500032b95f159d61366ff56fa53b'},
 'Legacy.Maliev.ProcurementService.Tests/Workflows/Fixtures/reviewed-preload-auth.yml': {'bytes': 4501,
                                                                                         'gitBlob': '519acdea5d83b530c6f9a607383d80d029b7c537',
                                                                                         'sha256': '406723a08a85a06464075b55c943c86afda9a73ff1455e89b1b4c5bf116f8406'},
 'Legacy.Maliev.ProcurementService.Tests/Workflows/Fixtures/reviewed-preload-build.yml': {'bytes': 2900,
                                                                                          'gitBlob': '3c7657d9b720c63be60d5bbc88cbc2a80ab2948c',
                                                                                          'sha256': '48a3478eca18206c9184d57acd6dd32cdda196877807764d654b6f018f1b0e26'},
 'Legacy.Maliev.ProcurementService.Tests/Workflows/SupplierAddressCausalWorkflowTests.cs': {'bytes': 8463,
                                                                                            'gitBlob': '9310e8d97698f895b6c85944cd869e7d83145880',
                                                                                            'sha256': 'a7de20c862739e50d9428d2fbea5ad60cb20902a301e37c6b3088b1f8bc49165'},
 'Legacy.Maliev.ProcurementService.Tests/Workflows/WorkflowContractTests.cs': {'bytes': 54436,
                                                                               'gitBlob': '69dd38abb2b72f8b295ce1a160a68a47a2dbc89d',
                                                                               'sha256': '8ff79ccc9e5c516d493b3295cf1dfaaf5a2ddf5156cfc452e289b9a9ccf0adfd'},
 'Legacy.Maliev.ProcurementService.slnx': {'bytes': 561,
                                           'gitBlob': '48c1f4ac9b6141df5596bcdc99eb0b22b4a1213e',
                                           'sha256': 'ad38ce158871c47fc592723d0e2f144c05d2f9502d7cc90e54e8b3cc7e758074'},
 'README.md': {'bytes': 3520,
               'gitBlob': 'ca97e85e5b8e30bf8c1354695ec2aa0e5bc69f3e',
               'sha256': 'f06a47ee84adb4806a9cdb1a42dfed25eb7b28963fc9b97ffe76875d1e84e77b'},
 'ci-source/procurement-pagination/.gitattributes': {'bytes': 180,
                                                     'gitBlob': 'ee17dd044208ebbde5157ec0885f7de2dcfc2a5a',
                                                     'sha256': '25263ad5898e6581c442ba412f47368fb945a68f73838078990ab843f4bd4099'},
 'ci-source/procurement-pagination/OwnedProcurementTestContainers.cs': {'bytes': 3592,
                                                                        'gitBlob': '4697cc6bdcd412cd3e55f8fc4096f01b4e7f4b99',
                                                                        'sha256': 'bd510692924e83ec52505565af975054335b868ee039fcd59c64e3f5e30f9e99'},
 'ci-source/procurement-pagination/ProcurementResourceAssembly.cs': {'bytes': 83,
                                                                     'gitBlob': 'e43661c37bd0dff04a7bda056e28a3d3565d02b5',
                                                                     'sha256': 'ca86647f4081372cb5fedd3ee3739c12bccd5e5e7b4f097949967d04d335e61c'},
 'ci-source/procurement-pagination/README.md': {'bytes': 1542,
                                                'gitBlob': 'c46ee185a4062dae3f983d9ece4d4a91e1d20863',
                                                'sha256': '23e35bec6a2da0301f748c33cc9f0495735256035a6bbec95010b6b8f15daa77'},
 'ci-source/procurement-pagination/attribution-overlay.json': {'bytes': 1166,
                                                               'gitBlob': '7c7fee42970afb198638354df9949389ae9d1c99',
                                                               'sha256': '2be9aa4fc4b4bd2acf62d734fdac8bbe068ab2befede174d65865d8fa049e243'},
 'ci-source/procurement-pagination/attribution-postimages/ProcurementFixtureReceipt.cs': {'bytes': 3720,
                                                                                          'gitBlob': 'f0e206e2c6653b1e24749b0e03e74c80dd604336',
                                                                                          'sha256': 'f8f057f56173a9e37c509c279310f2ad9a4260e3979d4caf3375d38eddafd50e'},
 'ci-source/procurement-pagination/attribution-postimages/ProcurementIndependentContactTests.cs': {'bytes': 3531,
                                                                                                   'gitBlob': '789c1917da455c803b0821e499ee44ea64ce99b7',
                                                                                                   'sha256': '8e162be843a7914cb5c78dca203f8c933a138543867980c61e2d00568aaa6b50'},
 'ci-source/procurement-pagination/attribution-postimages/ProcurementPaginationSourceTests.cs': {'bytes': 6191,
                                                                                                 'gitBlob': '6c4595b2d3debe43e178c6eb6468a5a526a50ee1',
                                                                                                 'sha256': '9d0773ce4b017582879d916d88315ce16631c34df309822f4751adba876ab83d'},
 'ci-source/procurement-pagination/attribution-postimages/ProcurementPaginationWireContractTests.cs': {'bytes': 5792,
                                                                                                       'gitBlob': 'acbe16a92e316af793871151d60ffc152f67488e',
                                                                                                       'sha256': '1330810c804569f2e4d4794814f954a8eb487cca03578fb58834fa485b054473'},
 'ci-source/procurement-pagination/attribution-postimages/ProcurementRuntimeParityTests.cs': {'bytes': 28597,
                                                                                              'gitBlob': 'edb9d201b555f07574afcfe1dd60682bf4e6f838',
                                                                                              'sha256': 'f0d78411bdd64bb6ac75cc651b2b76470e0bc1c8ebaf6a33853bb7121eea0be0'},
 'ci-source/procurement-pagination/combined-business-manifest.json': {'bytes': 9614,
                                                                      'gitBlob': '832406fc5850da17286e39b48e592b6c0e8ee9e1',
                                                                      'sha256': 'af76f4d18ecabe559d9e0a47077febbfaf209daa4f72a772733f5a22412726a7'},
 'ci-source/procurement-pagination/compiled-roster-source-contract.json': {'bytes': 158908,
                                                                           'gitBlob': '49018e925fffeb30fd8d5afd309ed8509e8fbcef',
                                                                           'sha256': 'c84df15498aeb11a53cae5b49c43ef50b232890276dd0851eb79bae00d67408b'},
 'ci-source/procurement-pagination/consumer-source-pins.json': {'bytes': 130683,
                                                                'gitBlob': '880f3ceb1a24d741df0731deb599ab18eafb8d94',
                                                                'sha256': '8685ac5b697fc7586e877b5a87494d2aafc57634fa6ae950701aab55907cba21'},
 'ci-source/procurement-pagination/frozen-pagination70-source-packet.zip': {'bytes': 12822,
                                                                            'gitBlob': '4d79e60484c6d034fbe4c96ca8529e35eb3c3c6b',
                                                                            'sha256': 'bed0aeae59d36ac6f6eb757599c5e5b37875ff40fe73e8c9eb2a9b9f1976a17d'},
 'ci-source/procurement-pagination/injection-overlay.json': {'bytes': 855,
                                                             'gitBlob': 'c7f6d1a97f4803245059f5c9854374f3a63450b7',
                                                             'sha256': '98df7b85bf8975799d94efb1b9caa6e88670c02c1eec7abb72d8ffe0dc1fffef'},
 'ci-source/procurement-pagination/injection-postimages/ProcurementFiniteFailureInjectionTests.cs': {'bytes': 5114,
                                                                                                     'gitBlob': '0c9f3a618b3d80a6cf8a82bd58a809a9ab7509d5',
                                                                                                     'sha256': '2f86f296b3529aa5a1e28f8e0f2cf107396f3544384acdfbd9163818e9c94d8d'},
 'ci-source/procurement-pagination/injection-postimages/ProcurementFixtureReceipt.cs': {'bytes': 3931,
                                                                                        'gitBlob': '8418428f9fd9afd6790ed6ecda403acfbfbc9447',
                                                                                        'sha256': '27dd15021cca2752448ea3d86ab3c2ebab104bf3182158eaeb56eed0b3d4dd86'},
 'ci-source/procurement-pagination/injection-postimages/ProcurementQualificationFaults.cs': {'bytes': 5951,
                                                                                             'gitBlob': 'ad7e48d9966de30dd44e64cd021cc9a987b1e249',
                                                                                             'sha256': '6a1ebfed054de480eba17f7f8e1f8486624293636e60c8e6c401b5aab77a6f34'},
 'ci-source/procurement-pagination/injection-postimages/ProcurementRuntimeParityTests.cs': {'bytes': 29178,
                                                                                            'gitBlob': '2426f3e348d9b5b028b6d7346e367d21c409f0d5',
                                                                                            'sha256': 'bd36908d4389ba302731e080c56b7b27fbe8d9e9e8ff05d7371b7fb3013fe32e'},
 'ci-source/procurement-pagination/p1-controls.py': {'bytes': 15221,
                                                     'gitBlob': 'a71002163dd2b166f9a3db87c807e7a333d9ae40',
                                                     'sha256': 'd6057309fb227b1b477e850dcf85b711e9992b0f07201910e7575ac4993e1421'},
 'ci-source/procurement-pagination/primary-source-references.json': {'bytes': 365,
                                                                     'gitBlob': '71ef9512831a3a4ca5117b1ab5788d85af020751',
                                                                     'sha256': '42f4f25b29e0d13c46335c35422fffeb4127a1fafeb432d9e7379bbcb2d58e51'},
 'ci-source/procurement-pagination/procurement_consumer_association.py': {'bytes': 2864,
                                                                          'gitBlob': 'd4b9a52ef9a637681eff0dd3c1380b94a3c33791',
                                                                          'sha256': '42bf25ee9ea443787a45f2c4e5678cbe92d5bda53ca68400849ab2069049b6e9'},
 'ci-source/procurement-pagination/procurement_fixture_attribution.py': {'bytes': 7852,
                                                                         'gitBlob': 'e38a4930ea87424b99432bcd367c7edf3f7426d0',
                                                                         'sha256': 'b676e9dc3143089b73bde43b8aea98c3ff818e63434d41e57711f0c17065ce92'},
 'ci-source/procurement-pagination/procurement_hosted_binding.py': {'bytes': 4233,
                                                                    'gitBlob': '2b0f60b5792a2823b0435a4e747b6a20867a953c',
                                                                    'sha256': '04c266893ad5faf33906ee964e804a9e15eb127d6209250005b1622c9fa29b8c'},
 'ci-source/procurement-pagination/procurement_native_injections.py': {'bytes': 11214,
                                                                       'gitBlob': '6db709a0af7c8401f4f52be90db68da50e82423b',
                                                                       'sha256': '13df63423398950f751a06a2467ea3044468be2d76bb41a76cfaee749507f75f'},
 'ci-source/procurement-pagination/procurement_pagination_hosted_driver.py': {'bytes': 39917,
                                                                              'gitBlob': '75a821375780929a67428bf07c7debbff466158a',
                                                                              'sha256': 'b9514fe362e9c3a6e44b9824587179d36298b926677fd547122778514d13a3b0'},
 'ci-source/procurement-pagination/procurement_pagination_hosted_guards.py': {'bytes': 19286,
                                                                              'gitBlob': 'a159ecb4265a4130f5940a97385a3714f064f144',
                                                                              'sha256': '86ef6c8c7d1fcb8b020310fd5b47ecdd40629421d82b49ae4ecab8412ad16457'},
 'ci-source/procurement-pagination/reviewed-runtime-pins.json': {'bytes': 4102,
                                                                 'gitBlob': 'e379373cc9a74cd52d7abe6529538b9e5698bc9e',
                                                                 'sha256': 'ba4a46224cdf3074741a3070732735838c77a0ab82af5eb6489bae2b5d822060'},
 'ci-source/procurement-pagination/source-packet.zip': {'bytes': 17064,
                                                        'gitBlob': '90494701d623933f707ee56a573bf1a9f11468ad',
                                                        'sha256': 'd8748cf62c5ee7bd88b6cadbd949cb6056d4662d83e9153493328d0a95f06658'},
 'ci-source/procurement-pagination/tests/compile_source.py': {'bytes': 1311,
                                                              'gitBlob': '429d2c9eacd781757b006a5f64b654a2f62c81b7',
                                                              'sha256': 'e331c514bf950321e626b267955805c47245b81c91489e55045b7cdcc207086a'},
 'ci-source/procurement-pagination/tests/test_attribution.py': {'bytes': 12125,
                                                                'gitBlob': '481d80746cac0dfb291533b95e86a2e542b6ee58',
                                                                'sha256': 'fb908fcd9206f40161dead3959a5e187545b6738b267c3d81a5f8f6eec4ab0e3'},
 'ci-source/procurement-pagination/tests/test_binding.py': {'bytes': 6594,
                                                            'gitBlob': '4959690877076a25a9a41d5d5484901ba1a04a0b',
                                                            'sha256': 'bea6952a55f136ba7c64de9193c58cf04ae72c601e43d0fd3c75dbf5303c954e'},
 'ci-source/procurement-pagination/tests/test_command_cleanup.py': {'bytes': 13737,
                                                                    'gitBlob': 'b323ab6a7bee01879511e012c4063442b8b76007',
                                                                    'sha256': '08da8d1d74a1098c582fced1fff3588eb5994d331c129726ff64776099b0e2e6'},
 'ci-source/procurement-pagination/tests/test_injection.py': {'bytes': 9049,
                                                              'gitBlob': '3a33bff21a88e3e1cf15a38143685dc402ac520d',
                                                              'sha256': 'd935329e9bbee0550e2a59a4c04cb301498300359c92f4e6a3226cb0e58c4166'},
 'ci-source/procurement-po-header-red/Program.cs': {'bytes': 3674,
                                                    'gitBlob': '19d17888cd77004b42f290a3c0daad454dfd4b5e',
                                                    'sha256': 'afa62156da9a55476326bd9bfe1295a345f6fed72bfaaa437a5427ca93cbfef7'},
 'deploy/disabled/README.md': {'bytes': 1415,
                               'gitBlob': 'de212702aa794d005e6d31310694c8b0cb2ad494',
                               'sha256': '46c02f6ad7a694517ff040d1e15c98238f3b3369d4935df984add58cf7b1b12f'},
 'deploy/disabled/procurement-deployment.template.yaml': {'bytes': 2265,
                                                          'gitBlob': '7dbe1ee1932c2a0457aafae0eb3d0d184fd0efbb',
                                                          'sha256': '2ceec7ac2b3e365901f9cfe4e6c40d4408d9f344d5295bcc5fa78c4461c1d8f5'},
 'deploy/disabled/source-obligations.json': {'bytes': 3716,
                                             'gitBlob': 'a03b6ce18073a9cdd23d4fb7c67761005f5cbfb0',
                                             'sha256': '05b7a902850b31c448d35927b3839edcefd41270c4dbc7f5d8b65ffe2c25e61e'},
 'docs/Invoke-StartupArtifactProof.ps1': {'bytes': 6698,
                                          'gitBlob': '09a0611d4dc205b4e5f6b1322b7e855641c032c1',
                                          'sha256': 'd2841ee7208187d1e0d4605ebb49c4091c6a34f3887ed9f4d4fd0a9cfbbd1f0a'},
 'docs/design-artifacts/issue27-procurement-runtime-parity-red.cs.txt': {'bytes': 24006,
                                                                         'gitBlob': '1b6408bf653d4b116fe2d06bff8d45f0c23d3975',
                                                                         'sha256': 'ade96c73725baee64d838a4f35a0f511d1fa1e7db9972485902840caf5cbd91b'},
 'docs/migration/source-72eb9f1-purchase-order-header.json': {'bytes': 3982,
                                                              'gitBlob': '6ee7ab7c28fc6bed1100420f3967e445631a7860',
                                                              'sha256': '7ed297b7ef9a43e5f1cd60317acb5c8799f45839f33d8fa9d7d337291af5a4e7'},
 'docs/procurement-actual-auth-program-join-20261005.md': {'bytes': 3350,
                                                           'gitBlob': '7884299252f687c333ec3d14b7884c1d97e4a999',
                                                           'sha256': '7ea0fb6cb7a550e4a055c123c2edc58c393d710bc6a738de5db4d82c24157b52'},
 'docs/procurement-address-acceptance-20261003.md': {'bytes': 5362,
                                                     'gitBlob': '5cadca4ef777c4986adf6df6c3e974c6f893ac6c',
                                                     'sha256': '07fa4870b5f68f93a5ebd7ad338b24e2cb34b3618a005786859befdc2a225fd8'},
 'docs/procurement-authenticated-iam-20261005.md': {'bytes': 3049,
                                                    'gitBlob': '0fc0457ebe539d962653be7aa4de0ae43a628a63',
                                                    'sha256': '8ff238ac159260d8129c52aac410e23efbabada203d8ace450bdfb5ddf406ec9'},
 'docs/procurement-durable-create-design-20261001.md': {'bytes': 27423,
                                                        'gitBlob': '0bb7f0a5486cd8dfef474807df944af8a7ff56af',
                                                        'sha256': '79de2779a248d54e3e6dc6b26c8d9171db458f6d5e528e2692e10387aaa38fb6'},
 'docs/procurement-file-bucket-source-boundary-20261022.md': {'bytes': 5832,
                                                              'gitBlob': '389d8aba5a17755582926bc408341e4c4c9af94e',
                                                              'sha256': '8c14b35184caf29163568b25532a7d5425c432a91d0fc5ee88a1d17dba6725b8'},
 'docs/procurement-file-metadata-binding-contract.json': {'bytes': 53984,
                                                          'gitBlob': '2b690093dee9cad38773abc1009559f2eae45c18',
                                                          'sha256': 'd7decd4e79a5d0b590c466a779b9983971a224c8467e16f3ed31a7b5f2559c94'},
 'docs/procurement-focused-lifecycle-contract.json': {'bytes': 3674,
                                                      'gitBlob': 'efd1eee081b4b917330e4b8e8d176bf11156f23c',
                                                      'sha256': 'ce64e22696dad11ad706dba71b5da38ecfa8ebf6459e418f39d7a3f606574e78'},
 'docs/procurement-focused-workflow-contract.json': {'bytes': 8901,
                                                     'gitBlob': '5e2952e22083adb18d633b5e2e8a781bff3f5936',
                                                     'sha256': '9be8fd79d5f47fee695dd9ae26f2d6b5953b9cf1cd2cb4ca135aa3ed7de2e697'},
 'docs/procurement-header-ignored-fields-contract.json': {'bytes': 190807,
                                                          'gitBlob': 'cf3bbcddbe1001a042219456e07d15b675bb3365',
                                                          'sha256': '86d8561f37ba2347913608d6d59dc05ab148d8293814dcd420b2220d62744e2a'},
 'docs/procurement-master-query-contract.json': {'bytes': 1618,
                                                 'gitBlob': '0ce9f584afe54aede2da16ed10f10499a56138e0',
                                                 'sha256': '7bb47844212fb9e4318bd5d4b771facd3ab82e46074329cb798094fd06071d6a'},
 'docs/procurement-master-query-source-20261005.md': {'bytes': 2158,
                                                      'gitBlob': '04d6454d9dd4681da0677b0d38d5c02078495458',
                                                      'sha256': 'a7e0214c634fbbfcf57bb5eaa8e1d1f8cc7c4fcf880845da0e0176197314e043'},
 'docs/procurement-metadata-identity-contract.json': {'bytes': 115199,
                                                      'gitBlob': 'd984e8cdf2deefea3740077c012a2b865616d581',
                                                      'sha256': 'deee21c47b514702f4fc6becaec34fb1e45d15b1e592fd355e36fedab32c71ed'},
 'docs/procurement-metadata-ignored-audits-contract.json': {'bytes': 228634,
                                                            'gitBlob': 'e4ab24537a3ff28477c66d3adac52ba7ea311184',
                                                            'sha256': '062583576f82b6b2fcf034ad8514f24954765366e3dfe0329754f77ddfbfbeda'},
 'docs/procurement-object-name-source.md': {'bytes': 2048,
                                            'gitBlob': '55ee559c907b217ed364e52649d645be85a2c224',
                                            'sha256': '2cf9acda683fd526c2198770f1f9666c580bdcc823fc6a22ec6b42d50f26e90b'},
 'docs/procurement-po-header-hosted-red-contract.json': {'bytes': 32735,
                                                         'gitBlob': '621c3246cfba8c98638946ed913a234d1dcdeb38',
                                                         'sha256': '1ebfa3c05ea2ef9e029b45b079efbcbd3a7a70bd3830a251c08eb10086bbc3b0'},
 'docs/procurement-publisher-validation-20261001.md': {'bytes': 6272,
                                                       'gitBlob': 'c505c1a4b8844875ea059278ffbe08b526034d09',
                                                       'sha256': 'f88f1e029d46144191cf95641a7416394ac48191d60a721edf3a4eedf3aa4c4a'},
 'docs/procurement-runtime-parity-design-20261001.md': {'bytes': 35230,
                                                        'gitBlob': '26c881a524a67e43c9b7a879b8442b931ff6b2fb',
                                                        'sha256': '384ae5842c363606794420ef8cd787691f4deb3a318bd8cac4e9811c0d5e309d'},
 'docs/procurement-supplier-address-causal-contract.json': {'bytes': 14456,
                                                            'gitBlob': '44292d7ad1e23694ba34364dc7be8799e559bd13',
                                                            'sha256': 'fbd33b31b8ec68a95a4f50dd0b70986403b377bfcbb5146ec8dd3c9043b17bfe'},
 'docs/procurement-supplier-identity-contract.json': {'bytes': 72559,
                                                      'gitBlob': '951169829c8612c49f7f5c6f47aa70f8a2761cf6',
                                                      'sha256': 'a2b172a240017dd6df98de03dd31adb349a3f361ae0b48eec6fab34613fdc409'},
 'docs/procurement-supplier-ignored-audits-contract.json': {'bytes': 108947,
                                                            'gitBlob': '06919b220169d4dc38a06b969e98f00011d734b3',
                                                            'sha256': 'a96e51a4fbc230dfa3b04de66612b8933d17ed17d514488d4f470b1a36827a06'},
 'docs/startup-context-source-parity.md': {'bytes': 6470,
                                           'gitBlob': 'f99576f73b695b98a5c43c4e4fd5f998347a3d36',
                                           'sha256': '0e8f8300a16cd15536e5f3bb082a7c807d25162ec0aec58b8b70a03e42e76382'},
 'docs/supplier-address-parent-audit-source-20261023.md': {'bytes': 10553,
                                                           'gitBlob': 'fec8cba2b5856efbdf41ffc03597b70956076a8d',
                                                           'sha256': 'ff99569027156f376d67cc12f3adea4e5c27706cb46495cb388921a038f20c6e'},
 'docs/supplier-mutation-original-boundaries-20261022.md': {'bytes': 5355,
                                                            'gitBlob': 'ba68a35daed7ddc23496d680ff893593c0503a61',
                                                            'sha256': 'aa6d7a0b93821d37526726840ceda045db1d6c16bee8250e66d0599a6e84a9f4'},
 'eng/commerce-source-intake/README.md': {'bytes': 2227,
                                          'gitBlob': 'a04580ca9cb02b6e70b85d9be695d70b65702263',
                                          'sha256': '30f998197a08ea1e03132275bb286075ecec3c30e9794bc744ec857ab1d41bc8'},
 'eng/commerce-source-intake/capsule.zip': {'bytes': 423218,
                                            'gitBlob': 'a4354aceccc65c09f5f1f09313fe2dcdf0d56e94',
                                            'sha256': '7d824256f061dae0e5890b475419862c18d328dfe70fe92a64fbfad7cd150c9e'},
 'eng/commerce-source-intake/commerce_lane_policy.py': {'bytes': 236,
                                                        'gitBlob': 'b5d43db8b7f25b491358b5073a2cca58d46cb7ae',
                                                        'sha256': 'a4e25570c10eb5abd3d2a361c023a76870a5638c12a6331795c63db7008cfd6a'},
 'eng/commerce-source-intake/commerce_source_adapter_v1.py': {'bytes': 7476,
                                                              'gitBlob': 'dbbfcc998a9773e2b0487019d43394e75496a528',
                                                              'sha256': '9ddd09bd120d1f79bd4b4581cd3e4bbcc52e0216fe8a632619e25e7bf6e81e15'},
 'eng/commerce-source-intake/policy.json': {'bytes': 135346,
                                            'gitBlob': '9c5db39977ad82d8345651145f85f8b93babf6de',
                                            'sha256': 'b85e966fa74cfa5aa022fc502f56038d9105d3dece17612196dbdd6a89d8258c'},
 'eng/commerce-source-intake/provenance.json': {'bytes': 1063,
                                                'gitBlob': 'ad7a0a839c0a23ae453cb3a861d1478221f18144',
                                                'sha256': 'a28b3db07c7b6c2058a9be58c4b1a8d26252db616e0ab7e95429e7222eb84749'},
 'eng/commerce-source-intake/run_commerce_source_intake_v1.py': {'bytes': 5397,
                                                                 'gitBlob': '5628fef5f29bf4040a81cab091e174eb2c6263ff',
                                                                 'sha256': 'e58c74b9f092b10a30ffa4b30b998041ea5e68e677bfc973f79530812171e349'},
 'eng/commerce-source-intake/sealed_source_capsule.py': {'bytes': 12296,
                                                         'gitBlob': 'cab6997ff2af48bdd4ac7e9240cd12d01e5b3190',
                                                         'sha256': '44a8a5accac9da11422d606be02fe28487642215df511b5f1c4284296a453ee2'},
 'eng/commerce-source-intake/test_commerce_source_adapter_v1.py': {'bytes': 7679,
                                                                   'gitBlob': '5401b7b6ba7c262aa7640cc872ac7264037b6068',
                                                                   'sha256': 'a797fa07e8e84fc8299fee584da8792f1f0edde2490a240557b66cd2a0c11b6e'},
 'eng/commerce-source-intake/test_commerce_transport_entrypoint_v1.py': {'bytes': 9946,
                                                                         'gitBlob': 'd17469897f09ad7e64aa06aa0fc1e1fd6cbc7a00',
                                                                         'sha256': '8cea286be6b07c28c9a7d71198a4e23d463ab1fc8111a4f4ae7a30c4b2870fda'},
 'nuget.config': {'bytes': 197,
                  'gitBlob': '765346e5343d46ac83654843869dc06b65b2bdc4',
                  'sha256': 'aec93b5637ab6d62470979a008990a4a336a287ab83a3f2541849ae735674055'},
 'scripts/Render-DormantLegacyProcurementDeployment.ps1': {'bytes': 1853,
                                                           'gitBlob': 'ce5eaa9fbdc5bdd0bbf88fbce8af572331b9a594',
                                                           'sha256': 'cd72bf4686d71a19d5e08903a57b622a2eb7ab7ee3ffd3a6021914e37eb82aba'},
 'scripts/observe-file-metadata-providers.py': {'bytes': 15472,
                                                'gitBlob': 'caa40a34242f259cf0582cc5374c9edb0416d78d',
                                                'sha256': '1f87b33d5a0c1d9af6b9d1f16998922bc24c47f8e8187968ee33017a9fa4fa80'},
 'scripts/observe-header-ignored-fields-providers.py': {'bytes': 15496,
                                                        'gitBlob': '9e3ce41ef9d13090b0b38dc694b8c03b557c51e9',
                                                        'sha256': '9e31c31416f3d3822ab399913f7c34e4a4f682eaf406d6f0b41757f406ba66d6'},
 'scripts/observe-metadata-identity-providers.py': {'bytes': 15493,
                                                    'gitBlob': 'bdd2544a6ff844d6500512db9ac255192def30fb',
                                                    'sha256': '41d66243db55e9efa80d42a200c6f444512af3bb1da266cb2353cd3a9d9cf17d'},
 'scripts/observe-metadata-ignored-audits-providers.py': {'bytes': 15506,
                                                          'gitBlob': 'c187747f8d602bb015602e4acfbf8bab80a03b37',
                                                          'sha256': 'abe1b682f6e2103449c7b0e3ae749d7ac0f20d2bbf97c7c9965f5f83ff75ad21'},
 'scripts/observe-supplier-address-providers.py': {'bytes': 14162,
                                                   'gitBlob': 'f3a81f3214e59c52c53a2d8f5e2808285988ca75',
                                                   'sha256': '1f76d46e26d8553598f01fff7d7f4bc95ce42febd56125beea2524233d411063'},
 'scripts/observe-supplier-identity-providers.py': {'bytes': 15535,
                                                    'gitBlob': '15b7a3e27e6e468f1f490ffb019eaede8f7239c6',
                                                    'sha256': '849ba7ce84b0475f18636e18cb7d0cfc788201a0ef0b8e4c03b0b3e54fc1a515'},
 'scripts/observe-supplier-ignored-audits-providers.py': {'bytes': 15503,
                                                          'gitBlob': 'd35a08ddc313367c2a549ec770bb42127f209698',
                                                          'sha256': 'db5c6f96a2195af0be220b676747d8e3b05a014ead3a48ae3e216c5019ae3dc3'},
 'scripts/prepare-file-metadata-baseline.py': {'bytes': 13802,
                                               'gitBlob': '56f24eb9163a284a81b1a9d21b6a29f2f00adb6d',
                                               'sha256': '2776de9decd37817db4de088f5fb617762ad26f9114d4a9c934edb285f2f36f0'},
 'scripts/prepare-header-ignored-fields-baseline.py': {'bytes': 29390,
                                                       'gitBlob': '9837224e836dff6b6a8ee2d3ba2e4ca49f6ec873',
                                                       'sha256': 'e9c5f5a94e6555e055907187bbc792ade61c0f863441b1b798a0c8c6f2d82d82'},
 'scripts/prepare-metadata-identity-baseline.py': {'bytes': 26675,
                                                   'gitBlob': 'a3b423eaeee22bb5ba8893ef90b96b4cf08573f1',
                                                   'sha256': '35285329daf1a2b877b3ef51c68a5de04648cc0e02174fb647e8909547f53f2f'},
 'scripts/prepare-metadata-ignored-audits-baseline.py': {'bytes': 27437,
                                                         'gitBlob': '4f1e2f7fb8c8767ef79b612320d78dee20674d70',
                                                         'sha256': '783ef496eca1ac96bc440b77d26ac797a3f4b6f32bc4cece834d2815b9f96381'},
 'scripts/prepare-supplier-address-causal-baseline.py': {'bytes': 4223,
                                                         'gitBlob': 'dfd512b988182b2126a18a7d273bd88e56473a03',
                                                         'sha256': '379cb1ebd190db7169704d912dfa805870b590f23211a7ee917960f7efaa31f5'},
 'scripts/prepare-supplier-identity-baseline.py': {'bytes': 14624,
                                                   'gitBlob': 'b51d15c92ac269c86d2c24a0a601343f57364d2d',
                                                   'sha256': '174b6ae240b2382479dc748264f89294b1b755bd9d334fda17097419cd6bbe99'},
 'scripts/prepare-supplier-ignored-audits-baseline.py': {'bytes': 28202,
                                                         'gitBlob': 'f5413a775d9fba84812d60533391e2d74bf599b7',
                                                         'sha256': '9e06de12b2d0c995a57f1a081b3c21fc3bf8c08059a76e5557c0c671a550e7cf'},
 'scripts/procurement_address_null_consumer.py': {'bytes': 12667,
                                                  'gitBlob': '170bc6d1d77be35fdbe86845b7c5686279df32cf',
                                                  'sha256': 'fbbcf9a4c028059c6636cd6b3087216552d51e19a2cdb2f7179bddd924ea0062'},
 'scripts/procurement_artifact_transport_consumer.py': {'bytes': 6099,
                                                        'gitBlob': '7b0152fa302b565e3c1dee6f6e9a72f30ef109c5',
                                                        'sha256': '646eeebe5df97543e6891d8453b15e9520bcde3e865baa66a4584a1f5c97bac7'},
 'scripts/require-metadata-identity-admission.py': {'bytes': 3583,
                                                    'gitBlob': '0c91e5b94fa2ddaeb5e602ebfa68e242efd81a7a',
                                                    'sha256': '0dbb7c4e4fac249912b58f54876a9a341216beac495a14f1a75b325ffe7d4f9e'},
 'scripts/supplier_address_owned_processes.py': {'bytes': 7949,
                                                 'gitBlob': 'd96fdb5bf589c7aef97ca8136b20e28f29669bd4',
                                                 'sha256': 'e50fc5257431d13279e950d805816c2472704af0f1b39045475f1310a0065deb'},
 'scripts/test_file_metadata_binding_results.py': {'bytes': 37183,
                                                   'gitBlob': '93d47d4fe880add749a36de5376be1f10f540991',
                                                   'sha256': '3b2ca20eb125affbe8131d06f270562dd6e8ceeb1463a156a70e186522ee331f'},
 'scripts/test_focused_workflow_results.py': {'bytes': 12649,
                                              'gitBlob': '83e45737d20ae821d6d3e57cce80d0b863431cba',
                                              'sha256': 'f852b3fd701ebf6df9fb0dcb67efb99b6b920dbaede94e37a0957bf198465679'},
 'scripts/test_header_ignored_fields_results.py': {'bytes': 45772,
                                                   'gitBlob': 'e5483b80062a9ba7d222b096d92612415f4f23bc',
                                                   'sha256': 'ca0cce544c4ca25c0275a9aa0d400e7546cb39efe1ebe451014c94de034b64ea'},
 'scripts/test_metadata_identity_results.py': {'bytes': 47347,
                                               'gitBlob': '6d12f0c79633411dfa815fd0feb5741042e752d6',
                                               'sha256': '9e0862c6a4cb3d7c5960c89281bd7955f99554e271934ae75f2589b186593864'},
 'scripts/test_metadata_ignored_audits_results.py': {'bytes': 46008,
                                                     'gitBlob': '3e7beb6aecb6df0ec20d9a37a6d7037310f8f697',
                                                     'sha256': '31866f1b45dfff003028780800e28fadd6b648546334498dd41dc79986179e22'},
 'scripts/test_po_header_hosted_red.py': {'bytes': 39025,
                                          'gitBlob': '67504b5e4727de73d13044b15262b7e8ddcb17f5',
                                          'sha256': '60c9dab1a3fa6b310281221d9bc625e37859e8c0cfaf38491af1a09aaf2259d4'},
 'scripts/test_procurement_address_null_consumer.py': {'bytes': 20646,
                                                       'gitBlob': '6069d40cedf4b4f46d2bc29adcc3bad0c867b120',
                                                       'sha256': '34f0a4923f8dbcee49638b07f737b32c4e9fcbb5c762570332b74648cc48a689'},
 'scripts/test_procurement_artifact_transport_consumer.py': {'bytes': 4233,
                                                             'gitBlob': 'f31d246ebe95b6ef82035c3b479068a0188ba0bb',
                                                             'sha256': '58f7d1b5d144ed760947da987bf6cb84a5e05861c7bd1eb417d4b225231be9dc'},
 'scripts/test_procurement_auth_program_inputs.py': {'bytes': 25546,
                                                     'gitBlob': '9fed6097fc3bf9214cb07589f32668cad92e5746',
                                                     'sha256': 'e6c1f1fa17fb64139ca2685faacedc1236e16db3545df29243b1ce032c2f7a41'},
 'scripts/test_procurement_health_aliases.py': {'bytes': 7240,
                                                'gitBlob': '72dc1c4eef107cedfdc03c1c3bb9d5cc560c2b44',
                                                'sha256': '1f2d39936fefec0f50a8f512ab3004cd9173978badc9028048981774f94f402d'},
 'scripts/test_procurement_string_boundaries.py': {'bytes': 10562,
                                                   'gitBlob': '0eb2b71c1aa56bc742500eba0b51b7935e3bf810',
                                                   'sha256': '1cc296372f08738d39dc58815a0418684e2d0afdef3bc6e6b662f0980e7a7fbd'},
 'scripts/test_query_fixture_encoding.py': {'bytes': 1128,
                                            'gitBlob': 'c431b368af34dd2f1c7c3b966825b2e68c0808ab',
                                            'sha256': 'b934418cab8122a52165d0f3eca4d13f0028de687ea2c7472b57c6fa28e79931'},
 'scripts/test_supplier_address_causal_results.py': {'bytes': 21957,
                                                     'gitBlob': 'd30992eccec81d3214d61371c9d8e3ff8c97c1e2',
                                                     'sha256': '7473edeee54f382b44765c428743309898df3882f958a67c559300189cc45f28'},
 'scripts/test_supplier_address_provider_observation.py': {'bytes': 24109,
                                                           'gitBlob': 'c78d8e8dc5d8e000d26eeebeb2966b9ebcf9286b',
                                                           'sha256': '7027f4c4c7857a004d55b2e446cc8be38843c86583acbfba02b36c1372081282'},
 'scripts/test_supplier_identity_results.py': {'bytes': 31934,
                                               'gitBlob': 'da10ba96f75b89c14ab43eeef78d5a687597fd47',
                                               'sha256': '67f70c9a089cea19bc46437b92e5adabeffd2bb6cbb87f8c5925b9774daf0e6c'},
 'scripts/test_supplier_ignored_audits_results.py': {'bytes': 45818,
                                                     'gitBlob': 'bc864396d9da3c8d074618b7280f347ea6755932',
                                                     'sha256': '7aa5d0256f7adbf8e61fb013b6c658f6418dd313115e0d25e471c9683e34fc52'},
 'scripts/test_supplier_parent_audit_consumer.py': {'bytes': 5380,
                                                    'gitBlob': 'adab41322af29c140e82923e335d0a6399abbb1c',
                                                    'sha256': 'cfe4f5387898b0f509f851f9d6cbf7599e0f89a8fead30da97fd78a7c44607a1'},
 'scripts/test_supplier_parent_audit_harness_consumer.py': {'bytes': 7630,
                                                            'gitBlob': '40db8787cd5f6d24b726814aef5967a8c047cd1b',
                                                            'sha256': '7179a781782f468deaf336d71478dc6755775b6cfcac8ba77a6a7b225c7991e8'},
 'scripts/tests/test_dormant_deployment.py': {'bytes': 6982,
                                              'gitBlob': '899e3d3a833acfd0aef475a57f23fcf1938e3f2e',
                                              'sha256': '59c90d3361dfcb67a7e0f591092ef605aab94492e73c10ca0bc80f3e38f6ca44'},
 'scripts/verify-file-metadata-binding-results.py': {'bytes': 11631,
                                                     'gitBlob': 'bc189f226d5038f9729b1c8f0827ceacd440238f',
                                                     'sha256': '0b7d46e175101a962f9d93cc10de57941d6d8647920dbe6087eab58fb96e1773'},
 'scripts/verify-focused-lifecycle-results.py': {'bytes': 2009,
                                                 'gitBlob': '566101c201cd67931f76ef77eb94d86430473c88',
                                                 'sha256': 'f07e76f274e205c7626b78573bae0252e4d33966c33cc1d2080c2f9da0ce47dd'},
 'scripts/verify-focused-workflow-results.py': {'bytes': 5775,
                                                'gitBlob': '4ee7a1337d00fb8db29ca20af80911cd48460335',
                                                'sha256': '7e4aadc17a6fa4b48eee9cf39ea7c5c8edf55fbb11746f7db74d74bc40b9b819'},
 'scripts/verify-header-ignored-fields-results.py': {'bytes': 13571,
                                                     'gitBlob': '009579c8ec2790bd0d0338a4fd61cb083cfdbcd6',
                                                     'sha256': '8b864d1b74f500e4f64e267a533fcae775389485cb22731d1e42a8557f014b3b'},
 'scripts/verify-master-query-results.py': {'bytes': 1982,
                                            'gitBlob': '30d09e32ecabf41e0b6b57755a716af63b908867',
                                            'sha256': '0692ff2e35d45b8215c908fafb2fb8dc3867f084ac0ea3f2bab8ffdaf074c7fe'},
 'scripts/verify-metadata-identity-results.py': {'bytes': 13481,
                                                 'gitBlob': 'a1cb8d97044e6c4aa9da33549e967551074b616d',
                                                 'sha256': '5a54a6b559b2147cf48aa8d5a94f68c6864f317685909f769e7f57607a4d0a95'},
 'scripts/verify-metadata-ignored-audits-results.py': {'bytes': 13230,
                                                       'gitBlob': 'ffb85569c189055a9fb8a2ae66aaa8cd6d3c8005',
                                                       'sha256': '4b8c6360978d077eab829471e08578b4658c464d19f6eea52a2a64a5323701d3'},
 'scripts/verify-po-header-hosted-red.py': {'bytes': 33646,
                                            'gitBlob': '12c5f6affdf4eab174795b83d86daf7cdae07cd4',
                                            'sha256': 'b172876c2fb67c3142d20a7110beaca4ad1e4042b1abdd15921e4cbb59bc282b'},
 'scripts/verify-procurement-auth-program.py': {'bytes': 47226,
                                                'gitBlob': '1e5cb24cda948f01e16f9a7596fc0a426b601d21',
                                                'sha256': 'd472387f802ee02c8f8adefb8fa7add0ffa46912c97a1e6ea280a5e465f8a167'},
 'scripts/verify-procurement-defaults-deadline.py': {'bytes': 2649,
                                                     'gitBlob': '6d1c14c390db0fab67b7774834270d41fa5a8722',
                                                     'sha256': '9805f3e1ccddbcce2f941b2ac1bc8a8f5b69820d87ac374fc180344d56a2b3db'},
 'scripts/verify-procurement-health-aliases.py': {'bytes': 8446,
                                                  'gitBlob': '08e2b6ca6a0dfc00408ae0dccbd11565a051e218',
                                                  'sha256': '7b2249f1050022aa9b5059dab5bdc4bdad9a4d9d0984a7e3b301ae422497ffa5'},
 'scripts/verify-procurement-literal-boundaries.py': {'bytes': 7876,
                                                      'gitBlob': '46717e5dccd07829ab719a599f256053a5bccc48',
                                                      'sha256': 'c0ec211934f613dc5a5d9f23ff1672650281c80028e5a118f946438e916ac396'},
 'scripts/verify-procurement-nullable-sorts.py': {'bytes': 2837,
                                                  'gitBlob': '5ad589f506aa2b010b35367431b95ef437d67c77',
                                                  'sha256': '4d8adabefd898d6c9eb88dbec0e08ee75da855a713e63c6f3ce3779e38e9aeff'},
 'scripts/verify-procurement-string-boundaries.py': {'bytes': 11049,
                                                     'gitBlob': '891db41d6288a77092aeb9b5590e524a2576f72e',
                                                     'sha256': '767b3c28e8544a8cae9940c4aff8b4b7377f70307b6ff31d6c7658c7d2f46f6b'},
 'scripts/verify-purchase-order-header-results.py': {'bytes': 19980,
                                                     'gitBlob': 'f4e1656678e823c181aa162570e9edb15cb95b82',
                                                     'sha256': '10f6ebb7932a65312842cc8a2aaf95b5d844ea662a8a2a6b26694ebc2d992a8e'},
 'scripts/verify-query-fixture-encoding.py': {'bytes': 1070,
                                              'gitBlob': '5cca199ed405aeb9c777fabf8aba6374abc4b7a6',
                                              'sha256': '40a6ab32450c32c2bddcab1a178ebd668cc91319117934c13f52970206a6abb5'},
 'scripts/verify-runner-coverage.py': {'bytes': 2085,
                                       'gitBlob': '17a518e5ab57caa59b4a5f54349f8c0e6b179e58',
                                       'sha256': 'ad67dd8f9cb3654e388dd07c3cba8b2644ac0c3f8ceac2c2fcfd172d5b0cec93'},
 'scripts/verify-supplier-address-causal-results.py': {'bytes': 9708,
                                                       'gitBlob': '4b077751ebf9e61de97ee16dc1c57216598e59c7',
                                                       'sha256': '214ce6f030948793d1401f3b4b62f7801883ea3514b7e1ce0f4e7c0130d4c45b'},
 'scripts/verify-supplier-identity-results.py': {'bytes': 13074,
                                                 'gitBlob': 'bbadbca13c01738aa29c4fcb92d8d62eba2e19d7',
                                                 'sha256': 'd85e60eb1dcd236ba476e9d99d097e323e04b4cec363c7cf87c111ffee5922be'},
 'scripts/verify-supplier-ignored-audits-results.py': {'bytes': 13227,
                                                       'gitBlob': '2b718a0b66baeab9ee321f23482df27addabd9f3',
                                                       'sha256': 'f3141468b8b0dd7dc557c24a144d5cb5ea834d2916f4a0edf973513b1f9ab023'},
 'tools/ProcurementAuthProgram.Tests/AuthProgramProcurementJoinTests.cs': {'bytes': 22800,
                                                                           'gitBlob': 'b3af05f512e481e0807bc5c841d3432b0ba87c08',
                                                                           'sha256': 'cb30837c832247aaf1be11518a2e4c435c42cdbb276ec1a14af060f32d8a955f'},
 'tools/ProcurementAuthProgram.Tests/OwnedCleanup.cs': {'bytes': 1966,
                                                        'gitBlob': 'faeb6bc3057ea29a1f9df408ee0eef06d19e86fa',
                                                        'sha256': '5c1a9419c88c9274ba30835353d2400e0d6830464793d12698c8cdd48645a133'},
 'tools/ProcurementAuthProgram.Tests/Procurement.AuthProgram.Tests.csproj': {'bytes': 1274,
                                                                             'gitBlob': '94a238353a17cbc811af5cf8afdadbea26587ab6',
                                                                             'sha256': 'e6f812938471665dee5d238c59dac30a1005a5a64b43f01b6b4deb8701bf9327'},
 'tools/ProcurementAuthProgram.Tests/public-graph-accepted-9c801.json': {'bytes': 1940,
                                                                         'gitBlob': 'a7682b53f717748c36898f252ada11a74f5331b3',
                                                                         'sha256': '6ea6cb5c92569c2134aa348e6756ffdd55612f1e9fea162886d7232bf585031a'},
 'tools/ProcurementAuthProgram.Tests/public-graph-address-country-id.json': {'bytes': 124119,
                                                                             'gitBlob': 'e433e128dac8a930b2e8b01f9639ec92f848aa4d',
                                                                             'sha256': '4a7deb0c024900377795e20f2b0521cffd0f045913dfbf1f97e05a1bf966e9f3'},
 'tools/ProcurementAuthProgram.Tests/public-graph-child-replay.json': {'bytes': 19184,
                                                                       'gitBlob': '3105f75f8da062c3b3d903aece003593f6997b72',
                                                                       'sha256': 'd4aab5b24027fb666b8571c67450c59cd6b188970b34818fa308b34e215edd1a'},
 'tools/ProcurementAuthProgram.Tests/public-graph-file-bucket.json': {'bytes': 16939,
                                                                      'gitBlob': 'd18e8360b1719e325695577151b33ba2ec968ad9',
                                                                      'sha256': 'd5890949f9f397c16fc3ca225993946f9abf8efef866c20e82653210724884a8'},
 'tools/ProcurementAuthProgram.Tests/public-graph-file-metadata-binding.json': {'bytes': 32086,
                                                                                'gitBlob': '09a9173a32edeef0d372c44b4ae8f0eb99e444c0',
                                                                                'sha256': '47c06849201f62ac58d01da3043eebe0e07a2b6ba64b20c586fee882d3dee1dd'},
 'tools/ProcurementAuthProgram.Tests/public-graph-header-contact-ignored-fields.json': {'bytes': 84831,
                                                                                        'gitBlob': '8abb62f1d27efba94f2b54395e3bbda77a9a786e',
                                                                                        'sha256': '53ab8da5c591279c47233bf1e1c6ce26f90fa2e28f2744b81148bd20c632c90d'},
 'tools/ProcurementAuthProgram.Tests/public-graph-header-ignored-fields.json': {'bytes': 71711,
                                                                                'gitBlob': '185048d4d5f6613bcb993faf1b9cf77f23ba25ec',
                                                                                'sha256': '92f6292a914805ef7a5895578cae2da6af2af4f8adcef69075a5b65982a009be'},
 'tools/ProcurementAuthProgram.Tests/public-graph-metadata-ignored-audits.json': {'bytes': 110978,
                                                                                  'gitBlob': '8bec326c5639c6c437abbb3926bf2000bd3ddd8e',
                                                                                  'sha256': '3ca45a0827fea6653f6fd0e4d3966f363bb013e418fe20e627c82016d0fd6f97'},
 'tools/ProcurementAuthProgram.Tests/public-graph-metadata-ignored-identity.json': {'bytes': 58812,
                                                                                    'gitBlob': 'd5ec8073e418e461e61e0fffc5dda47318b95861',
                                                                                    'sha256': '3ebc8ce7a0a5ba574a59ce17d7d0799886eecb02ce4c59dae9f8d74b671d2f2e'},
 'tools/ProcurementAuthProgram.Tests/public-graph-purchase-order-address.json': {'bytes': 19491,
                                                                                 'gitBlob': 'e8343a3795e715632a9d5856b9b2f5080066e20a',
                                                                                 'sha256': '9a4334ef83b14ac2e20fca23599ad2e86cbcacdb2e216d2bf40420b37c96c97f'},
 'tools/ProcurementAuthProgram.Tests/public-graph-source-body-input.json': {'bytes': 138331,
                                                                            'gitBlob': '0a3573be3d7fa1d08a6071b71ed54449c9a3c578',
                                                                            'sha256': '65f61c83ca0f2eeb653bf7fdf85fefeb22c85552b44f49aec68fce4c1db24192'},
 'tools/ProcurementAuthProgram.Tests/public-graph-supplier-address.json': {'bytes': 16635,
                                                                           'gitBlob': '087837bd5777bc41880f512ffbafb8815dd4c863',
                                                                           'sha256': '15aefdb6d7d587b3ca9c6c9183f732dc85ab8df0974a8b6ab1f416f7adc73177'},
 'tools/ProcurementAuthProgram.Tests/public-graph-supplier-ignored-audits.json': {'bytes': 97827,
                                                                                  'gitBlob': '45dd7bd104ef039c58eed5ce19b7ef81de2b9e20',
                                                                                  'sha256': 'a97f8ef186e665d0e9610fcdbfc566172bc7038f6d7b82897ddfa21b52798057'},
 'tools/ProcurementAuthProgram.Tests/public-graph-supplier-ignored-identity.json': {'bytes': 45305,
                                                                                    'gitBlob': 'dd16549fda20264df88d58ea201ba8cad98c0daf',
                                                                                    'sha256': 'af852115e36d3c8bc9f2b4b38f3b5287cd85aaeaaa8f6bc8b52bb4393c72793b'},
 'tools/ProcurementAuthProgram.Tests/public-graph-supplier-omitted-size.json': {'bytes': 152746,
                                                                                'gitBlob': '167399ff7acfd9e298a257f9f856090f9b3d1b3d',
                                                                                'sha256': '97363e10747b4c3ad5d84c1da6a4456190388ab1d09f831f713e822f2a115d78'},
 'tools/ProcurementAuthProgram.Tests/public-graph.json': {'bytes': 13061,
                                                          'gitBlob': '7cf8f0207bf5fc3bee37b67f61762359550c7c7b',
                                                          'sha256': '205063c79697948343ba659b13757b68ef4814d1b62861484a1dd90c0b8e7d41'}}
ARCHIVES = {'Directory.Build.props': {'archive': 'scripts/dependency-predecessors/main-ebf-00.bin',
                           'bytes': 515,
                           'gitBlob': 'b47c8d23651f11ea8366bb63f4520fb8de6c6df3',
                           'sha256': 'b03b93e505f9bd0f5d396c5041d9b35d6cfccb454384ba8151e55e05edf45083'},
 'Legacy.Maliev.ProcurementService.Api/Legacy.Maliev.ProcurementService.Api.csproj': {'archive': 'scripts/dependency-predecessors/main-ebf-01.bin',
                                                                                      'bytes': 1572,
                                                                                      'gitBlob': '30c131eb10c554b445e878c0b148cbe79d8c7cd3',
                                                                                      'sha256': '27bbc5f9f020fde78ff975ad1bc653fa117eb822d3e32f981901b0e43cac5126'},
 'Legacy.Maliev.ProcurementService.Data/Legacy.Maliev.ProcurementService.Data.csproj': {'archive': 'scripts/dependency-predecessors/main-ebf-02.bin',
                                                                                        'bytes': 1182,
                                                                                        'gitBlob': 'c152c047af1ddb1bcedccf08b25d6a03320d34f3',
                                                                                        'sha256': 'd30612eef15d7e780e32dde8d14f4e7ad1ba821cc553f72a7e16930322185161'},
 'scripts/prepare-file-metadata-baseline.py': {'archive': 'scripts/dependency-predecessors/main-ebf-03.bin',
                                               'bytes': 13802,
                                               'gitBlob': '56f24eb9163a284a81b1a9d21b6a29f2f00adb6d',
                                               'sha256': '2776de9decd37817db4de088f5fb617762ad26f9114d4a9c934edb285f2f36f0'},
 'scripts/prepare-header-ignored-fields-baseline.py': {'archive': 'scripts/dependency-predecessors/main-ebf-04.bin',
                                                       'bytes': 29390,
                                                       'gitBlob': '9837224e836dff6b6a8ee2d3ba2e4ca49f6ec873',
                                                       'sha256': 'e9c5f5a94e6555e055907187bbc792ade61c0f863441b1b798a0c8c6f2d82d82'},
 'scripts/prepare-metadata-identity-baseline.py': {'archive': 'scripts/dependency-predecessors/main-ebf-05.bin',
                                                   'bytes': 26675,
                                                   'gitBlob': 'a3b423eaeee22bb5ba8893ef90b96b4cf08573f1',
                                                   'sha256': '35285329daf1a2b877b3ef51c68a5de04648cc0e02174fb647e8909547f53f2f'},
 'scripts/prepare-metadata-ignored-audits-baseline.py': {'archive': 'scripts/dependency-predecessors/main-ebf-06.bin',
                                                         'bytes': 27437,
                                                         'gitBlob': '4f1e2f7fb8c8767ef79b612320d78dee20674d70',
                                                         'sha256': '783ef496eca1ac96bc440b77d26ac797a3f4b6f32bc4cece834d2815b9f96381'},
 'scripts/prepare-supplier-identity-baseline.py': {'archive': 'scripts/dependency-predecessors/main-ebf-07.bin',
                                                   'bytes': 14624,
                                                   'gitBlob': 'b51d15c92ac269c86d2c24a0a601343f57364d2d',
                                                   'sha256': '174b6ae240b2382479dc748264f89294b1b755bd9d334fda17097419cd6bbe99'},
 'scripts/prepare-supplier-ignored-audits-baseline.py': {'archive': 'scripts/dependency-predecessors/main-ebf-08.bin',
                                                         'bytes': 28202,
                                                         'gitBlob': 'f5413a775d9fba84812d60533391e2d74bf599b7',
                                                         'sha256': '9e06de12b2d0c995a57f1a081b3c21fc3bf8c08059a76e5557c0c671a550e7cf'},
 'scripts/test_file_metadata_binding_results.py': {'archive': 'scripts/dependency-predecessors/main-ebf-09.bin',
                                                   'bytes': 37183,
                                                   'gitBlob': '93d47d4fe880add749a36de5376be1f10f540991',
                                                   'sha256': '3b2ca20eb125affbe8131d06f270562dd6e8ceeb1463a156a70e186522ee331f'},
 'scripts/test_header_ignored_fields_results.py': {'archive': 'scripts/dependency-predecessors/main-ebf-10.bin',
                                                   'bytes': 45772,
                                                   'gitBlob': 'e5483b80062a9ba7d222b096d92612415f4f23bc',
                                                   'sha256': 'ca0cce544c4ca25c0275a9aa0d400e7546cb39efe1ebe451014c94de034b64ea'},
 'scripts/test_metadata_identity_results.py': {'archive': 'scripts/dependency-predecessors/main-ebf-11.bin',
                                               'bytes': 47347,
                                               'gitBlob': '6d12f0c79633411dfa815fd0feb5741042e752d6',
                                               'sha256': '9e0862c6a4cb3d7c5960c89281bd7955f99554e271934ae75f2589b186593864'},
 'scripts/test_metadata_ignored_audits_results.py': {'archive': 'scripts/dependency-predecessors/main-ebf-12.bin',
                                                     'bytes': 46008,
                                                     'gitBlob': '3e7beb6aecb6df0ec20d9a37a6d7037310f8f697',
                                                     'sha256': '31866f1b45dfff003028780800e28fadd6b648546334498dd41dc79986179e22'},
 'scripts/test_po_header_hosted_red.py': {'archive': 'scripts/dependency-predecessors/main-ebf-13.bin',
                                          'bytes': 39025,
                                          'gitBlob': '67504b5e4727de73d13044b15262b7e8ddcb17f5',
                                          'sha256': '60c9dab1a3fa6b310281221d9bc625e37859e8c0cfaf38491af1a09aaf2259d4'},
 'scripts/test_procurement_address_null_consumer.py': {'archive': 'scripts/dependency-predecessors/main-ebf-14.bin',
                                                       'bytes': 20646,
                                                       'gitBlob': '6069d40cedf4b4f46d2bc29adcc3bad0c867b120',
                                                       'sha256': '34f0a4923f8dbcee49638b07f737b32c4e9fcbb5c762570332b74648cc48a689'},
 'scripts/test_procurement_auth_program_inputs.py': {'archive': 'scripts/dependency-predecessors/main-ebf-15.bin',
                                                     'bytes': 25546,
                                                     'gitBlob': '9fed6097fc3bf9214cb07589f32668cad92e5746',
                                                     'sha256': 'e6c1f1fa17fb64139ca2685faacedc1236e16db3545df29243b1ce032c2f7a41'},
 'scripts/test_supplier_identity_results.py': {'archive': 'scripts/dependency-predecessors/main-ebf-16.bin',
                                               'bytes': 31934,
                                               'gitBlob': 'da10ba96f75b89c14ab43eeef78d5a687597fd47',
                                               'sha256': '67f70c9a089cea19bc46437b92e5adabeffd2bb6cbb87f8c5925b9774daf0e6c'},
 'scripts/test_supplier_ignored_audits_results.py': {'archive': 'scripts/dependency-predecessors/main-ebf-17.bin',
                                                     'bytes': 45818,
                                                     'gitBlob': 'bc864396d9da3c8d074618b7280f347ea6755932',
                                                     'sha256': '7aa5d0256f7adbf8e61fb013b6c658f6418dd313115e0d25e471c9683e34fc52'},
 'scripts/verify-po-header-hosted-red.py': {'archive': 'scripts/dependency-predecessors/main-ebf-18.bin',
                                            'bytes': 33646,
                                            'gitBlob': '12c5f6affdf4eab174795b83d86daf7cdae07cd4',
                                            'sha256': 'b172876c2fb67c3142d20a7110beaca4ad1e4042b1abdd15921e4cbb59bc282b'},
 'scripts/verify-procurement-auth-program.py': {'archive': 'scripts/dependency-predecessors/main-ebf-19.bin',
                                                'bytes': 47226,
                                                'gitBlob': '1e5cb24cda948f01e16f9a7596fc0a426b601d21',
                                                'sha256': 'd472387f802ee02c8f8adefb8fa7add0ffa46912c97a1e6ea280a5e465f8a167'}}
TRANSFORMS = {'Directory.Build.props': [{'after': '    <PackageReference Update="Microsoft.EntityFrameworkCore" Version="10.0.13" '
                                     '/>\n'
                                     '    <PackageReference Update="Microsoft.EntityFrameworkCore.Relational" '
                                     'Version="10.0.13" />\n'
                                     '    <PackageReference Update="Microsoft.EntityFrameworkCore.Abstractions" '
                                     'Version="10.0.13" />\n',
                            'before': '    <PackageReference Update="Microsoft.EntityFrameworkCore" Version="10.0.12" '
                                      '/>\n'
                                      '    <PackageReference Update="Microsoft.EntityFrameworkCore.Relational" '
                                      'Version="10.0.12" />\n'
                                      '    <PackageReference Update="Microsoft.EntityFrameworkCore.Abstractions" '
                                      'Version="10.0.12" />\n',
                            'oldLineCount': 3,
                            'startLine': 7}],
 'Legacy.Maliev.ProcurementService.Api/Legacy.Maliev.ProcurementService.Api.csproj': [{'after': '    <PackageReference '
                                                                                                'Include="Microsoft.EntityFrameworkCore" '
                                                                                                'Version="10.0.13" />\n'
                                                                                                '    <PackageReference '
                                                                                                'Include="Microsoft.EntityFrameworkCore.Relational" '
                                                                                                'Version="10.0.13" '
                                                                                                '/>\n',
                                                                                       'before': '',
                                                                                       'oldLineCount': 0,
                                                                                       'startLine': 22}],
 'Legacy.Maliev.ProcurementService.Data/Legacy.Maliev.ProcurementService.Data.csproj': [{'after': '    '
                                                                                                  '<PackageReference '
                                                                                                  'Include="Microsoft.EntityFrameworkCore.Design" '
                                                                                                  'Version="10.0.13">\n',
                                                                                         'before': '    '
                                                                                                   '<PackageReference '
                                                                                                   'Include="Microsoft.EntityFrameworkCore.Design" '
                                                                                                   'Version="10.0.12">\n',
                                                                                         'oldLineCount': 1,
                                                                                         'startLine': 9},
                                                                                        {'after': '    '
                                                                                                  '<PackageReference '
                                                                                                  'Include="Microsoft.Extensions.Caching.Abstractions" '
                                                                                                  'Version="10.0.13" '
                                                                                                  '/>\n'
                                                                                                  '    '
                                                                                                  '<PackageReference '
                                                                                                  'Include="Microsoft.Extensions.Logging.Abstractions" '
                                                                                                  'Version="10.0.13" '
                                                                                                  '/>\n',
                                                                                         'before': '    '
                                                                                                   '<PackageReference '
                                                                                                   'Include="Microsoft.Extensions.Caching.Abstractions" '
                                                                                                   'Version="10.0.12" '
                                                                                                   '/>\n'
                                                                                                   '    '
                                                                                                   '<PackageReference '
                                                                                                   'Include="Microsoft.Extensions.Logging.Abstractions" '
                                                                                                   'Version="10.0.12" '
                                                                                                   '/>\n',
                                                                                         'oldLineCount': 2,
                                                                                         'startLine': 13}],
 'scripts/prepare-file-metadata-baseline.py': [{'after': 'from procurement_dependency_consumer import '
                                                         '(dependency_runtime_blob, dependency_consumer_inputs,\n'
                                                         '    require_dependency_runtime, '
                                                         'current_dependency_script_binding, '
                                                         'authenticate_dependency)\n',
                                                'before': '',
                                                'oldLineCount': 0,
                                                'startLine': 1},
                                               {'after': '        require(blob(candidate, path) == '
                                                         'dependency_runtime_blob(path, '
                                                         'supplier_parent_audit_runtime_blob(path, '
                                                         'supplier_mutation_runtime_blob(path, expected))), "Candidate '
                                                         'runtime postimage differs: " + path)\n',
                                                'before': '        require(blob(candidate, path) == '
                                                          'supplier_parent_audit_runtime_blob(path, '
                                                          'supplier_mutation_runtime_blob(path, expected)), "Candidate '
                                                          'runtime postimage differs: " + path)\n',
                                                'oldLineCount': 1,
                                                'startLine': 117},
                                               {'after': '    authenticate_dependency(candidate, git)\n',
                                                'before': '',
                                                'oldLineCount': 0,
                                                'startLine': 160},
                                               {'after': '    require(changed == {PROGRAM, CONVERTER, API_PROJECT, '
                                                         'SUPPLIER_CONVERTER, METADATA_IDENTITY, HEADER, REPOSITORY, '
                                                         'SOURCE_FORMATTER, SOURCE_MODELS} | '
                                                         'set(SUPPLIER_QUERY_RUNTIME) | '
                                                         'require_supplier_mutation_runtime(candidate, blob) | '
                                                         'require_supplier_parent_audit_runtime(candidate, blob) | '
                                                         'require_health_alias_runtime(candidate, blob, git) | '
                                                         'require_dependency_runtime(candidate, blob, git), '
                                                         '"Unexpected production source changes")\n',
                                                'before': '    require(changed == {PROGRAM, CONVERTER, API_PROJECT, '
                                                          'SUPPLIER_CONVERTER, METADATA_IDENTITY, HEADER, REPOSITORY, '
                                                          'SOURCE_FORMATTER, SOURCE_MODELS} | '
                                                          'set(SUPPLIER_QUERY_RUNTIME) | '
                                                          'require_supplier_mutation_runtime(candidate, blob) | '
                                                          'require_supplier_parent_audit_runtime(candidate, blob) | '
                                                          'require_health_alias_runtime(candidate, blob, git), '
                                                          '"Unexpected production source changes")\n',
                                                'oldLineCount': 1,
                                                'startLine': 184}],
 'scripts/prepare-header-ignored-fields-baseline.py': [{'after': 'from procurement_dependency_consumer import '
                                                                 '(dependency_runtime_blob, '
                                                                 'dependency_consumer_inputs,\n'
                                                                 '    require_dependency_runtime, '
                                                                 'current_dependency_script_binding, '
                                                                 'authenticate_dependency)\n',
                                                        'before': '',
                                                        'oldLineCount': 0,
                                                        'startLine': 1},
                                                       {'after': '    authenticate_dependency(candidate, git)\n',
                                                        'before': '',
                                                        'oldLineCount': 0,
                                                        'startLine': 197},
                                                       {'after': '        require(blob(candidate, path) == '
                                                                 'current_dependency_script_binding(candidate, path, '
                                                                 'git_blob_record(record), blob, git)\n',
                                                        'before': '        require(blob(candidate, path) == '
                                                                  'git_blob_record(record)\n',
                                                        'oldLineCount': 1,
                                                        'startLine': 199},
                                                       {'after': '    authenticate_dependency(candidate, git)\n',
                                                        'before': '',
                                                        'oldLineCount': 0,
                                                        'startLine': 269},
                                                       {'after': '            and tracked_inputs(candidate, 74) == '
                                                                 'dependency_consumer_inputs(supplier_parent_audit_consumer_inputs(supplier_mutation_consumer_inputs(address_consumer_inputs(manifest["reviewedInputs"])))), '
                                                                 '"Frozen72 baseline/reviewed74 input inventory '
                                                                 'differs")\n',
                                                        'before': '            and tracked_inputs(candidate, 74) == '
                                                                  'supplier_parent_audit_consumer_inputs(supplier_mutation_consumer_inputs(address_consumer_inputs(manifest["reviewedInputs"]))), '
                                                                  '"Frozen72 baseline/reviewed74 input inventory '
                                                                  'differs")\n',
                                                        'oldLineCount': 1,
                                                        'startLine': 287},
                                                       {'after': '    current_inputs = '
                                                                 'dependency_consumer_inputs(supplier_parent_audit_consumer_inputs(supplier_mutation_consumer_inputs(address_consumer_inputs(manifest["reviewedInputs"]))))\n',
                                                        'before': '    current_inputs = '
                                                                  'supplier_parent_audit_consumer_inputs(supplier_mutation_consumer_inputs(address_consumer_inputs(manifest["reviewedInputs"])))\n',
                                                        'oldLineCount': 1,
                                                        'startLine': 320},
                                                       {'after': '    require(set(git(candidate, "diff", '
                                                                 '"--name-only", BASE, "HEAD", "--", '
                                                                 '*PROJECTS).decode().splitlines()) == {HEADER, '
                                                                 'REPOSITORY, SUPPLIER, METADATA_SEAM} | '
                                                                 'SOURCE_RUNTIME | set(SUPPLIER_QUERY_RUNTIME) | '
                                                                 'require_supplier_mutation_runtime(candidate, blob) | '
                                                                 'require_supplier_parent_audit_runtime(candidate, '
                                                                 'blob) | require_health_alias_runtime(candidate, '
                                                                 'blob, git) | require_dependency_runtime(candidate, '
                                                                 'blob, git),\n',
                                                        'before': '    require(set(git(candidate, "diff", '
                                                                  '"--name-only", BASE, "HEAD", "--", '
                                                                  '*PROJECTS).decode().splitlines()) == {HEADER, '
                                                                  'REPOSITORY, SUPPLIER, METADATA_SEAM} | '
                                                                  'SOURCE_RUNTIME | set(SUPPLIER_QUERY_RUNTIME) | '
                                                                  'require_supplier_mutation_runtime(candidate, blob) '
                                                                  '| require_supplier_parent_audit_runtime(candidate, '
                                                                  'blob) | require_health_alias_runtime(candidate, '
                                                                  'blob, git),\n',
                                                        'oldLineCount': 1,
                                                        'startLine': 347}],
 'scripts/prepare-metadata-identity-baseline.py': [{'after': 'from procurement_dependency_consumer import '
                                                             '(dependency_runtime_blob, dependency_consumer_inputs,\n'
                                                             '    require_dependency_runtime, '
                                                             'current_dependency_script_binding, '
                                                             'authenticate_dependency)\n',
                                                    'before': '',
                                                    'oldLineCount': 0,
                                                    'startLine': 1},
                                                   {'after': '        require(blob(candidate, path) == '
                                                             'dependency_runtime_blob(path, '
                                                             'supplier_parent_audit_runtime_blob(path, '
                                                             'supplier_mutation_runtime_blob(path, expected))), "Wrong '
                                                             'reviewed runtime postimage: " + path)\n',
                                                    'before': '        require(blob(candidate, path) == '
                                                              'supplier_parent_audit_runtime_blob(path, '
                                                              'supplier_mutation_runtime_blob(path, expected)), "Wrong '
                                                              'reviewed runtime postimage: " + path)\n',
                                                    'oldLineCount': 1,
                                                    'startLine': 135},
                                                   {'after': '    authenticate_dependency(candidate, git)\n',
                                                    'before': '',
                                                    'oldLineCount': 0,
                                                    'startLine': 186},
                                                   {'after': '        require(blob(candidate, path) == '
                                                             'current_dependency_script_binding(candidate, path, '
                                                             'git_blob_record(record), blob, git)\n',
                                                    'before': '        require(blob(candidate, path) == '
                                                              'git_blob_record(record)\n',
                                                    'oldLineCount': 1,
                                                    'startLine': 188},
                                                   {'after': '    authenticate_dependency(candidate, git)\n',
                                                    'before': '',
                                                    'oldLineCount': 0,
                                                    'startLine': 256},
                                                   {'after': '                and blob(candidate, path) == '
                                                             'dependency_runtime_blob(path, '
                                                             'candidate_binding["gitBlob"]), "Frozen candidate '
                                                             'fixture/build input differs")\n',
                                                    'before': '                and blob(candidate, path) == '
                                                              'candidate_binding["gitBlob"], "Frozen candidate '
                                                              'fixture/build input differs")\n',
                                                    'oldLineCount': 1,
                                                    'startLine': 273},
                                                   {'after': '    require(set(git(candidate, "diff", "--name-only", '
                                                             'BASE, "HEAD", "--", *directories).decode().splitlines()) '
                                                             '== allowed | '
                                                             'require_supplier_mutation_runtime(candidate, blob) | '
                                                             'require_supplier_parent_audit_runtime(candidate, blob) | '
                                                             'require_health_alias_runtime(candidate, blob, git) | '
                                                             'require_dependency_runtime(candidate, blob, git),\n',
                                                    'before': '    require(set(git(candidate, "diff", "--name-only", '
                                                              'BASE, "HEAD", "--", '
                                                              '*directories).decode().splitlines()) == allowed | '
                                                              'require_supplier_mutation_runtime(candidate, blob) | '
                                                              'require_supplier_parent_audit_runtime(candidate, blob) '
                                                              '| require_health_alias_runtime(candidate, blob, git),\n',
                                                    'oldLineCount': 1,
                                                    'startLine': 288}],
 'scripts/prepare-metadata-ignored-audits-baseline.py': [{'after': 'from procurement_dependency_consumer import '
                                                                   '(dependency_runtime_blob, '
                                                                   'dependency_consumer_inputs,\n'
                                                                   '    require_dependency_runtime, '
                                                                   'current_dependency_script_binding, '
                                                                   'authenticate_dependency)\n',
                                                          'before': '',
                                                          'oldLineCount': 0,
                                                          'startLine': 1},
                                                         {'after': '    authenticate_dependency(candidate, git)\n',
                                                          'before': '',
                                                          'oldLineCount': 0,
                                                          'startLine': 189},
                                                         {'after': '        require(blob(candidate, path) == '
                                                                   'current_dependency_script_binding(candidate, path, '
                                                                   'git_blob_record(record), blob, git)\n',
                                                          'before': '        require(blob(candidate, path) == '
                                                                    'git_blob_record(record)\n',
                                                          'oldLineCount': 1,
                                                          'startLine': 191},
                                                         {'after': '    authenticate_dependency(candidate, git)\n',
                                                          'before': '',
                                                          'oldLineCount': 0,
                                                          'startLine': 261},
                                                         {'after': '            and tracked_inputs(candidate, 74) == '
                                                                   'dependency_consumer_inputs(supplier_parent_audit_consumer_inputs(supplier_mutation_consumer_inputs(address_consumer_inputs(manifest["reviewedInputs"])))), '
                                                                   '"Frozen72 baseline/reviewed74 input inventory '
                                                                   'differs")\n',
                                                          'before': '            and tracked_inputs(candidate, 74) == '
                                                                    'supplier_parent_audit_consumer_inputs(supplier_mutation_consumer_inputs(address_consumer_inputs(manifest["reviewedInputs"]))), '
                                                                    '"Frozen72 baseline/reviewed74 input inventory '
                                                                    'differs")\n',
                                                          'oldLineCount': 1,
                                                          'startLine': 279},
                                                         {'after': '    current_inputs = '
                                                                   'dependency_consumer_inputs(supplier_parent_audit_consumer_inputs(supplier_mutation_consumer_inputs(address_consumer_inputs(manifest["reviewedInputs"]))))\n',
                                                          'before': '    current_inputs = '
                                                                    'supplier_parent_audit_consumer_inputs(supplier_mutation_consumer_inputs(address_consumer_inputs(manifest["reviewedInputs"])))\n',
                                                          'oldLineCount': 1,
                                                          'startLine': 302},
                                                         {'after': '    require(set(git(candidate, "diff", '
                                                                   '"--name-only", BASE, "HEAD", "--", '
                                                                   '*PROJECTS).decode().splitlines()) == {CONVERTER} | '
                                                                   'SOURCE_RUNTIME | set(SUPPLIER_QUERY_RUNTIME) | '
                                                                   'require_supplier_mutation_runtime(candidate, blob) '
                                                                   '| require_supplier_parent_audit_runtime(candidate, '
                                                                   'blob) | require_health_alias_runtime(candidate, '
                                                                   'blob, git) | require_dependency_runtime(candidate, '
                                                                   'blob, git),\n',
                                                          'before': '    require(set(git(candidate, "diff", '
                                                                    '"--name-only", BASE, "HEAD", "--", '
                                                                    '*PROJECTS).decode().splitlines()) == {CONVERTER} '
                                                                    '| SOURCE_RUNTIME | set(SUPPLIER_QUERY_RUNTIME) | '
                                                                    'require_supplier_mutation_runtime(candidate, '
                                                                    'blob) | '
                                                                    'require_supplier_parent_audit_runtime(candidate, '
                                                                    'blob) | require_health_alias_runtime(candidate, '
                                                                    'blob, git),\n',
                                                          'oldLineCount': 1,
                                                          'startLine': 329}],
 'scripts/prepare-supplier-identity-baseline.py': [{'after': 'from procurement_dependency_consumer import '
                                                             '(dependency_runtime_blob, dependency_consumer_inputs,\n'
                                                             '    require_dependency_runtime, '
                                                             'current_dependency_script_binding, '
                                                             'authenticate_dependency)\n',
                                                    'before': '',
                                                    'oldLineCount': 0,
                                                    'startLine': 1},
                                                   {'after': '        require(blob(candidate, path) == '
                                                             'dependency_runtime_blob(path, '
                                                             'supplier_parent_audit_runtime_blob(path, '
                                                             'supplier_mutation_runtime_blob(path, expected))), "Wrong '
                                                             'reviewed runtime postimage: " + path)\n',
                                                    'before': '        require(blob(candidate, path) == '
                                                              'supplier_parent_audit_runtime_blob(path, '
                                                              'supplier_mutation_runtime_blob(path, expected)), "Wrong '
                                                              'reviewed runtime postimage: " + path)\n',
                                                    'oldLineCount': 1,
                                                    'startLine': 104},
                                                   {'after': '    authenticate_dependency(candidate, git)\n',
                                                    'before': '',
                                                    'oldLineCount': 0,
                                                    'startLine': 156},
                                                   {'after': '                and blob(candidate, path) == '
                                                             'dependency_runtime_blob(path, '
                                                             'candidate_binding["gitBlob"]), "Frozen candidate '
                                                             'fixture/build input differs")\n',
                                                    'before': '                and blob(candidate, path) == '
                                                              'candidate_binding["gitBlob"], "Frozen candidate '
                                                              'fixture/build input differs")\n',
                                                    'oldLineCount': 1,
                                                    'startLine': 172},
                                                   {'after': '    require(set(git(candidate, "diff", "--name-only", '
                                                             'BASE, "HEAD", "--", *directories).decode().splitlines()) '
                                                             '== allowed | '
                                                             'require_supplier_mutation_runtime(candidate, blob) | '
                                                             'require_supplier_parent_audit_runtime(candidate, blob) | '
                                                             'require_health_alias_runtime(candidate, blob, git) | '
                                                             'require_dependency_runtime(candidate, blob, git),\n',
                                                    'before': '    require(set(git(candidate, "diff", "--name-only", '
                                                              'BASE, "HEAD", "--", '
                                                              '*directories).decode().splitlines()) == allowed | '
                                                              'require_supplier_mutation_runtime(candidate, blob) | '
                                                              'require_supplier_parent_audit_runtime(candidate, blob) '
                                                              '| require_health_alias_runtime(candidate, blob, git),\n',
                                                    'oldLineCount': 1,
                                                    'startLine': 187}],
 'scripts/prepare-supplier-ignored-audits-baseline.py': [{'after': 'from procurement_dependency_consumer import '
                                                                   '(dependency_runtime_blob, '
                                                                   'dependency_consumer_inputs,\n'
                                                                   '    require_dependency_runtime, '
                                                                   'current_dependency_script_binding, '
                                                                   'authenticate_dependency)\n',
                                                          'before': '',
                                                          'oldLineCount': 0,
                                                          'startLine': 1},
                                                         {'after': '    authenticate_dependency(candidate, git)\n',
                                                          'before': '',
                                                          'oldLineCount': 0,
                                                          'startLine': 191},
                                                         {'after': '        require(blob(candidate, path) == '
                                                                   'current_dependency_script_binding(candidate, path, '
                                                                   'git_blob_record(record), blob, git)\n',
                                                          'before': '        require(blob(candidate, path) == '
                                                                    'git_blob_record(record)\n',
                                                          'oldLineCount': 1,
                                                          'startLine': 193},
                                                         {'after': '    authenticate_dependency(candidate, git)\n',
                                                          'before': '',
                                                          'oldLineCount': 0,
                                                          'startLine': 263},
                                                         {'after': '            and tracked_inputs(candidate, 74) == '
                                                                   'dependency_consumer_inputs(supplier_parent_audit_consumer_inputs(supplier_mutation_consumer_inputs(address_consumer_inputs(manifest["reviewedInputs"])))), '
                                                                   '"Frozen72 baseline/reviewed74 input inventory '
                                                                   'differs")\n',
                                                          'before': '            and tracked_inputs(candidate, 74) == '
                                                                    'supplier_parent_audit_consumer_inputs(supplier_mutation_consumer_inputs(address_consumer_inputs(manifest["reviewedInputs"]))), '
                                                                    '"Frozen72 baseline/reviewed74 input inventory '
                                                                    'differs")\n',
                                                          'oldLineCount': 1,
                                                          'startLine': 281},
                                                         {'after': '    current_inputs = '
                                                                   'dependency_consumer_inputs(supplier_parent_audit_consumer_inputs(supplier_mutation_consumer_inputs(address_consumer_inputs(manifest["reviewedInputs"]))))\n',
                                                          'before': '    current_inputs = '
                                                                    'supplier_parent_audit_consumer_inputs(supplier_mutation_consumer_inputs(address_consumer_inputs(manifest["reviewedInputs"])))\n',
                                                          'oldLineCount': 1,
                                                          'startLine': 309},
                                                         {'after': '    require(set(git(candidate, "diff", '
                                                                   '"--name-only", BASE, "HEAD", "--", '
                                                                   '*PROJECTS).decode().splitlines()) == {CONVERTER, '
                                                                   'METADATA_SEAM} | SOURCE_RUNTIME | '
                                                                   'set(SUPPLIER_QUERY_RUNTIME) | '
                                                                   'require_supplier_mutation_runtime(candidate, blob) '
                                                                   '| require_supplier_parent_audit_runtime(candidate, '
                                                                   'blob) | require_health_alias_runtime(candidate, '
                                                                   'blob, git) | require_dependency_runtime(candidate, '
                                                                   'blob, git),\n',
                                                          'before': '    require(set(git(candidate, "diff", '
                                                                    '"--name-only", BASE, "HEAD", "--", '
                                                                    '*PROJECTS).decode().splitlines()) == {CONVERTER, '
                                                                    'METADATA_SEAM} | SOURCE_RUNTIME | '
                                                                    'set(SUPPLIER_QUERY_RUNTIME) | '
                                                                    'require_supplier_mutation_runtime(candidate, '
                                                                    'blob) | '
                                                                    'require_supplier_parent_audit_runtime(candidate, '
                                                                    'blob) | require_health_alias_runtime(candidate, '
                                                                    'blob, git),\n',
                                                          'oldLineCount': 1,
                                                          'startLine': 336}],
 'scripts/test_file_metadata_binding_results.py': [{'after': 'from procurement_dependency_consumer import '
                                                             'historical_scripts\n'
                                                             'from test_procurement_dependency_consumer import '
                                                             'DependencyConsumerControls\n'
                                                             'HISTORICAL_SCRIPTS = historical_scripts(__file__)\n'
                                                             '\n'
                                                             'SPEC = '
                                                             'importlib.util.spec_from_file_location("metadata", '
                                                             '(HISTORICAL_SCRIPTS / '
                                                             '"verify-file-metadata-binding-results.py"))\n',
                                                    'before': 'SPEC = '
                                                              'importlib.util.spec_from_file_location("metadata", '
                                                              'pathlib.Path(__file__).with_name("verify-file-metadata-binding-results.py"))\n',
                                                    'oldLineCount': 1,
                                                    'startLine': 19},
                                                   {'after': 'PREP_SPEC = '
                                                             'importlib.util.spec_from_file_location("metadata_source", '
                                                             '(HISTORICAL_SCRIPTS / '
                                                             '"prepare-file-metadata-baseline.py"))\n',
                                                    'before': 'PREP_SPEC = '
                                                              'importlib.util.spec_from_file_location("metadata_source", '
                                                              'pathlib.Path(__file__).with_name("prepare-file-metadata-baseline.py"))\n',
                                                    'oldLineCount': 1,
                                                    'startLine': 26},
                                                   {'after': 'OBS_SPEC = '
                                                             'importlib.util.spec_from_file_location("metadata_observer", '
                                                             '(HISTORICAL_SCRIPTS / '
                                                             '"observe-file-metadata-providers.py"))\n',
                                                    'before': 'OBS_SPEC = '
                                                              'importlib.util.spec_from_file_location("metadata_observer", '
                                                              'pathlib.Path(__file__).with_name("observe-file-metadata-providers.py"))\n',
                                                    'oldLineCount': 1,
                                                    'startLine': 30}],
 'scripts/test_header_ignored_fields_results.py': [{'after': 'from procurement_dependency_consumer import '
                                                             'historical_scripts\n'
                                                             'from test_procurement_dependency_consumer import '
                                                             'DependencyConsumerControls\n'
                                                             'HERE = historical_scripts(__file__)\n',
                                                    'before': 'HERE = pathlib.Path(__file__).resolve().parent\n',
                                                    'oldLineCount': 1,
                                                    'startLine': 19}],
 'scripts/test_metadata_identity_results.py': [{'after': 'from procurement_dependency_consumer import '
                                                         'historical_scripts\n'
                                                         'from test_procurement_dependency_consumer import '
                                                         'DependencyConsumerControls\n'
                                                         'HERE = historical_scripts(__file__)\n',
                                                'before': 'HERE = pathlib.Path(__file__).resolve().parent\n',
                                                'oldLineCount': 1,
                                                'startLine': 19}],
 'scripts/test_metadata_ignored_audits_results.py': [{'after': 'from procurement_dependency_consumer import '
                                                               'historical_scripts\n'
                                                               'from test_procurement_dependency_consumer import '
                                                               'DependencyConsumerControls\n'
                                                               'HERE = historical_scripts(__file__)\n',
                                                      'before': 'HERE = pathlib.Path(__file__).resolve().parent\n',
                                                      'oldLineCount': 1,
                                                      'startLine': 19}],
 'scripts/test_po_header_hosted_red.py': [{'after': 'from procurement_dependency_consumer import historical_scripts\n'
                                                    'from test_procurement_dependency_consumer import '
                                                    'DependencyConsumerControls\n'
                                                    'MODULE_PATH = historical_scripts(__file__) / '
                                                    '"verify-po-header-hosted-red.py"\n',
                                           'before': 'MODULE_PATH = '
                                                     'Path(__file__).with_name("verify-po-header-hosted-red.py")\n',
                                           'oldLineCount': 1,
                                           'startLine': 13}],
 'scripts/test_procurement_address_null_consumer.py': [{'after': 'from procurement_dependency_consumer import '
                                                                 'historical_scripts\n'
                                                                 'HERE = historical_scripts(__file__)\n',
                                                        'before': 'HERE = pathlib.Path(__file__).resolve().parent\n',
                                                        'oldLineCount': 1,
                                                        'startLine': 9}],
 'scripts/test_procurement_auth_program_inputs.py': [{'after': 'from procurement_dependency_consumer import '
                                                               'historical_scripts\n'
                                                               'from test_procurement_dependency_consumer import '
                                                               'DependencyConsumerControls\n'
                                                               'HISTORICAL_SCRIPTS = historical_scripts(__file__)\n'
                                                               '\n'
                                                               'spec = '
                                                               'importlib.util.spec_from_file_location("join_guard", '
                                                               '(HISTORICAL_SCRIPTS / '
                                                               '"verify-procurement-auth-program.py"))\n',
                                                      'before': 'spec = '
                                                                'importlib.util.spec_from_file_location("join_guard", '
                                                                'pathlib.Path(__file__).with_name("verify-procurement-auth-program.py"))\n',
                                                      'oldLineCount': 1,
                                                      'startLine': 9}],
 'scripts/test_supplier_identity_results.py': [{'after': 'from procurement_dependency_consumer import '
                                                         'historical_scripts\n'
                                                         'from test_procurement_dependency_consumer import '
                                                         'DependencyConsumerControls\n'
                                                         'HERE = historical_scripts(__file__)\n',
                                                'before': 'HERE = pathlib.Path(__file__).resolve().parent\n',
                                                'oldLineCount': 1,
                                                'startLine': 18}],
 'scripts/test_supplier_ignored_audits_results.py': [{'after': 'from procurement_dependency_consumer import '
                                                               'historical_scripts\n'
                                                               'from test_procurement_dependency_consumer import '
                                                               'DependencyConsumerControls\n'
                                                               'HERE = historical_scripts(__file__)\n',
                                                      'before': 'HERE = pathlib.Path(__file__).resolve().parent\n',
                                                      'oldLineCount': 1,
                                                      'startLine': 19}],
 'scripts/verify-po-header-hosted-red.py': [{'after': 'from procurement_dependency_consumer import '
                                                      'authenticate_dependency, dependency_restoration_digests\n',
                                             'before': '',
                                             'oldLineCount': 0,
                                             'startLine': 1},
                                            {'after': '    authenticate_dependency(root, git)\n',
                                             'before': '',
                                             'oldLineCount': 0,
                                             'startLine': 255},
                                            {'after': '    for relative, expected in '
                                                      'dependency_restoration_digests(root, '
                                                      'candidate_digests(contract), git).items():\n',
                                             'before': '    for relative, expected in '
                                                       'candidate_digests(contract).items():\n',
                                             'oldLineCount': 1,
                                             'startLine': 256},
                                            {'after': '    reviewed_digests = dependency_restoration_digests(root, '
                                                      'candidate_digests(contract), git)\n',
                                             'before': '    reviewed_digests = candidate_digests(contract)\n',
                                             'oldLineCount': 1,
                                             'startLine': 266}],
 'scripts/verify-procurement-auth-program.py': [{'after': 'from procurement_dependency_consumer import '
                                                          '(dependency_runtime_blob, dependency_consumer_inputs,\n'
                                                          '    require_dependency_runtime, '
                                                          'current_dependency_script_binding, '
                                                          'authenticate_dependency)\n',
                                                 'before': '',
                                                 'oldLineCount': 0,
                                                 'startLine': 1},
                                                {'after': '    require_equal(health_alias_previous_inputs(current), '
                                                          'dependency_consumer_inputs(supplier_parent_audit_consumer_inputs(supplier_mutation_consumer_inputs(address_consumer_inputs(observation_consumer_inputs(expected))))))\n',
                                                 'before': '    require_equal(health_alias_previous_inputs(current), '
                                                           'supplier_parent_audit_consumer_inputs(supplier_mutation_consumer_inputs(address_consumer_inputs(observation_consumer_inputs(expected)))))\n',
                                                 'oldLineCount': 1,
                                                 'startLine': 92},
                                                {'after': '    authenticate_dependency(ROOT)\n',
                                                 'before': '',
                                                 'oldLineCount': 0,
                                                 'startLine': 112}]}
DEPENDENCIES = {'Directory.Build.props': {'after': 'da83d69d946c60539143c7009ffa5adc953f76ad',
                           'before': 'b47c8d23651f11ea8366bb63f4520fb8de6c6df3'},
 'Legacy.Maliev.ProcurementService.Api/Legacy.Maliev.ProcurementService.Api.csproj': {'after': 'd8f61ede45680c9c8f88ba3d2d38f3e0932516a0',
                                                                                      'before': '30c131eb10c554b445e878c0b148cbe79d8c7cd3'},
 'Legacy.Maliev.ProcurementService.Data/Legacy.Maliev.ProcurementService.Data.csproj': {'after': '812c4723e641296057f65e7550356995424f72ee',
                                                                                        'before': 'c152c047af1ddb1bcedccf08b25d6a03320d34f3'}}
PROTECTED = ['Directory.Build.props', 'Legacy.Maliev.ProcurementService.Api/Authorization/ProcurementIamComposition.cs', 'Legacy.Maliev.ProcurementService.Api/Authorization/ProcurementPermissions.cs', 'Legacy.Maliev.ProcurementService.Api/Authorization/ProcurementWorkloadExchangeGuard.cs', 'Legacy.Maliev.ProcurementService.Api/Controllers/FilesController.cs', 'Legacy.Maliev.ProcurementService.Api/Controllers/LegacyProcurementHealthController.cs', 'Legacy.Maliev.ProcurementService.Api/Controllers/OrderItemsController.cs', 'Legacy.Maliev.ProcurementService.Api/Controllers/PurchaseOrderAddressesController.cs', 'Legacy.Maliev.ProcurementService.Api/Controllers/PurchaseOrdersController.cs', 'Legacy.Maliev.ProcurementService.Api/Controllers/SupplierAddressesController.cs', 'Legacy.Maliev.ProcurementService.Api/Controllers/SuppliersController.cs', 'Legacy.Maliev.ProcurementService.Api/Dockerfile', 'Legacy.Maliev.ProcurementService.Api/DurableChildCreateEndpoint.cs', 'Legacy.Maliev.ProcurementService.Api/DurableCreateEndpoint.cs', 'Legacy.Maliev.ProcurementService.Api/IdempotentCreates.cs', 'Legacy.Maliev.ProcurementService.Api/Legacy.Maliev.ProcurementService.Api.csproj', 'Legacy.Maliev.ProcurementService.Api/Program.cs', 'Legacy.Maliev.ProcurementService.Api/Properties/launchSettings.json', 'Legacy.Maliev.ProcurementService.Api/Serialization/ProcurementIgnoredBodyIdJsonOptions.cs', 'Legacy.Maliev.ProcurementService.Api/Serialization/ProcurementOriginalBodyModels.cs', 'Legacy.Maliev.ProcurementService.Api/Serialization/ProcurementSourceBodyInputFormatter.cs', 'Legacy.Maliev.ProcurementService.Api/Serialization/PurchaseOrderFileMetadataRequestJsonConverter.cs', 'Legacy.Maliev.ProcurementService.Api/Serialization/PurchaseOrderHeaderRequestJsonConverter.cs', 'Legacy.Maliev.ProcurementService.Api/Serialization/SupplierIgnoredIdJsonConverter.cs', 'Legacy.Maliev.ProcurementService.Api/appsettings.Development.json', 'Legacy.Maliev.ProcurementService.Api/appsettings.json', 'Legacy.Maliev.ProcurementService.Application/Interfaces/IDurableProcurementChildCreates.cs', 'Legacy.Maliev.ProcurementService.Application/Interfaces/IDurableProcurementCreates.cs', 'Legacy.Maliev.ProcurementService.Application/Interfaces/IProcurementBoundaries.cs', 'Legacy.Maliev.ProcurementService.Application/Legacy.Maliev.ProcurementService.Application.csproj', 'Legacy.Maliev.ProcurementService.Application/Models/DurableCreateModels.cs', 'Legacy.Maliev.ProcurementService.Application/Models/ProcurementModels.cs', 'Legacy.Maliev.ProcurementService.Application/Models/ProcurementTransactionUncertainException.cs', 'Legacy.Maliev.ProcurementService.Application/Models/PurchaseOrderAddressScalarStringJsonConverter.cs', 'Legacy.Maliev.ProcurementService.Application/Models/SupplierAddressScalarStringJsonConverter.cs', 'Legacy.Maliev.ProcurementService.Application/Models/SupplierScalarStringJsonConverter.cs', 'Legacy.Maliev.ProcurementService.Application/Services/ProcurementApplicationServices.cs', 'Legacy.Maliev.ProcurementService.Data/ChildReceiptRecords.cs', 'Legacy.Maliev.ProcurementService.Data/CreateReceiptRecord.cs', 'Legacy.Maliev.ProcurementService.Data/DistributedProcurementCache.cs', 'Legacy.Maliev.ProcurementService.Data/DurableProcurementChildCreates.cs', 'Legacy.Maliev.ProcurementService.Data/DurableProcurementCreates.cs', 'Legacy.Maliev.ProcurementService.Data/Legacy.Maliev.ProcurementService.Data.csproj', 'Legacy.Maliev.ProcurementService.Data/LegacyUtf16StringStorage.cs', 'Legacy.Maliev.ProcurementService.Data/Migrations/PurchaseOrder/20260715045323_InitialPurchaseOrderPostgresCompatibility.Designer.cs', 'Legacy.Maliev.ProcurementService.Data/Migrations/PurchaseOrder/20260715045323_InitialPurchaseOrderPostgresCompatibility.cs', 'Legacy.Maliev.ProcurementService.Data/Migrations/PurchaseOrder/20260721031258_FixTimestampColumnType.Designer.cs', 'Legacy.Maliev.ProcurementService.Data/Migrations/PurchaseOrder/20260721031258_FixTimestampColumnType.cs', 'Legacy.Maliev.ProcurementService.Data/Migrations/PurchaseOrder/20261001013651_AddDurablePurchaseOrderCreateReceipts.Designer.cs', 'Legacy.Maliev.ProcurementService.Data/Migrations/PurchaseOrder/20261001013651_AddDurablePurchaseOrderCreateReceipts.cs', 'Legacy.Maliev.ProcurementService.Data/Migrations/PurchaseOrder/20261006210000_PreservePurchaseOrderSourceStringBoundaries.Designer.cs', 'Legacy.Maliev.ProcurementService.Data/Migrations/PurchaseOrder/20261006210000_PreservePurchaseOrderSourceStringBoundaries.cs', 'Legacy.Maliev.ProcurementService.Data/Migrations/PurchaseOrder/20261011073000_AddDurablePurchaseOrderChildReceipts.Designer.cs', 'Legacy.Maliev.ProcurementService.Data/Migrations/PurchaseOrder/20261011073000_AddDurablePurchaseOrderChildReceipts.cs', 'Legacy.Maliev.ProcurementService.Data/Migrations/PurchaseOrder/PurchaseOrderDbContextModelSnapshot.cs', 'Legacy.Maliev.ProcurementService.Data/Migrations/Supplier/20260715045317_InitialSupplierPostgresCompatibility.Designer.cs', 'Legacy.Maliev.ProcurementService.Data/Migrations/Supplier/20260715045317_InitialSupplierPostgresCompatibility.cs', 'Legacy.Maliev.ProcurementService.Data/Migrations/Supplier/20260721031252_FixTimestampColumnType.Designer.cs', 'Legacy.Maliev.ProcurementService.Data/Migrations/Supplier/20260721031252_FixTimestampColumnType.cs', 'Legacy.Maliev.ProcurementService.Data/Migrations/Supplier/20261001013648_AddDurableSupplierCreateReceipts.Designer.cs', 'Legacy.Maliev.ProcurementService.Data/Migrations/Supplier/20261001013648_AddDurableSupplierCreateReceipts.cs', 'Legacy.Maliev.ProcurementService.Data/Migrations/Supplier/20261006210000_PreserveSupplierSourceStringBoundaries.Designer.cs', 'Legacy.Maliev.ProcurementService.Data/Migrations/Supplier/20261006210000_PreserveSupplierSourceStringBoundaries.cs', 'Legacy.Maliev.ProcurementService.Data/Migrations/Supplier/SupplierDbContextModelSnapshot.cs', 'Legacy.Maliev.ProcurementService.Data/ProcurementDbContextFactories.cs', 'Legacy.Maliev.ProcurementService.Data/ProcurementDbContexts.cs', 'Legacy.Maliev.ProcurementService.Data/ProcurementRepositories.cs', 'Legacy.Maliev.ProcurementService.Data/PurchaseOrderFileSourceConstraints.cs', 'Legacy.Maliev.ProcurementService.Data/ReceiptReadiness.cs', 'Legacy.Maliev.ProcurementService.Domain/Legacy.Maliev.ProcurementService.Domain.csproj', 'Legacy.Maliev.ProcurementService.Domain/ProcurementEntities.cs', 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementRuntimeParityTests.cs', 'Legacy.Maliev.ProcurementService.Tests/Legacy.Maliev.ProcurementService.Tests.csproj', 'docs/procurement-file-metadata-binding-contract.json', 'docs/procurement-focused-lifecycle-contract.json', 'docs/procurement-focused-workflow-contract.json', 'docs/procurement-header-ignored-fields-contract.json', 'docs/procurement-master-query-contract.json', 'docs/procurement-metadata-identity-contract.json', 'docs/procurement-metadata-ignored-audits-contract.json', 'docs/procurement-po-header-hosted-red-contract.json', 'docs/procurement-supplier-address-causal-contract.json', 'docs/procurement-supplier-identity-contract.json', 'docs/procurement-supplier-ignored-audits-contract.json', 'scripts/observe-file-metadata-providers.py', 'scripts/observe-header-ignored-fields-providers.py', 'scripts/observe-metadata-identity-providers.py', 'scripts/observe-metadata-ignored-audits-providers.py', 'scripts/observe-supplier-address-providers.py', 'scripts/observe-supplier-identity-providers.py', 'scripts/observe-supplier-ignored-audits-providers.py', 'scripts/prepare-file-metadata-baseline.py', 'scripts/prepare-header-ignored-fields-baseline.py', 'scripts/prepare-metadata-identity-baseline.py', 'scripts/prepare-metadata-ignored-audits-baseline.py', 'scripts/prepare-supplier-address-causal-baseline.py', 'scripts/prepare-supplier-identity-baseline.py', 'scripts/prepare-supplier-ignored-audits-baseline.py', 'scripts/procurement_address_null_consumer.py', 'scripts/procurement_artifact_transport_consumer.py', 'scripts/require-metadata-identity-admission.py', 'scripts/supplier_address_owned_processes.py', 'scripts/test_file_metadata_binding_results.py', 'scripts/test_focused_workflow_results.py', 'scripts/test_header_ignored_fields_results.py', 'scripts/test_metadata_identity_results.py', 'scripts/test_metadata_ignored_audits_results.py', 'scripts/test_po_header_hosted_red.py', 'scripts/test_procurement_address_null_consumer.py', 'scripts/test_procurement_artifact_transport_consumer.py', 'scripts/test_procurement_auth_program_inputs.py', 'scripts/test_procurement_health_aliases.py', 'scripts/test_procurement_string_boundaries.py', 'scripts/test_query_fixture_encoding.py', 'scripts/test_supplier_address_causal_results.py', 'scripts/test_supplier_address_provider_observation.py', 'scripts/test_supplier_identity_results.py', 'scripts/test_supplier_ignored_audits_results.py', 'scripts/test_supplier_parent_audit_consumer.py', 'scripts/test_supplier_parent_audit_harness_consumer.py', 'scripts/tests/test_dormant_deployment.py', 'scripts/verify-file-metadata-binding-results.py', 'scripts/verify-focused-lifecycle-results.py', 'scripts/verify-focused-workflow-results.py', 'scripts/verify-header-ignored-fields-results.py', 'scripts/verify-master-query-results.py', 'scripts/verify-metadata-identity-results.py', 'scripts/verify-metadata-ignored-audits-results.py', 'scripts/verify-po-header-hosted-red.py', 'scripts/verify-procurement-auth-program.py', 'scripts/verify-procurement-defaults-deadline.py', 'scripts/verify-procurement-health-aliases.py', 'scripts/verify-procurement-literal-boundaries.py', 'scripts/verify-procurement-nullable-sorts.py', 'scripts/verify-procurement-string-boundaries.py', 'scripts/verify-purchase-order-header-results.py', 'scripts/verify-query-fixture-encoding.py', 'scripts/verify-runner-coverage.py', 'scripts/verify-supplier-address-causal-results.py', 'scripts/verify-supplier-identity-results.py', 'scripts/verify-supplier-ignored-audits-results.py', 'tools/ProcurementAuthProgram.Tests/public-graph-accepted-9c801.json', 'tools/ProcurementAuthProgram.Tests/public-graph-address-country-id.json', 'tools/ProcurementAuthProgram.Tests/public-graph-child-replay.json', 'tools/ProcurementAuthProgram.Tests/public-graph-file-bucket.json', 'tools/ProcurementAuthProgram.Tests/public-graph-file-metadata-binding.json', 'tools/ProcurementAuthProgram.Tests/public-graph-header-contact-ignored-fields.json', 'tools/ProcurementAuthProgram.Tests/public-graph-header-ignored-fields.json', 'tools/ProcurementAuthProgram.Tests/public-graph-metadata-ignored-audits.json', 'tools/ProcurementAuthProgram.Tests/public-graph-metadata-ignored-identity.json', 'tools/ProcurementAuthProgram.Tests/public-graph-purchase-order-address.json', 'tools/ProcurementAuthProgram.Tests/public-graph-source-body-input.json', 'tools/ProcurementAuthProgram.Tests/public-graph-supplier-address.json', 'tools/ProcurementAuthProgram.Tests/public-graph-supplier-ignored-audits.json', 'tools/ProcurementAuthProgram.Tests/public-graph-supplier-ignored-identity.json', 'tools/ProcurementAuthProgram.Tests/public-graph-supplier-omitted-size.json', 'tools/ProcurementAuthProgram.Tests/public-graph.json']
CHECKOUTS = {'docs/Invoke-StartupArtifactProof.ps1': {'archiveBlob': '09a0611d4dc205b4e5f6b1322b7e855641c032c1',
                                          'archiveBytes': 6698,
                                          'basis': 'Exact committed *.ps1 text eol=crlf attribute; source inspection '
                                                   'only, no runtime guard normalization added',
                                          'gitBlob': '95d182aa50fedc6ee5f0b8c204b9899d7df744f3',
                                          'gitBytes': 6590,
                                          'path': 'docs/Invoke-StartupArtifactProof.ps1'},
 'scripts/Render-DormantLegacyProcurementDeployment.ps1': {'archiveBlob': 'ce5eaa9fbdc5bdd0bbf88fbce8af572331b9a594',
                                                           'archiveBytes': 1853,
                                                           'basis': 'Exact committed *.ps1 text eol=crlf attribute; '
                                                                    'source inspection only, no runtime guard '
                                                                    'normalization added',
                                                           'gitBlob': '6dab02dceb64cfa552502ba0236a8c21e4992690',
                                                           'gitBytes': 1822,
                                                           'path': 'scripts/Render-DormantLegacyProcurementDeployment.ps1'}}
CONTROL_SHA256 = '1a2d234661a03ebe637e97a6e904f24b6e58e2cb77df642a256e90b8a6e017ae'
# END CLOSED CONSTANTS

MODULE='scripts/procurement_dependency_consumer.py'
CONTROLS='scripts/test_procurement_dependency_consumer.py'
PROFILE='scripts/procurement-dependency-source-profile.json'
VIEWS=[]

def need(value,message):
    if not value:raise ValueError('Dependency consumer: '+message)

def same(a,b):return json.dumps(a,sort_keys=True,separators=(',',':'))==json.dumps(b,sort_keys=True,separators=(',',':'))

def blob_bytes(raw):return hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()

def record(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),gitBlob=blob_bytes(raw))

def read(root,name):
    need(isinstance(name,str) and '\\' not in name and ':' not in name and all(p not in ('','.','..') for p in name.split('/')),'closed relative path')
    root=Path(root);path=root/name
    for node in (path,*path.parents):
        if node==root.parent:break
        need(not node.is_symlink() and not (hasattr(node,'is_junction') and node.is_junction()),'source link refused')
    before=path.lstat();identity=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns)
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and 0<before.st_size<=1048576,'bounded regular source')
    with path.open('rb') as stream:
        need(identity(os.fstat(stream.fileno()))==identity(before),'source replaced before read')
        raw=stream.read(1048577)
        need(identity(os.fstat(stream.fileno()))==identity(before),'source changed during read')
    need(len(raw)==before.st_size and identity(path.lstat())==identity(before),'source replaced after read')
    return raw

LOADED_MODULE_BYTES=read(Path(__file__).resolve().parents[1],MODULE)

def parse(raw):
    def unique(pairs):
        result={}
        for key,value in pairs:
            need(key not in result,'duplicate JSON field');result[key]=value
        return result
    return json.loads(raw,object_pairs_hook=unique)

def archived(root,name):
    row=ARCHIVES[name];raw=read(root,row['archive'])
    need(same(record(raw),{k:row[k] for k in ('bytes','sha256','gitBlob')}),'immutable predecessor: '+name)
    return raw

def transformed(root,name):
    lines=archived(root,name).splitlines(keepends=True)
    for edit in reversed(TRANSFORMS[name]):
        at=edit['startLine']-1
        need(b''.join(lines[at:at+edit['oldLineCount']])==edit['before'].encode(),'fixed source preimage')
        lines[at:at+edit['oldLineCount']]=[edit['after'].encode()]
    return b''.join(lines)

def expected_profile(root):
    return dict(schemaVersion=1,profile='procurement-ef13-current-consumer',predecessorMain=MAIN,
        currentChanges=[dict(path=p,predecessor=ORIGINAL[p],current=record(transformed(root,p))) for p in sorted(TRANSFORMS)],
        additionalInputs=[dict(path=p,**record(read(root,p))) for p in sorted({MODULE,CONTROLS}|{v['archive'] for v in ARCHIVES.values()})],
        executionGranted=False,sdkGranted=False,runtimeQualified=False)

def canonical_blob(name,raw):
    row=CHECKOUTS.get(name)
    if row and blob_bytes(raw)==row['archiveBlob'] and len(raw)==row['archiveBytes']:return row['gitBlob']
    return blob_bytes(raw)

def metadata_git(root,*args):
    with tempfile.TemporaryFile() as output:
        subprocess.run(['git','-C',str(root),*args],stdout=output,check=True,timeout=10)
        output.seek(0);raw=output.read(4*1024*1024+1)
    need(len(raw)<=4*1024*1024,'Git metadata byte bound')
    return raw

def process_identity():
    if os.name=='nt':
        from ctypes import wintypes as w
        k=ctypes.WinDLL('kernel32',use_last_error=True);k.GetCurrentProcess.restype=w.HANDLE
        k.GetProcessTimes.argtypes=[w.HANDLE,*([ctypes.POINTER(w.FILETIME)]*4)];times=[w.FILETIME() for _ in range(4)]
        need(k.GetProcessTimes(k.GetCurrentProcess(),*[ctypes.byref(t) for t in times]),'own process identity')
        return dict(pid=os.getpid(),creationFileTime100ns=(times[0].dwHighDateTime<<32)|times[0].dwLowDateTime)
    return dict(pid=os.getpid(),bootId=Path('/proc/sys/kernel/random/boot_id').read_text().strip(),startTicks=Path('/proc/self/stat').read_text().rsplit(') ',1)[1].split()[19])

def _authenticate_bytes(root):
    need(read(root,MODULE)==LOADED_MODULE_BYTES,'loaded dependency verifier changed')
    need(hashlib.sha256(read(root,CONTROLS)).hexdigest()==CONTROL_SHA256,'exact dependency controls')
    profile=parse(read(root,PROFILE))
    need(same(profile,expected_profile(root)),'closed source profile/false grants')
    for name in ARCHIVES:archived(root,name)
    expected={}
    for name in sorted(set(PROTECTED) | set(TRANSFORMS)):
        raw=transformed(root,name) if name in TRANSFORMS else read(root,name)
        need(read(root,name)==raw,'fixed current source: '+name)
        if name not in TRANSFORMS:need(same(record(raw),ORIGINAL[name]),'retained input changed: '+name)
        expected[name]=canonical_blob(name,raw)
    extra={MODULE,CONTROLS,PROFILE}|{v['archive'] for v in ARCHIVES.values()}
    expected.update({name:blob_bytes(read(root,name)) for name in extra})
    # Validation-only additions are admitted by exact content, never by path prefix.
    for name,digest in _AUDITED_SUPPLIER_VALIDATION.items():
        need(blob_bytes(read(root,name))==digest,'exact Supplier validation input: '+name)
        if name == _SETUP_AUDITED:
            _previous_setup(name, read(root,name))
        expected[name]=digest
    extra.update(_AUDITED_SUPPLIER_VALIDATION)
    for name in _UPLOAD_DIRECT:
        raw = read(root, name)
        need(same(record(_previous_upload(name, _previous_setup(name, raw))), ORIGINAL[name]), 'exact historical upload source: '+name)
        expected[name] = blob_bytes(raw)
    return profile,expected,extra

def authenticate_dependency(root,git=None):
    profile,expected,extra=_authenticate_bytes(root)
    query=git or metadata_git
    raw=query(root,'ls-tree','-r','-z','HEAD')
    need(len(raw)<=4*1024*1024,'current Git metadata byte bound')
    observed={}
    for item in raw.split(b'\0'):
        if item:
            info,name=item.split(b'\t',1);observed[name.decode()]=info.decode()
    need(set(observed)==set(ORIGINAL)|extra,'exact tracked source roster')
    for name,digest in expected.items():need(observed.get(name)=='100644 blob '+digest,'current working/HEAD source differs: '+name)
    return profile

def dependency_runtime_blob(path,previous):
    if path not in DEPENDENCIES:return previous
    need(previous==DEPENDENCIES[path]['before'],'exact dependency preimage: '+path)
    return DEPENDENCIES[path]['after']

def dependency_consumer_inputs(previous):
    need(isinstance(previous,dict),'source input map')
    current=dict(previous)
    for path,row in DEPENDENCIES.items():
        need(current.get(path)=='100644 blob '+row['before'],'exact current-map preimage: '+path)
        current[path]='100644 blob '+row['after']
    return current

def require_dependency_runtime(candidate,blob=None,git=None):
    authenticate_dependency(candidate,git)
    return {'Legacy.Maliev.ProcurementService.Data/Legacy.Maliev.ProcurementService.Data.csproj'}

def current_dependency_script_binding(candidate,path,previous,blob,git):
    # The unchanged per-row working/HEAD equalities remain at the caller;
    # require_script_bindings authenticates this complete source profile once.
    if path not in TRANSFORMS:return previous
    need(previous==ORIGINAL[path]['gitBlob'],'exact historical script binding')
    return blob_bytes(transformed(candidate,path))

def dependency_restoration_digests(root,previous,git=None):
    # A PO RED intentionally replaces Program/removes one converter. Authenticate
    # only fixed build inputs, hooks, controls and immutable manifests here;
    # the original restore loop restores and verifies ALL eleven current sources.
    need(read(root,MODULE)==LOADED_MODULE_BYTES,'loaded dependency verifier changed')
    need(hashlib.sha256(read(root,CONTROLS)).hexdigest()==CONTROL_SHA256,'exact dependency controls')
    need(same(parse(read(root,PROFILE)),expected_profile(root)),'closed restoration source profile')
    for name in TRANSFORMS:need(read(root,name)==transformed(root,name),'fixed restoration dependency/hook source')
    query=git or metadata_git
    for name,row in DEPENDENCIES.items():
        need(query(root,'rev-parse','HEAD:'+name).decode().strip()==row['after'],'restoration dependency working/HEAD differs')
    for name in PROTECTED:
        if name.startswith(('docs/','scripts/','tools/ProcurementAuthProgram.Tests/public-graph')) and name not in TRANSFORMS:
            need(same(record(read(root,name)),ORIGINAL[name]),'retained restoration witness')
    path='Legacy.Maliev.ProcurementService.Api/Legacy.Maliev.ProcurementService.Api.csproj'
    need(type(previous) is dict and len(previous)==11 and previous.get(path)==ORIGINAL[path]['sha256'],'exact eleven-source API preimage')
    tests='Legacy.Maliev.ProcurementService.Tests/Legacy.Maliev.ProcurementService.Tests.csproj'
    need(previous.get(tests)==ORIGINAL[tests]['sha256'],'exact eleven-source test project preimage')
    tests_bytes=transformed(root,tests)
    need(query(root,'rev-parse','HEAD:'+tests).decode().strip()==blob_bytes(tests_bytes),
         'restoration test project working/HEAD differs')
    result=dict(previous)
    result[path]=hashlib.sha256(transformed(root,path)).hexdigest()
    result[tests]=hashlib.sha256(tests_bytes).hexdigest()
    return result

@contextlib.contextmanager
def historical_view(root,git=None):
    # Pure historical assertions authenticate bytes, not synthetic Git HEAD.
    # Real admission never calls this projection and always checks actual HEAD.
    _authenticate_bytes(root)
    parent=Path(root).resolve().parent
    with tempfile.TemporaryDirectory(prefix='.procurement-dependency-ebf-',dir=parent) as temporary:
        owner=Path(temporary);need(owner.resolve().parent==parent,'owned historical view')
        (owner/'task-owner.json').write_text(json.dumps(dict(task='Procurement59-historical-tests',process=process_identity(),created=time.time(),leaseSeconds=120)))
        target=owner/'source';target.mkdir()
        for name,row in ORIGINAL.items():
            raw=archived(root,name) if name in ARCHIVES else read(root,name)
            if name in _UPLOAD_DIRECT:
                raw = _previous_upload(name, _previous_setup(name, raw))
            need(same(record(raw),row),'bound historical source: '+name)
            destination=target/name;destination.parent.mkdir(parents=True,exist_ok=True);destination.write_bytes(raw)
        # Old source assertions that read Git metadata get a real task-owned
        # source snapshot with the EXACT accepted main tree, never fake HEAD data.
        environment=os.environ.copy();environment.update(GIT_CONFIG_NOSYSTEM='1',GIT_CONFIG_GLOBAL=os.devnull,GIT_TERMINAL_PROMPT='0')
        def run(*args,input=None):
            return subprocess.check_output(['git','-c','core.autocrlf=false','-c','core.hooksPath='+str(owner/'disabled-hooks'),'-C',str(target),*args],input=input,env=environment,stderr=subprocess.PIPE,timeout=15)
        run('init','--initial-branch=historical-source-test')
        run('config','core.longpaths','true')
        # One real Git import avoids a slow repeated worktree/index scan. Blob
        # bodies use authenticated lengths; paths come only from the sealed map.
        stream=bytearray();marks=[]
        for index,name in enumerate(sorted(ORIGINAL),1):
            need(not any(c in name for c in ('\n','\r','\0','"')),'closed historical Git path')
            raw=read(target,name)
            if name in CHECKOUTS:raw=raw.replace(b'\r\n',b'\n')
            need(blob_bytes(raw)==canonical_blob(name,read(target,name)),'exact historical Git blob')
            stream.extend(f'blob\nmark :{index}\ndata {len(raw)}\n'.encode()+raw+b'\n');marks.append((index,name))
        message=b'Unpublished exact predecessor source fixture'
        stream.extend(b'commit refs/heads/historical-source-test\ncommitter Procurement source controls <source-controls@example.invalid> 0 +0000\ndata '+str(len(message)).encode()+b'\n'+message+b'\n')
        for index,name in marks:stream.extend(f'M 100644 :{index} {name}\n'.encode())
        stream.extend(b'\ndone\n')
        run('fast-import','--quiet',input=bytes(stream))
        need(run('rev-parse','HEAD^{tree}').decode().strip()==MAIN_TREE,'exact accepted historical Git tree')
        yield target

def historical_scripts(script):
    root=Path(script).resolve().parents[1]
    owner=historical_view(root)
    view=owner.__enter__();VIEWS.append(owner)
    atexit.unregister(close_views);atexit.register(close_views)
    return view/'scripts'

def close_views():
    while VIEWS:VIEWS.pop().__exit__(None,None,None)

atexit.register(close_views)


# Exact package-version successor; original history, input roster, and execution grants remain sealed.
import re
need(CONTROL_SHA256=='1a2d234661a03ebe637e97a6e904f24b6e58e2cb77df642a256e90b8a6e017ae',
     'Retain the exact inherited negative-control identity')
CONTROL_SHA256='78d2bafb88a1260e126cb9eb73d19c3871193c5082272321985ec0e9387f2d22'
_prior_transformed = transformed
_prior_expected_profile = expected_profile
_package_release_pins = {
    'Directory.Build.props': ('da83d69d946c60539143c7009ffa5adc953f76ad', 'f97fbbe6e5b8d3a653d6ec3f84baa4b3b6e053a0', 3),
    'Legacy.Maliev.ProcurementService.Api/Legacy.Maliev.ProcurementService.Api.csproj': (
        'd8f61ede45680c9c8f88ba3d2d38f3e0932516a0','a642d04cc75fc06be5a80375982e6b0d7209316c',2),
    'Legacy.Maliev.ProcurementService.Data/Legacy.Maliev.ProcurementService.Data.csproj': (
        '812c4723e641296057f65e7550356995424f72ee','9e9188754182fb32a35ddd8a847b007b62218fbe',4),
}
_package_release_regex = re.compile(
    rb'(Microsoft\.(?:EntityFrameworkCore(?:\.Abstractions|\.Relational|\.Design)?|Extensions\.(?:Caching|Logging)\.Abstractions)" Version=")(10\.0\.13)(")'
    rb'|(Npgsql\.EntityFrameworkCore\.PostgreSQL" Version=")(10\.0\.3)(")')
need(set(_package_release_pins)==set(DEPENDENCIES), 'Exact package roster remains required')
for _path,(_previous,_current,_count) in _package_release_pins.items():
    need(DEPENDENCIES[_path]['after']==_previous and DEPENDENCIES[_path]['before']==ORIGINAL[_path]['gitBlob'],
         'Exact existing dependency lineage required')
    DEPENDENCIES[_path]={'before':DEPENDENCIES[_path]['before'],'after':_current}


def transformed(root,name):
    previous=_prior_transformed(root,name)
    if name not in _package_release_pins:
        return previous
    previous_blob,current_blob,reviewed_count=_package_release_pins[name]
    need(blob_bytes(previous)==previous_blob,'Exact reviewed prior package postimage required')
    def advance(m):
        return (m[1]+b'10.0.15'+m[3]) if m[1] else (m[4]+b'10.0.4'+m[6])
    current,count=_package_release_regex.subn(advance,previous)
    need(count==reviewed_count and blob_bytes(current)==current_blob,'Exact nine reviewed pin changes required')
    return current


def expected_profile(root):
    active=_prior_expected_profile(root)
    active['schemaVersion']=2
    active['profile']='procurement-ef15-current-consumer'
    active['packageSourceSuccessor']={
        'previousProfileSha256':'da5e9e57c141d76c1f5f4a4ae9aa6e04e6a331b579355ef6c5ce473c462c7657',
        'previousProtectedSource':'81ea7050f05103c95d3fada2dcb7308fb9462d95',
        'reviewedChanges':[{'path':p,'previousGitBlob':old,'currentGitBlob':new,'versionPinCount':n}
                           for p,(old,new,n) in sorted(_package_release_pins.items())],
    }
    return active


# Keep the original package-release transformation intact; advance only the reviewed .NET 11 source.

_net11_archives = {'.github/workflows/_build-and-test.yml': {'archive': 'scripts/dependency-predecessors/main-ebf-20.bin',
                                           'bytes': 10563,
                                           'gitBlob': '362019e8979fd6268c439d9be724cb51fe7eb6ef',
                                           'sha256': '426f4a7e5b36a52f23b6799860b3115605af51e567659289ac27c13c982af1ad'},
 'Legacy.Maliev.ProcurementService.Api/Dockerfile': {'archive': 'scripts/dependency-predecessors/main-ebf-21.bin',
                                                     'bytes': 1330,
                                                     'gitBlob': 'b2c525d395006937f2faf1dbbe0ffa53b669e6d0',
                                                     'sha256': '34bb4f012e49dc09e03390cd383402aa56fbe72062ad57b86350ad7f14a68793'},
 'Legacy.Maliev.ProcurementService.Application/Legacy.Maliev.ProcurementService.Application.csproj': {'archive': 'scripts/dependency-predecessors/main-ebf-22.bin',
                                                                                                      'bytes': 482,
                                                                                                      'gitBlob': '8f5ac62cbd3b2f8cf8370a899a575e25d4a07dab',
                                                                                                      'sha256': '242674f76261bb05fc8e079c764a4e53c5c82c187a7f039b968b1d6e883a6ab8'},
 'Legacy.Maliev.ProcurementService.Domain/Legacy.Maliev.ProcurementService.Domain.csproj': {'archive': 'scripts/dependency-predecessors/main-ebf-23.bin',
                                                                                            'bytes': 327,
                                                                                            'gitBlob': '51addf44ecf979d69d9d77527d402f14c06a4fa5',
                                                                                            'sha256': '0aec8d23fc31d062753209091db0c1b51aef9b67e0ed3626bf0dee66e38dc118'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementAddressAndFileCreateLiteralSourceTests.cs': {'archive': 'scripts/dependency-predecessors/main-ebf-24.bin',
                                                                                                             'bytes': 6014,
                                                                                                             'gitBlob': '887aac7c745dd09b7617aa656683c66f0e1f2720',
                                                                                                             'sha256': 'fafbd6c9d093ce6346bad827cfab7e565b8df6f8e355054b4e9d58b4eddc853f'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementChildLifecycleTests.cs': {'archive': 'scripts/dependency-predecessors/main-ebf-28.bin',
                                                                                          'bytes': 13526,
                                                                                          'gitBlob': 'f9b4e2b337d1e2dce1f94a9c68c18f22ab444456',
                                                                                          'sha256': '2516124df5029a659fdb9a7e04d508a40ad9e835ff1f3eb0188d7e96da63be6e'},
 'Legacy.Maliev.ProcurementService.Tests/Legacy.Maliev.ProcurementService.Tests.csproj': {'archive': 'scripts/dependency-predecessors/main-ebf-25.bin',
                                                                                          'bytes': 1798,
                                                                                          'gitBlob': 'af7ca6ae938ae85cac598a75852e38863fa6912a',
                                                                                          'sha256': '2cfb0dfb61be65baad2c1109954b8210b3be8b9d5648b31e5a2fcf38a5bb6d1c'},
 'Legacy.Maliev.ProcurementService.Tests/Workflows/WorkflowContractTests.cs': {'archive': 'scripts/dependency-predecessors/main-ebf-26.bin',
                                                                               'bytes': 54436,
                                                                               'gitBlob': '69dd38abb2b72f8b295ce1a160a68a47a2dbc89d',
                                                                               'sha256': '8ff79ccc9e5c516d493b3295cf1dfaaf5a2ddf5156cfc452e289b9a9ccf0adfd'},
 'tools/ProcurementAuthProgram.Tests/Procurement.AuthProgram.Tests.csproj': {'archive': 'scripts/dependency-predecessors/main-ebf-27.bin',
                                                                             'bytes': 1274,
                                                                             'gitBlob': '94a238353a17cbc811af5cf8afdadbea26587ab6',
                                                                             'sha256': 'e6f812938471665dee5d238c59dac30a1005a5a64b43f01b6b4deb8701bf9327'}}
_net11_transform_roster = {'.github/workflows/_build-and-test.yml': [{'after': '          dotnet-version: 11.0.x\n',
                                            'before': '          dotnet-version: 10.0.x\n',
                                            'oldLineCount': 1,
                                            'startLine': 40},
                                           {'after': '          dotnet-version: 11.0.x\n',
                                            'before': '',
                                            'oldLineCount': 0,
                                            'startLine': 109}],
 'Legacy.Maliev.ProcurementService.Api/Dockerfile': [{'after': 'FROM mcr.microsoft.com/dotnet/sdk:11.0 AS '
                                                               'build\n',
                                                      'before': 'FROM mcr.microsoft.com/dotnet/sdk:10.0 AS '
                                                                'build\n',
                                                      'oldLineCount': 1,
                                                      'startLine': 2},
                                                     {'after': 'FROM mcr.microsoft.com/dotnet/aspnet:11.0 AS '
                                                               'runtime\n',
                                                      'before': 'FROM mcr.microsoft.com/dotnet/aspnet:10.0 '
                                                                'AS runtime\n',
                                                      'oldLineCount': 1,
                                                      'startLine': 18}],
 'Legacy.Maliev.ProcurementService.Application/Legacy.Maliev.ProcurementService.Application.csproj': [{'after': '    '
                                                                                                                '<TargetFramework>net11.0</TargetFramework>\n',
                                                                                                       'before': '    '
                                                                                                                 '<TargetFramework>net10.0</TargetFramework>\n',
                                                                                                       'oldLineCount': 1,
                                                                                                       'startLine': 8}],
 'Legacy.Maliev.ProcurementService.Domain/Legacy.Maliev.ProcurementService.Domain.csproj': [{'after': '    '
                                                                                                      '<TargetFramework>net11.0</TargetFramework>\n',
                                                                                             'before': '    '
                                                                                                       '<TargetFramework>net10.0</TargetFramework>\n',
                                                                                             'oldLineCount': 1,
                                                                                             'startLine': 4}],
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementAddressAndFileCreateLiteralSourceTests.cs': [{'after': '        '
                                                                                                                       '// '
                                                                                                                       'TestServer '
                                                                                                                       'needs '
                                                                                                                       'a '
                                                                                                                       'canonical '
                                                                                                                       'Uri. '
                                                                                                                       'Keep '
                                                                                                                       'the '
                                                                                                                       'whitespace-bearing '
                                                                                                                       'values '
                                                                                                                       'before '
                                                                                                                       'a '
                                                                                                                       'final\n'
                                                                                                                       '        '
                                                                                                                       '// '
                                                                                                                       'ignored '
                                                                                                                       'query '
                                                                                                                       'parameter '
                                                                                                                       'so '
                                                                                                                       'the '
                                                                                                                       '.NET '
                                                                                                                       '11 '
                                                                                                                       'client '
                                                                                                                       'cannot '
                                                                                                                       'trim '
                                                                                                                       'their '
                                                                                                                       'encoded '
                                                                                                                       'spaces.\n'
                                                                                                                       '        '
                                                                                                                       'using '
                                                                                                                       'var '
                                                                                                                       'created '
                                                                                                                       '= '
                                                                                                                       'await '
                                                                                                                       'client.PostAsync(\n'
                                                                                                                       '            '
                                                                                                                       '$"/purchaseorders/93/files?bucket={Uri.EscapeDataString(bucket)}&objectName={Uri.EscapeDataString(objectName)}&_fixture=1", '
                                                                                                                       'null);\n',
                                                                                                              'before': '        '
                                                                                                                        'using '
                                                                                                                        'var '
                                                                                                                        'created '
                                                                                                                        '= '
                                                                                                                        'await '
                                                                                                                        'client.PostAsync($"/purchaseorders/93/files?bucket={Uri.EscapeDataString(bucket)}&objectName={Uri.EscapeDataString(objectName)}", '
                                                                                                                        'null);\n',
                                                                                                              'oldLineCount': 1,
                                                                                                              'startLine': 61}],
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementChildLifecycleTests.cs': [{'after': '        '
                                                                                                    '// Keep '
                                                                                                    'encoded '
                                                                                                    'trailing '
                                                                                                    'filename '
                                                                                                    'spaces '
                                                                                                    'off the '
                                                                                                    'end of '
                                                                                                    "TestServer's "
                                                                                                    'canonical '
                                                                                                    'URI.\n'
                                                                                                    '        '
                                                                                                    'using '
                                                                                                    'var '
                                                                                                    'created '
                                                                                                    '= await '
                                                                                                    'client.PostAsync($"/purchaseorders/{first.Id}/files?bucket=owned-metadata&objectName={Uri.EscapeDataString(createdObject)}&_fixture=1", '
                                                                                                    'null);\n',
                                                                                           'before': '        '
                                                                                                     'using '
                                                                                                     'var '
                                                                                                     'created '
                                                                                                     '= '
                                                                                                     'await '
                                                                                                     'client.PostAsync($"/purchaseorders/{first.Id}/files?bucket=owned-metadata&objectName={Uri.EscapeDataString(createdObject)}", '
                                                                                                     'null);\n',
                                                                                           'oldLineCount': 1,
                                                                                           'startLine': 86}],
 'Legacy.Maliev.ProcurementService.Tests/Legacy.Maliev.ProcurementService.Tests.csproj': [{'after': '    '
                                                                                                    '<TargetFramework>net11.0</TargetFramework>\n',
                                                                                           'before': '    '
                                                                                                     '<TargetFramework>net10.0</TargetFramework>\n',
                                                                                           'oldLineCount': 1,
                                                                                           'startLine': 4},
                                                                                          {'after': '    '
                                                                                                    '<PackageReference '
                                                                                                    'Include="Microsoft.AspNetCore.Mvc.Testing" '
                                                                                                    'Version="10.0.12" '
                                                                                                    '/>\n',
                                                                                           'before': '    '
                                                                                                     '<PackageReference '
                                                                                                     'Include="Microsoft.AspNetCore.Mvc.Testing" '
                                                                                                     'Version="10.0.3" '
                                                                                                     '/>\n',
                                                                                           'oldLineCount': 1,
                                                                                           'startLine': 13}],
 'Legacy.Maliev.ProcurementService.Tests/Workflows/WorkflowContractTests.cs': [{'after': '        var '
                                                                                         'sharedInputs = new '
                                                                                         'Dictionary<string, '
                                                                                         'string>(StringComparer.Ordinal)\n'
                                                                                         '        {\n'
                                                                                         '            '
                                                                                         '["solution"] = '
                                                                                         '"Legacy.Maliev.ProcurementService.slnx",\n'
                                                                                         '            '
                                                                                         '["use-local-maliev-dependencies"] '
                                                                                         '= "true",\n'
                                                                                         '        };\n'
                                                                                         '        if '
                                                                                         '(!historicalFixture)\n'
                                                                                         '            '
                                                                                         'sharedInputs.Add("dotnet-version", '
                                                                                         '"11.0.x");\n'
                                                                                         '        '
                                                                                         'ValidateStep(steps.Children[3], '
                                                                                         'SharedValidationAction, '
                                                                                         'sharedInputs);\n',
                                                                                'before': '        '
                                                                                          'ValidateStep(\n'
                                                                                          '            '
                                                                                          'steps.Children[3],\n'
                                                                                          '            '
                                                                                          'SharedValidationAction,\n'
                                                                                          '            new '
                                                                                          'Dictionary<string, '
                                                                                          'string>(StringComparer.Ordinal)\n'
                                                                                          '            {\n'
                                                                                          '                '
                                                                                          '["solution"] = '
                                                                                          '"Legacy.Maliev.ProcurementService.slnx",\n'
                                                                                          '                '
                                                                                          '["use-local-maliev-dependencies"] '
                                                                                          '= "true",\n'
                                                                                          '            });\n',
                                                                                'oldLineCount': 8,
                                                                                'startLine': 578},
                                                                               {'after': '            new '
                                                                                         'Dictionary<string, '
                                                                                         'string>(StringComparer.Ordinal) '
                                                                                         '{ '
                                                                                         '["dotnet-version"] '
                                                                                         '= "11.0.x" });\n',
                                                                                'before': '            new '
                                                                                          'Dictionary<string, '
                                                                                          'string>(StringComparer.Ordinal) '
                                                                                          '{ '
                                                                                          '["dotnet-version"] '
                                                                                          '= "10.0.x" });\n',
                                                                                'oldLineCount': 1,
                                                                                'startLine': 758}],
 'tools/ProcurementAuthProgram.Tests/Procurement.AuthProgram.Tests.csproj': [{'after': '    '
                                                                                       '<TargetFramework>net11.0</TargetFramework>\n',
                                                                              'before': '    '
                                                                                        '<TargetFramework>net10.0</TargetFramework>\n',
                                                                              'oldLineCount': 1,
                                                                              'startLine': 3}]}
_net11_package_successor = {'Legacy.Maliev.ProcurementService.Api/Legacy.Maliev.ProcurementService.Api.csproj': {'current': '5356feca83f183e1d50f51ced7d6e1c6bac4ca80',
                                                                                      'edits': [{'after': '    '
                                                                                                          '<TargetFramework>net11.0</TargetFramework>\n',
                                                                                                 'before': '    '
                                                                                                           '<TargetFramework>net10.0</TargetFramework>\n',
                                                                                                 'oldLineCount': 1,
                                                                                                 'startLine': 4}],
                                                                                      'prior': 'a642d04cc75fc06be5a80375982e6b0d7209316c'},
 'Legacy.Maliev.ProcurementService.Data/Legacy.Maliev.ProcurementService.Data.csproj': {'current': '78ee8597831f65c5ec36fef3ef9b8e2f3e546f25',
                                                                                        'edits': [{'after': '',
                                                                                                   'before': '    '
                                                                                                             '<PackageReference '
                                                                                                             'Include="Microsoft.Extensions.Caching.Abstractions" '
                                                                                                             'Version="10.0.15" '
                                                                                                             '/>\n'
                                                                                                             '    '
                                                                                                             '<PackageReference '
                                                                                                             'Include="Microsoft.Extensions.Logging.Abstractions" '
                                                                                                             'Version="10.0.15" '
                                                                                                             '/>\n',
                                                                                                   'oldLineCount': 2,
                                                                                                   'startLine': 13},
                                                                                                  {'after': '    '
                                                                                                            '<TargetFramework>net11.0</TargetFramework>\n',
                                                                                                   'before': '    '
                                                                                                             '<TargetFramework>net10.0</TargetFramework>\n',
                                                                                                   'oldLineCount': 1,
                                                                                                   'startLine': 19}],
                                                                                        'prior': '9e9188754182fb32a35ddd8a847b007b62218fbe'}}

need(set(_net11_archives)==set(_net11_transform_roster)
     and not set(_net11_archives).intersection(ARCHIVES)
     and not set(_net11_transform_roster).intersection(TRANSFORMS),
     'Exact nonoverlapping .NET 11 archive roster')
ARCHIVES.update(_net11_archives)
TRANSFORMS.update(_net11_transform_roster)
_ef15_transformed = transformed
_ef15_expected_profile = expected_profile
for _path,_row in _net11_package_successor.items():
    need(DEPENDENCIES[_path]['after']==_row['prior'], 'Exact EF15 predecessor of .NET 11 project')
    DEPENDENCIES[_path]={'before':DEPENDENCIES[_path]['before'],'after':_row['current']}


def transformed(root,name):
    previous=_ef15_transformed(root,name)
    row=_net11_package_successor.get(name)
    if row is None:
        return previous
    need(blob_bytes(previous)==row['prior'],'Exact EF15 project bytes before .NET 11')
    lines=previous.splitlines(keepends=True)
    for edit in reversed(row['edits']):
        at=edit['startLine']-1
        need(b''.join(lines[at:at+edit['oldLineCount']])==edit['before'].encode(),
             'Exact .NET 11 project source preimage')
        lines[at:at+edit['oldLineCount']]=[edit['after'].encode()]
    candidate=b''.join(lines)
    need(blob_bytes(candidate)==row['current'],'Exact .NET 11 project postimage')
    return candidate


def expected_profile(root):
    active=_ef15_expected_profile(root)
    active['schemaVersion']=3
    active['profile']='procurement-ef15-net11-current-consumer'
    active['net11SourceSuccessor']={
        'previousProfileGitBlob':'bf9e1745121082d43ce8c5ce43d2dabdbbec1603',
        'newArchivePaths':sorted(_net11_archives),
        'projectPostimages':[dict(path=p,previousGitBlob=r['prior'],currentGitBlob=r['current'])
                             for p,r in sorted(_net11_package_successor.items())],
    }
    return active

# Seal the reviewed .NET 11 negative controls after the older EF15 seal.
need(CONTROL_SHA256=='78d2bafb88a1260e126cb9eb73d19c3871193c5082272321985ec0e9387f2d22','Retain the exact EF15 controls lineage')
CONTROL_SHA256='0fcd3f3210f3d7fbde4e84a3e3cf015ea789f380eeac7ee643a6da1ea1a9647e'


# Current 74-input inventories only: the frozen producer and three runtime
# project bindings above retain their existing identities.
_net11_consumer_map_successor = {'Legacy.Maliev.ProcurementService.Api/Dockerfile': ('b2c525d395006937f2faf1dbbe0ffa53b669e6d0', '253cd8ac921da180268b979174159b27d5d1be26'), 'Legacy.Maliev.ProcurementService.Application/Legacy.Maliev.ProcurementService.Application.csproj': ('8f5ac62cbd3b2f8cf8370a899a575e25d4a07dab', '32700af758c35381bb5c7c4a746c3acdd989d224'), 'Legacy.Maliev.ProcurementService.Domain/Legacy.Maliev.ProcurementService.Domain.csproj': ('51addf44ecf979d69d9d77527d402f14c06a4fa5', '895ab2332f7c402753731c11e52f908e5c57359c'), 'Legacy.Maliev.ProcurementService.Tests/Legacy.Maliev.ProcurementService.Tests.csproj': ('af7ca6ae938ae85cac598a75852e38863fa6912a', 'e6a61a84f1d8b44d71915700cc2e0c57364d5fae')}
need(not set(_net11_consumer_map_successor).intersection(DEPENDENCIES),
     'Nonoverlapping .NET 11 consumer-map roster')
for _path,(_before,_after) in _net11_consumer_map_successor.items():
    need(ORIGINAL[_path]['gitBlob']==_before and _path in _net11_transform_roster,
         'Exact .NET 11 consumer-map lineage: '+_path)
_ef15_and_net11_package_consumer_inputs = dependency_consumer_inputs

def dependency_consumer_inputs(previous):
    current=_ef15_and_net11_package_consumer_inputs(previous)
    need(len(current)==74,'Exact current consumer-map roster size')
    for path,(before,after) in _net11_consumer_map_successor.items():
        need(current.get(path)=='100644 blob '+before,'Exact .NET 11 consumer-map preimage: '+path)
        current[path]='100644 blob '+after
    return current

_net11_source_profile = expected_profile

def expected_profile(root):
    active=_net11_source_profile(root)
    for path,(_,after) in _net11_consumer_map_successor.items():
        need(blob_bytes(transformed(root,path))==after,'Exact transformed consumer-map postimage: '+path)
    active['net11SourceSuccessor']['consumerMapPostimages']=[
        dict(path=path,previousGitBlob=before,currentGitBlob=after)
        for path,(before,after) in sorted(_net11_consumer_map_successor.items())
    ]
    return active

need(CONTROL_SHA256=='0fcd3f3210f3d7fbde4e84a3e3cf015ea789f380eeac7ee643a6da1ea1a9647e','Retain the exact .NET 11 control lineage')
CONTROL_SHA256='366f0bc51dc3fcfc9c7141e0109ea4a40b0b7fbe9223a61a16c389fe5324673f'


# Bind the authenticated native candidate at the six predecessor proof lanes.
# Reuse the original archived scripts; their historical views never invoke this adapter.
_net11_guard_successor = {'scripts/prepare-header-ignored-fields-baseline.py': {'current': 'bded35ad91c628421417363e018fb66e3b48d7ad',
                                                       'prior': '182211e0f316cae20d36c4e79381c1f559a49db1'},
 'scripts/prepare-metadata-ignored-audits-baseline.py': {'current': '11054cae78c74e4d58e417b10348bd8f45212444',
                                                         'prior': '11113a69f002f65087b0866a0c1d014c3f6e76ad'},
 'scripts/prepare-supplier-ignored-audits-baseline.py': {'current': '336f558657c732be6ebbfb90727c86aae3b7b2d5',
                                                         'prior': 'aac9f469ae5e34f6da480c7126ee0fddae56e1bd'}}
_net11_consumer_transformed = transformed
_net11_consumer_profile = expected_profile
_net11_package_runtime_blob = dependency_runtime_blob
_net11_package_runtime_paths = require_dependency_runtime
_NET11_GUARD_TEST_PROJECT = 'Legacy.Maliev.ProcurementService.Tests/Legacy.Maliev.ProcurementService.Tests.csproj'


def transformed(root,name):
    previous=_net11_consumer_transformed(root,name)
    row=_net11_guard_successor.get(name)
    if row is None:return previous
    before=b'    require(blob(candidate, TEST_PROJECT) == manifest["joinTestProject"]["gitBlob"]\n'
    after=b'    require(blob(candidate, TEST_PROJECT) == dependency_runtime_blob(TEST_PROJECT, manifest["joinTestProject"]["gitBlob"])\n'
    need(blob_bytes(previous)==row['prior'] and previous.count(before)==1,'exact candidate guard hook preimage: '+name)
    current=previous.replace(before,after,1)
    need(blob_bytes(current)==row['current'],'exact candidate guard hook postimage: '+name)
    return current


def dependency_runtime_blob(path,previous):
    if path!=_NET11_GUARD_TEST_PROJECT:return _net11_package_runtime_blob(path,previous)
    before,after=_net11_consumer_map_successor[path]
    need(previous==before,'exact current candidate test project preimage')
    return after


def require_dependency_runtime(candidate,blob=None,git=None):
    existing=_net11_package_runtime_paths(candidate,blob,git)
    return existing | (set(_net11_consumer_map_successor)-{_NET11_GUARD_TEST_PROJECT})


def expected_profile(root):
    active=_net11_consumer_profile(root)
    active['schemaVersion']=4
    active['net11CandidateGuardSuccessor']={
        'previousProfileGitBlob':'a245895214ef9ecc4a583d4ba1fa0e8861180e9b',
        'candidateTestProject': dict(zip(('previousGitBlob','currentGitBlob'),_net11_consumer_map_successor[_NET11_GUARD_TEST_PROJECT])),
        'productionRosterAdditions': sorted(set(_net11_consumer_map_successor)-{_NET11_GUARD_TEST_PROJECT}),
        'candidateHookPostimages': [
            dict(path=name,previousGitBlob=row['prior'],currentGitBlob=row['current'])
            for name,row in sorted(_net11_guard_successor.items())
        ],
    }
    return active


need(CONTROL_SHA256=='366f0bc51dc3fcfc9c7141e0109ea4a40b0b7fbe9223a61a16c389fe5324673f',
     'Retain exact .NET 11 inventory control lineage')
CONTROL_SHA256='d50f6a61f2e9ab4aa7da855c898c26541afef8e95f4d948ba355fb5f15ef4ee9'

# Bind the current .NET 11 Auth workflow test without rewriting the reviewed
# artifact-transport history; the previous transport adapter remains immutable.
_net11_guard_transformed = transformed
_net11_guard_profile = expected_profile
_net11_auth_guard_hooks = {'scripts/prepare-header-ignored-fields-baseline.py': {'current': 'ca8d1b3783145e5aa98062f7efa76217fd35e006',
                                                       'previous': 'bded35ad91c628421417363e018fb66e3b48d7ad'},
 'scripts/prepare-metadata-identity-baseline.py': {'current': 'db8d333bea47bf08facebacdcec54a2c94c0ce2c',
                                                   'previous': '608076d65fcdc314a83c3082e4e81385203d2754'},
 'scripts/prepare-metadata-ignored-audits-baseline.py': {'current': '600c20d20a2d7153e6199a1cd7ccaf987569d56f',
                                                         'previous': '11054cae78c74e4d58e417b10348bd8f45212444'},
 'scripts/prepare-supplier-ignored-audits-baseline.py': {'current': '82d86e10c109f65ed01256f785b8d458fa60ede2',
                                                         'previous': '336f558657c732be6ebbfb90727c86aae3b7b2d5'}}
_NET11_AUTH_WORKFLOW_CURRENT = '89fe1cb1512f514319c6efc110ccd8fa693df369'  # gitleaks:allow - reviewed Git blob ID, not a credential


def transformed(root,name):
    previous=_net11_guard_transformed(root,name)
    row=_net11_auth_guard_hooks.get(name)
    if row is None:return previous
    before=b'from procurement_artifact_transport_consumer import current_workflow_binding\n'
    after=b'from procurement_dependency_consumer import current_workflow_binding\n'
    need(blob_bytes(previous)==row['previous'] and previous.count(before)==1,'exact current Auth transport hook preimage: '+name)
    current=previous.replace(before,after,1)
    need(blob_bytes(current)==row['current'],'exact current Auth transport hook postimage: '+name)
    return current


def current_workflow_binding(candidate,path,historical,blob,git):
    from procurement_artifact_transport_consumer import (WORKFLOW, PREVIOUS_BLOB,
        CURRENT_BLOB, reconstruct_predecessor)
    if path!=WORKFLOW:return historical
    need(historical==PREVIOUS_BLOB,'Historical Auth workflow-test binding must remain exact')
    prior=archived(candidate,path)
    need(blob_bytes(prior)==CURRENT_BLOB,'exact archived Auth artifact transport current source')
    reconstruct_predecessor(prior)
    actual=read(candidate,path)
    current=transformed(candidate,path)
    need(actual==current and blob_bytes(current)==_NET11_AUTH_WORKFLOW_CURRENT,'exact native Auth workflow source')
    need(blob(candidate,path)==_NET11_AUTH_WORKFLOW_CURRENT
         and git(candidate,'rev-parse','HEAD:'+path).decode().strip()==_NET11_AUTH_WORKFLOW_CURRENT,
         'Current Auth artifact transport working/HEAD identity differs')
    return _NET11_AUTH_WORKFLOW_CURRENT


def expected_profile(root):
    active=_net11_guard_profile(root)
    active['schemaVersion']=5
    active['net11AuthTransportSuccessor']={
        'previousProfileGitBlob':'83114857e4abc2055a273c2b4b2aa611db06dac7',
        'reviewedTransportGitBlob':'69dd38abb2b72f8b295ce1a160a68a47a2dbc89d',
        'currentWorkflowGitBlob':_NET11_AUTH_WORKFLOW_CURRENT,
        'candidateHookPostimages':[
            dict(path=name,previousGitBlob=row['previous'],currentGitBlob=row['current'])
            for name,row in sorted(_net11_auth_guard_hooks.items())],
    }
    return active


need(CONTROL_SHA256=='d50f6a61f2e9ab4aa7da855c898c26541afef8e95f4d948ba355fb5f15ef4ee9','Retain exact candidate guard controls')
CONTROL_SHA256='aa08bd92bb5daa8e92ecdb87c9a2a9fa764e1b26d12f50467897cca2a21ce714'

need(CONTROL_SHA256=='aa08bd92bb5daa8e92ecdb87c9a2a9fa764e1b26d12f50467897cca2a21ce714','Retain exact Auth transport control lineage')
CONTROL_SHA256='a9d540646c94cf7b469576faa0a0bc1d1d9fd310acf3cb10256a6624783a682f'

# Close the candidate-side compiled-test roster over the already archived native
# source extensions. The baseline fixtures, expected tests and recorded hashes stay frozen.
_net11_auth_guard_transformed = transformed
_net11_auth_guard_profile = expected_profile
_net11_compiled_guard_hooks = {'scripts/prepare-header-ignored-fields-baseline.py': {'current': '36fe2e78e8272cf8d1a51c47699ea3e3002e0417',
                                                       'previous': 'ca8d1b3783145e5aa98062f7efa76217fd35e006',
                                                       'set': 'expected_changes'},
 'scripts/prepare-metadata-identity-baseline.py': {'current': 'e3bd37d105a593c11484654657f65b05a5b39d2b',
                                                   'previous': 'db8d333bea47bf08facebacdcec54a2c94c0ce2c',
                                                   'set': 'allowed_tests'},
 'scripts/prepare-metadata-ignored-audits-baseline.py': {'current': '2d54a849d6d555c5ee8cf13661b3c1267318ab5c',
                                                         'previous': '600c20d20a2d7153e6199a1cd7ccaf987569d56f',
                                                         'set': 'expected_changes'},
 'scripts/prepare-supplier-ignored-audits-baseline.py': {'current': '201036fdb58172214555d9f6ccec770ccfa85ab7',
                                                         'previous': '82d86e10c109f65ed01256f785b8d458fa60ede2',
                                                         'set': 'expected_changes'}}
_net11_native_compiled_tests = {'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementAddressAndFileCreateLiteralSourceTests.cs': {'current': 'fb283359d37a54cfdea37f848f42ca78add21d84',
                                                                                                             'previous': '887aac7c745dd09b7617aa656683c66f0e1f2720'},
 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementChildLifecycleTests.cs': {'current': '804caf7515435710ca554606ff125b0c8b21f9b5',
                                                                                          'previous': 'f9b4e2b337d1e2dce1f94a9c68c18f22ab444456'}}


def transformed(root,name):
    previous=_net11_auth_guard_transformed(root,name)
    row=_net11_compiled_guard_hooks.get(name)
    if row is None:return previous
    before=f'    {row["set"]}.update(require_supplier_parent_audit_harnesses(candidate, blob, git))\n'.encode()
    add=f'    {row["set"]}.update(require_native_compiled_test_successors(candidate, blob, git))\n'.encode()
    import_before=b'from procurement_dependency_consumer import current_workflow_binding\n'
    import_after=b'from procurement_dependency_consumer import current_workflow_binding, require_native_compiled_test_successors\n'
    need(blob_bytes(previous)==row['previous'] and previous.count(before)==1
         and previous.count(import_before)==1,'exact compiled test successor hook preimage: '+name)
    current=previous.replace(before,before+add,1).replace(import_before,import_after,1)
    need(blob_bytes(current)==row['current'],'exact compiled test successor hook postimage: '+name)
    return current


def require_native_compiled_test_successors(candidate,blob,git):
    for name,row in _net11_native_compiled_tests.items():
        need(blob_bytes(archived(candidate,name))==row['previous'],'exact compiled test predecessor: '+name)
        current=transformed(candidate,name)
        need(read(candidate,name)==current and blob_bytes(current)==row['current']
             and blob(candidate,name)==row['current']
             and git(candidate,'rev-parse','HEAD:'+name).decode().strip()==row['current'],
             'exact native compiled test source and HEAD: '+name)
    # The UTF-16 transport fixture is identical to the historical version on the
    # frozen evidence bases except for the exact, archived test-client successor.
    name = _UTF16_URI_TEST
    need(blob_bytes(archived(candidate, name)) == _utf16_uri_archive['gitBlob'],
         'exact UTF-16 URI compiled test predecessor')
    current = transformed(candidate, name)
    need(read(candidate, name) == current and blob_bytes(current) == _UTF16_URI_POSTIMAGE
         and blob(candidate, name) == _UTF16_URI_POSTIMAGE
         and git(candidate, 'rev-parse', 'HEAD:' + name).decode().strip() == _UTF16_URI_POSTIMAGE,
         'exact UTF-16 URI native compiled test source and HEAD')
    return set(_net11_native_compiled_tests) | {name}


def expected_profile(root):
    active=_net11_auth_guard_profile(root)
    active['schemaVersion']=6
    active['net11CompiledTestsSuccessor']={
        'previousProfileGitBlob':'533af4eb15948c65724f467255eab1bd187c8811',
        'compiledTests':[dict(path=name,previousGitBlob=row['previous'],currentGitBlob=row['current'])
                         for name,row in sorted(_net11_native_compiled_tests.items())],
        'candidateHookPostimages':[
            dict(path=name,previousGitBlob=row['previous'],currentGitBlob=row['current'])
            for name,row in sorted(_net11_compiled_guard_hooks.items())],
    }
    return active

need(CONTROL_SHA256=='a9d540646c94cf7b469576faa0a0bc1d1d9fd310acf3cb10256a6624783a682f','Retain exact reviewed native control lineage')
CONTROL_SHA256='1d71d2772cc6f1f94b5a5c550a77a5940aea3eecb2ef25e324352a269379e9cf'

# GHSA-ffhp-5cmr-mj35: a candidate-only one-reference servicing update. The
# immutable archived project and historical RED evidence remain unchanged.
_mvc_native_transformed = transformed
_mvc_native_profile = expected_profile
_MVC_SECURITY_PROJECT = 'Legacy.Maliev.ProcurementService.Api/Legacy.Maliev.ProcurementService.Api.csproj'
_MVC_SECURITY_BEFORE = '5356feca83f183e1d50f51ced7d6e1c6bac4ca80'
_MVC_SECURITY_AFTER = '3c478220281a3916a1a68b4b24dd49c72b033b74'
need(DEPENDENCIES[_MVC_SECURITY_PROJECT]['after']==_MVC_SECURITY_BEFORE,'exact .NET 11 MVC servicing predecessor')
DEPENDENCIES[_MVC_SECURITY_PROJECT] = {'before':DEPENDENCIES[_MVC_SECURITY_PROJECT]['before'],
                                       'after':_MVC_SECURITY_AFTER}


def transformed(root,name):
    previous=_mvc_native_transformed(root,name)
    if name!=_MVC_SECURITY_PROJECT:return previous
    before=b'    <PackageReference Include="Microsoft.AspNetCore.Mvc.NewtonsoftJson" Version="10.0.12" />\n'
    after=b'    <PackageReference Include="Microsoft.AspNetCore.Mvc.NewtonsoftJson" Version="10.0.16" />\n'
    need(blob_bytes(previous)==_MVC_SECURITY_BEFORE and previous.count(before)==1,'exact MVC servicing preimage')
    current=previous.replace(before,after,1)
    need(blob_bytes(current)==_MVC_SECURITY_AFTER,'exact MVC servicing postimage')
    return current


def expected_profile(root):
    active=_mvc_native_profile(root)
    active['schemaVersion']=7
    active['mvcSecuritySuccessor']=dict(advisory='GHSA-ffhp-5cmr-mj35',previousProfileGitBlob='afc145103b32afa434215e836ab05a5f146fabf4',
        path=_MVC_SECURITY_PROJECT,previousGitBlob=_MVC_SECURITY_BEFORE,currentGitBlob=_MVC_SECURITY_AFTER)
    return active


need(CONTROL_SHA256=='1d71d2772cc6f1f94b5a5c550a77a5940aea3eecb2ef25e324352a269379e9cf','Retain exact native source guard control lineage')
CONTROL_SHA256='046cb600c04a8529e92f12835c1c91a5b97fb70cb36235464b3e1de0369b73e6'

import re

# Versioned live restore provider for the six sequential source-proof lanes.
# Archived workflow source, baseline commits and Auth/pagination ledgers stay frozen.
_LIVE_PROVIDER_PARENT = 'ecb05cbbd68717e415f69df2ac488c1d323b1da3'
_LIVE_PROVIDER_COMMIT = '2ae77236d9c61dbe25b77693e5fd46e9c1867b65'
_LIVE_PROVIDER_TREE = '7ce41c19b3d28641d0957f9190fa3e6d97a77c92'
_LIVE_PROVIDER_PROJECT = 'src/Legacy.Maliev.ServiceDefaults/Legacy.Maliev.ServiceDefaults.csproj'
_LIVE_PROVIDER_BEFORE = '266d6463cc88d7c58177de3df280e3c4f91fa09e'
_LIVE_PROVIDER_AFTER = '2e1b249901553afc97cea15790bd090323faae90'
_live_provider_archives = {'.github/workflows/procurement-file-metadata-binding.yml': {'archive': 'scripts/dependency-predecessors/live-provider-file-metadata.bin',
                                                             'bytes': 5370,
                                                             'gitBlob': 'a69ec42ad7ca662ed8cbe47b10109ddb30b87ca3',
                                                             'sha256': '4bd915baad206cfce16b7ac43e7dadb815bc5f6b89ed61421a4f4b068595f2f0'},
 '.github/workflows/procurement-header-ignored-fields.yml': {'archive': 'scripts/dependency-predecessors/live-provider-header-ignored-fields.bin',
                                                             'bytes': 6482,
                                                             'gitBlob': '4bfecc0451accbf0a32e0b1a376a200a23dc90f5',
                                                             'sha256': '2a5a1d6d8c9ccb57c5adcc7083b2be34127a49e7588ed0cc7c2fad19c86c05db'},
 '.github/workflows/procurement-metadata-identity.yml': {'archive': 'scripts/dependency-predecessors/live-provider-metadata-identity.bin',
                                                         'bytes': 6386,
                                                         'gitBlob': 'def71e595a946d1ff7a7fe74fcc0ba640916872f',
                                                         'sha256': '153d8b1b9491536ec4aa377c741c1efb42e1d7a381cbeaa42e8b0ee12762df2d'},
 '.github/workflows/procurement-metadata-ignored-audits.yml': {'archive': 'scripts/dependency-predecessors/live-provider-metadata-ignored-audits.bin',
                                                               'bytes': 6559,
                                                               'gitBlob': '2a5864e3f15f97ffd6b8eb5335dda36cc575780e',
                                                               'sha256': 'f143836d95615d378e28c2c0e5ba58f5c976ddbbbe4f2e9026a30aa7b35a840c'},
 '.github/workflows/procurement-supplier-identity.yml': {'archive': 'scripts/dependency-predecessors/live-provider-supplier-identity.bin',
                                                         'bytes': 6468,
                                                         'gitBlob': 'b85d9a641345b69e0e2cb2f006b80511ed6b45cc',
                                                         'sha256': '5761be7389a4eb085c84ae2eb9597c167c430c57106a919e733777765160aaa3'},
 '.github/workflows/procurement-supplier-ignored-audits.yml': {'archive': 'scripts/dependency-predecessors/live-provider-supplier-ignored-audits.bin',
                                                               'bytes': 6575,
                                                               'gitBlob': '2a274d3e9c0272a76cdf5516e034a5b314ff2223',
                                                               'sha256': 'db4acafd90548d1c8f0a11dd14e9e8f0375a799a0b3f8c6976e98372c05f9ffa'}}
_live_provider_workflows = {'.github/workflows/procurement-file-metadata-binding.yml': 'cddc6c261fa23f253c0d60eb931a7bfea1eadbdf',
 '.github/workflows/procurement-header-ignored-fields.yml': '7babb24e425c771d0049fb66cfa20c66a6ab2154',
 '.github/workflows/procurement-metadata-identity.yml': '56ec2415ce00eb2686e7093f253a8dc12d4ee360',
 '.github/workflows/procurement-metadata-ignored-audits.yml': '0a8a94bc61d790604539bcca54a25b0f4a81e7a3',
 '.github/workflows/procurement-supplier-identity.yml': '04328bb709422320b28607601af0f45d8e9c6b7f',
 '.github/workflows/procurement-supplier-ignored-audits.yml': '4f4d24977359f76c3be22eeb4c41e13a6f5bfad4'}
_live_provider_hooks = {'scripts/prepare-file-metadata-baseline.py': {'current': 'be8dfbfc00ec0d97455e1fa0fde55bc6ece11ce0',
                                               'previous': '50b4c38282e8450a2f3f63754ce576557363589d'},
 'scripts/prepare-header-ignored-fields-baseline.py': {'current': '0bcc8b9ff1c8e0ca3bc6eeb84d06e9d8dc59372a',
                                                       'previous': '36fe2e78e8272cf8d1a51c47699ea3e3002e0417'},
 'scripts/prepare-metadata-identity-baseline.py': {'current': '98b48b359e6889673cf3685eb179267fcce6b7aa',
                                                   'previous': 'e3bd37d105a593c11484654657f65b05a5b39d2b'},
 'scripts/prepare-metadata-ignored-audits-baseline.py': {'current': '356bc35838c02f53ff1f724e9af9f4627936f861',
                                                         'previous': '2d54a849d6d555c5ee8cf13661b3c1267318ab5c'},
 'scripts/prepare-supplier-identity-baseline.py': {'current': 'd28b170f4adf462c00c28018f5ab9bf1d512581a',
                                                   'previous': '4cb2850ffc64894cae9b72795dfa740ed14295f1'},
 'scripts/prepare-supplier-ignored-audits-baseline.py': {'current': '6d9ea2bfeca8c9c3a9df50d4ec4a4c8a39ecc3b9',
                                                         'previous': '201036fdb58172214555d9f6ccec770ccfa85ab7'}}
before_ref = b'          ref: ecb05cbbd68717e415f69df2ac488c1d323b1da3\n          path: .dependencies/Legacy.Maliev.ServiceDefaults\n'
after_ref = b'          ref: 2ae77236d9c61dbe25b77693e5fd46e9c1867b65\n          fetch-depth: 2\n          path: .dependencies/Legacy.Maliev.ServiceDefaults\n'
need(set(_live_provider_archives)==set(_live_provider_workflows)
     and not set(_live_provider_archives).intersection(set(ARCHIVES)|set(TRANSFORMS)),
     'exact nonoverlapping live provider workflow roster')
for _workflow in _live_provider_workflows:
    _record=_live_provider_archives[_workflow]
    need(all(_record[k]==ORIGINAL[_workflow][k] for k in ('bytes','sha256','gitBlob')),
         'exact live provider predecessor archived: '+_workflow)
    # The original transform engine consumes an exact checked line replacement.
    # Read the sealed archived checkout to locate the unique line, then require its
    # preimage and final content address independently below.
ARCHIVES.update(_live_provider_archives)
TRANSFORMS.update({name:[] for name in _live_provider_workflows})
_previous_live_provider_transform = transformed
_previous_live_provider_profile = expected_profile


def transformed(root,name):
    previous=_previous_live_provider_transform(root,name)
    if name in _live_provider_workflows:
        need(previous.count(before_ref)==1,'exact live provider workflow preimage: '+name)
        current=previous.replace(before_ref,after_ref,1)
        need(blob_bytes(current)==_live_provider_workflows[name],'exact live provider workflow postimage: '+name)
        return current
    row=_live_provider_hooks.get(name)
    if row is None:return previous
    point=b'    candidate = pathlib.Path(__file__).resolve().parents[1]\n    authenticate_dependency(candidate, git)\n'
    found=re.search(rb'^    (?:target_proof|path) = output / \("source-binding-after.json"',previous,re.MULTILINE)
    need(blob_bytes(previous)==row['previous'] and previous.count(point)==1 and found is not None,
         'exact live provider hook preimage: '+name)
    old_check=f'        "Legacy.Maliev.ServiceDefaults": "{_LIVE_PROVIDER_PARENT}",\n'.encode()
    current=previous.replace(point,point+b'    live_provider = require_live_restore_provider(candidate, git)\n',1)
    current=current.replace(found.group(),b'    proof["liveRestoreProvider"] = live_provider\n'+found.group(),1)
    current=current.replace(old_check,b'',1)
    current=b'from procurement_dependency_consumer import require_live_restore_provider\n'+current
    need(blob_bytes(current)==row['current'],'exact live provider hook postimage: '+name)
    return current


def require_live_restore_provider(root,git=None):
    query=git or metadata_git
    candidate=Path(root).resolve()
    provider=candidate/'.dependencies'/'Legacy.Maliev.ServiceDefaults'
    need(provider.is_dir() and provider.resolve()==provider
         and not provider.is_symlink() and not (hasattr(provider,'is_junction') and provider.is_junction()),
         'provider checkout must be inside the authenticated workspace')
    need(query(provider,'rev-parse','HEAD','HEAD^','HEAD^{tree}').decode().splitlines()
         == [_LIVE_PROVIDER_COMMIT,_LIVE_PROVIDER_PARENT,_LIVE_PROVIDER_TREE],
         'live provider commit, exact parent and tree')
    need(not query(provider,'status','--porcelain','--untracked-files=all'),'clean live provider checkout')
    need(query(provider,'diff','--name-status','HEAD^','HEAD','--').decode().splitlines()
         == ['M\t'+_LIVE_PROVIDER_PROJECT],'sole live provider project path changed')
    need(query(provider,'rev-parse','HEAD^:'+_LIVE_PROVIDER_PROJECT,'HEAD:'+_LIVE_PROVIDER_PROJECT).decode().splitlines()
         == [_LIVE_PROVIDER_BEFORE,_LIVE_PROVIDER_AFTER],'exact live provider project Git identities')
    previous=query(provider,'show','HEAD^:'+_LIVE_PROVIDER_PROJECT)
    current=read(provider,_LIVE_PROVIDER_PROJECT)
    anchor=b'    <PackageReference Include="System.IdentityModel.Tokens.Jwt" Version="8.23.0" />\n'
    addition=b'    <PackageReference Include="Microsoft.Bcl.Cryptography" Version="10.0.16" />\n'
    need(blob_bytes(previous)==_LIVE_PROVIDER_BEFORE and previous.count(anchor)==1
         and current==previous.replace(anchor,anchor+addition,1)
         and blob_bytes(current)==_LIVE_PROVIDER_AFTER,'only the exact patched Bcl reference is added')
    return dict(commit=_LIVE_PROVIDER_COMMIT,parent=_LIVE_PROVIDER_PARENT,tree=_LIVE_PROVIDER_TREE,
                projectGitBlob=_LIVE_PROVIDER_AFTER,advisory='GHSA-jhxf-6qff-p2jg')


def expected_profile(root):
    active=_previous_live_provider_profile(root)
    active['schemaVersion']=8
    active['liveRestoreProviderSuccessor']=dict(previousProfileGitBlob='93e0e56ec2267b2b0a9c0b6968af2cb7b9ae6f58',
        advisory='GHSA-jhxf-6qff-p2jg',providerCommit=_LIVE_PROVIDER_COMMIT,
        providerParent=_LIVE_PROVIDER_PARENT,providerTree=_LIVE_PROVIDER_TREE,
        liveWorkflowPostimages=[dict(path=name,currentGitBlob=value) for name,value in sorted(_live_provider_workflows.items())],
        candidateHookPostimages=[dict(path=name,previousGitBlob=row['previous'],currentGitBlob=row['current'])
            for name,row in sorted(_live_provider_hooks.items())])
    return active


need(CONTROL_SHA256=='046cb600c04a8529e92f12835c1c91a5b97fb70cb36235464b3e1de0369b73e6','Retain exact MVC servicing control lineage')
CONTROL_SHA256='8fe37c2fd25b4c7ab8ec250bac2975fe583d0fdce6c0bca2780dc324b9d206d6'

need(CONTROL_SHA256=='8fe37c2fd25b4c7ab8ec250bac2975fe583d0fdce6c0bca2780dc324b9d206d6','Retain exact provider-source controls')
CONTROL_SHA256='008f3cd1bdd7e99b8184b84269f72bc3035fffb22eb7408b8b4b7fb401757f80'

# Hosted dual-SDK servicing is independent of tested bytes and provider lineage.
# Select isolated .NET 10 before historical build/observation and isolated .NET
# 11 after the immutable RED witness but before candidate admission and execution.
_dual_sdk_live_transformed = transformed
_dual_sdk_live_profile = expected_profile
_dual_sdk_workflows = {'.github/workflows/procurement-file-metadata-binding.yml': {'candidateAnchor': '      - name: Build reviewed '
                                                                                'candidate before execution\n',
                                                             'current': 'c3147c9c8814c2ca16001653ab9ccb8b9ed31451',
                                                             'prior': 'cddc6c261fa23f253c0d60eb931a7bfea1eadbdf'},
 '.github/workflows/procurement-header-ignored-fields.yml': {'candidateAnchor': '      - name: Require candidate build '
                                                                                'resource admission\n',
                                                             'current': '1b18db1f18270720ab5b6c2d4867d275dcd38fdc',
                                                             'prior': '7babb24e425c771d0049fb66cfa20c66a6ab2154'},
 '.github/workflows/procurement-metadata-identity.yml': {'candidateAnchor': '      - name: Require candidate build '
                                                                            'resource admission\n',
                                                         'current': 'f8da8fcf24898609599bf0a2904d9841eb47acb2',
                                                         'prior': '56ec2415ce00eb2686e7093f253a8dc12d4ee360'},
 '.github/workflows/procurement-metadata-ignored-audits.yml': {'candidateAnchor': '      - name: Require candidate '
                                                                                  'build resource admission\n',
                                                               'current': 'adb2ca9e4cce427aed5c92dc4fd2dbd6e5729522',
                                                               'prior': '0a8a94bc61d790604539bcca54a25b0f4a81e7a3'},
 '.github/workflows/procurement-supplier-identity.yml': {'candidateAnchor': '      - name: Build reviewed candidate '
                                                                            'before execution\n',
                                                         'current': '68ec1e3751d454d13f6b0ed6edbb95fdd454b94a',
                                                         'prior': '04328bb709422320b28607601af0f45d8e9c6b7f'},
 '.github/workflows/procurement-supplier-ignored-audits.yml': {'candidateAnchor': '      - name: Require candidate '
                                                                                  'build resource admission\n',
                                                               'current': '786609c62984f8824d0afe13fccd88f448c6b01a',
                                                               'prior': '4f4d24977359f76c3be22eeb4c41e13a6f5bfad4'}}
_DUAL_SDK_BEFORE = b'        with:\n          dotnet-version: 10.0.x\n'
_DUAL_SDK_HISTORICAL = b'        env:\n          DOTNET_INSTALL_DIR: ${{ runner.temp }}/procurement-dotnet10\n        with:\n          dotnet-version: \'10.0.405\'\n      - name: Verify active historical SDK and security-serviced runtime\n        run: |\n          test "$(command -v dotnet)" = "$RUNNER_TEMP/procurement-dotnet10/dotnet"\n          test "$(dotnet --version)" = "10.0.405"\n          dotnet --list-runtimes | grep -F \'Microsoft.NETCore.App 10.0.16 \'\n          dotnet --list-runtimes | grep -F \'Microsoft.AspNetCore.App 10.0.16 \'\n'
_DUAL_SDK_CANDIDATE = b'      - name: Set up isolated candidate SDK\n        uses: actions/setup-dotnet@a98b56852c35b8e3190ac28c8c2271da59106c68\n        env:\n          DOTNET_INSTALL_DIR: ${{ runner.temp }}/procurement-dotnet11\n        with:\n          dotnet-version: \'11.0.101\'\n      - name: Verify active candidate SDK and security-serviced runtime\n        run: |\n          test "$(command -v dotnet)" = "$RUNNER_TEMP/procurement-dotnet11/dotnet"\n          test "$(dotnet --version)" = "11.0.101"\n          dotnet --list-runtimes | grep -F \'Microsoft.NETCore.App 11.0.1 \'\n          dotnet --list-runtimes | grep -F \'Microsoft.AspNetCore.App 11.0.1 \'\n'


def transformed(root,name):
    previous=_dual_sdk_live_transformed(root,name)
    row=_dual_sdk_workflows.get(name)
    if row is None:return previous
    anchor=row['candidateAnchor'].encode()
    need(blob_bytes(previous)==row['prior'] and previous.count(_DUAL_SDK_BEFORE)==1 and previous.count(anchor)==1,
         'exact dual SDK prior workflow and phase bindings: '+name)
    current=previous.replace(_DUAL_SDK_BEFORE,_DUAL_SDK_HISTORICAL,1).replace(anchor,_DUAL_SDK_CANDIDATE+anchor,1)
    need(blob_bytes(current)==row['current'],'exact dual SDK workflow postimage: '+name)
    return current


def expected_profile(root):
    active=_dual_sdk_live_profile(root)
    active['schemaVersion']=9
    active['dualSdkSuccessor']=dict(previousProfileGitBlob='a3c86ba04d9e530f07316085268ab364aaeadc69',
        historicalSdk='10.0.405',historicalRuntime='10.0.16',candidateSdk='11.0.101',candidateRuntime='11.0.1',
        liveWorkflowPostimages=[dict(path=name,previousGitBlob=row['prior'],currentGitBlob=row['current'])
            for name,row in sorted(_dual_sdk_workflows.items())])
    return active


need(CONTROL_SHA256=='008f3cd1bdd7e99b8184b84269f72bc3035fffb22eb7408b8b4b7fb401757f80','Retain exact provider admission controls')
CONTROL_SHA256='f35f591edfaefb133fa7feea3a01e394e81f4b325d40c6c31075ab9d2980acae'

# Central validation only; the actual Auth workflow and stored test fixtures
# retain historical producer pins. The native central guard, its two version
# checks and the C# contract successor are exact and independently archived.
_CENTRAL_WORKFLOW = '.github/workflows/_build-and-test.yml'
_CENTRAL_CONTRACT = 'Legacy.Maliev.ProcurementService.Tests/Workflows/WorkflowContractTests.cs'
_CENTRAL_CONTRACT_CURRENT = 'ec4d915d64b461abc74fae3c77c77e9f5fb015b8'
_central_workflow_successor = {'.github/workflows/_build-and-test.yml': {'current': '5043f355426b6e71b501141e0e5cccfde954e850',
                                           'edits': [(b'          ref: ecb05cbbd68717e415f69df2ac488c1d323b1da3\n          pa'
                                                      b'th: .dependencies/Legacy.Maliev.ServiceDefaults\n',
                                                      b'          ref: 2ae77236d9c61dbe25b77693e5fd46e9c1867b65\n          fe'
                                                      b'tch-depth: 2\n          path: .dependencies/Legacy.Maliev.ServiceDefa'
                                                      b'ults\n',
                                                      1),
                                                     (b'dotnet-version: 11.0.x\n', b'dotnet-version: 11.0.101\n', 2),
                                                     (b'      - name: Build before mandatory focused workflow checks\n       '
                                                      b' timeout-minutes: 5\n        run: |\n',
                                                      b'      - name: Build before mandatory focused workflow checks\n       '
                                                      b' timeout-minutes: 5\n        run: |\n          test "$(dotnet --versio'
                                                      b'n)" = "11.0.101"\n          dotnet --list-runtimes | grep -F \'Microso'
                                                      b"ft.NETCore.App 11.0.1 '\n          dotnet --list-runtimes | grep -F '"
                                                      b"Microsoft.AspNetCore.App 11.0.1 '\n          python3 -B scripts/procu"
                                                      b'rement_dependency_consumer.py --require-live-restore-provider\n',
                                                      1)],
                                           'prior': 'ff18dec3c9e8d2e9c59c6f706c020f086b4d9e7c'},
 'Legacy.Maliev.ProcurementService.Tests/Workflows/WorkflowContractTests.cs': {'current': 'ec4d915d64b461abc74fae3c77c77e9f5fb015b8',
                                                                               'edits': [(b'            "ref: ecb05cbbd68717'
                                                                                          b'e415f69df2ac488c1d323b1da3",\n   '
                                                                                          b'         "ref: main # ecb05cbbd6'
                                                                                          b'8717e415f69df2ac488c1d323b1da3")'
                                                                                          b';\n',
                                                                                          b'            "ref: 2ae77236d9c61d'
                                                                                          b'be25b77693e5fd46e9c1867b65",\n   '
                                                                                          b'         "ref: main # 2ae77236d9'
                                                                                          b'c61dbe25b77693e5fd46e9c1867b65")'
                                                                                          b';\n',
                                                                                          1),
                                                                                         (b'        ValidateStep(\n          '
                                                                                          b'  steps.Children[1],\n           '
                                                                                          b' CheckoutAction,\n            new'
                                                                                          b' Dictionary<string, string>(Stri'
                                                                                          b'ngComparer.Ordinal)\n            '
                                                                                          b'{\n                ["repository"]'
                                                                                          b' = "MALIEV-Co-Ltd/Legacy.Maliev.'
                                                                                          b'ServiceDefaults",\n              '
                                                                                          b'  ["ref"] = "ecb05cbbd68717e415f'
                                                                                          b'69df2ac488c1d323b1da3",\n        '
                                                                                          b'        ["path"] = ".dependencie'
                                                                                          b's/Legacy.Maliev.ServiceDefaults"'
                                                                                          b',\n                ["persist-cred'
                                                                                          b'entials"] = "false",\n           '
                                                                                          b' });\n',
                                                                                          b'        var defaultsInputs = new'
                                                                                          b' Dictionary<string, string>(Stri'
                                                                                          b'ngComparer.Ordinal)\n        {\n  '
                                                                                          b'          ["repository"] = "MALI'
                                                                                          b'EV-Co-Ltd/Legacy.Maliev.ServiceD'
                                                                                          b'efaults",\n            ["ref"] = '
                                                                                          b'historicalFixture ? "ecb05cbbd68'
                                                                                          b'717e415f69df2ac488c1d323b1da3" :'
                                                                                          b' "2ae77236d9c61dbe25b77693e5fd46'
                                                                                          b'e9c1867b65",\n            ["path"'
                                                                                          b'] = ".dependencies/Legacy.Maliev'
                                                                                          b'.ServiceDefaults",\n            ['
                                                                                          b'"persist-credentials"] = "false"'
                                                                                          b',\n        };\n        if (!histor'
                                                                                          b'icalFixture)\n            default'
                                                                                          b'sInputs.Add("fetch-depth", "2");'
                                                                                          b'\n        ValidateStep(steps.Chil'
                                                                                          b'dren[1], CheckoutAction, default'
                                                                                          b'sInputs);\n',
                                                                                          1),
                                                                                         (b'"11.0.x"', b'"11.0.101"', 2),
                                                                                         (b'        RequireCommands(build, "'
                                                                                          b'export GITHUB_ACTIONS=false\\n"\n',
                                                                                          b'        RequireCommands(build, "'
                                                                                          b'test \\"$(dotnet --version)\\" = \\'
                                                                                          b'"11.0.101\\"\\n"\n            + "do'
                                                                                          b"tnet --list-runtimes | grep -F '"
                                                                                          b"Microsoft.NETCore.App 11.0.1 '\\n"
                                                                                          b'"\n            + "dotnet --list-r'
                                                                                          b"untimes | grep -F 'Microsoft.Asp"
                                                                                          b'NetCore.App 11.0.1 \'\\n"\n        '
                                                                                          b'    + "python3 -B scripts/procur'
                                                                                          b'ement_dependency_consumer.py --r'
                                                                                          b'equire-live-restore-provider\\n"\n'
                                                                                          b'            + "export GITHUB_ACT'
                                                                                          b'IONS=false\\n"\n',
                                                                                          1)],
                                                                               'prior': '89fe1cb1512f514319c6efc110ccd8fa693df369'}}
_central_previous_transform = transformed
_central_previous_profile = expected_profile


def transformed(root,name):
    previous=_central_previous_transform(root,name)
    row=_central_workflow_successor.get(name)
    if row is None:return previous
    need(blob_bytes(previous)==row['prior'],'exact central validation workflow predecessor: '+name)
    current=previous
    for before,after,count in row['edits']:
        need(current.count(before)==count,'exact central validation transform preimage: '+name)
        current=current.replace(before,after,count)
    need(blob_bytes(current)==row['current'],'exact central validation transform postimage: '+name)
    return current


def current_workflow_binding(candidate,path,historical,blob,git):
    from procurement_artifact_transport_consumer import (WORKFLOW, PREVIOUS_BLOB,
        CURRENT_BLOB, reconstruct_predecessor)
    if path!=WORKFLOW:return historical
    need(historical==PREVIOUS_BLOB,'Historical Auth workflow-test binding must remain exact')
    old=archived(candidate,path)
    need(blob_bytes(old)==CURRENT_BLOB,'exact archived Auth artifact transport current source')
    reconstruct_predecessor(old)
    need(blob_bytes(_central_previous_transform(candidate,path))==_NET11_AUTH_WORKFLOW_CURRENT,
         'exact reviewed pre-central native workflow source')
    before=read(candidate,path)
    expected=transformed(candidate,path)
    need(blob_bytes(_previous_setup(path, expected)) == _AUDITED_WORKFLOW_CONTRACT_GIT_BLOB_POSTIMAGE,
         'exact prior audited Auth workflow source')
    digest = _SETUP_PAIRS[path][1]
    need(before==expected and blob_bytes(expected)==digest,'exact native Auth workflow source')
    need(blob(candidate,path)==digest
         and git(candidate,'rev-parse','HEAD:'+path).decode().strip()==digest,
         'Current Auth artifact transport working/HEAD identity differs')
    return digest


def expected_profile(root):
    active=_central_previous_profile(root)
    active['schemaVersion']=10
    active['centralWorkflowSuccessor']=dict(previousProfileGitBlob='7266a73b6ef748eafd97f5836bff08be70ce45af',
        candidateSdk='11.0.101',candidateRuntime='11.0.1',providerCommit=_LIVE_PROVIDER_COMMIT,
        scopedPostimages=[dict(path=name,previousGitBlob=row['prior'],currentGitBlob=row['current'])
                          for name,row in sorted(_central_workflow_successor.items())])
    return active


need(CONTROL_SHA256=='f35f591edfaefb133fa7feea3a01e394e81f4b325d40c6c31075ab9d2980acae','Retain exact dual SDK control lineage')
CONTROL_SHA256='964365804091c70207940d46859c16b1460a46a977f512781de5261b3b8fc0a4'



# Pair the native test project's direct MVC package with the already verified API
# servicing pin. Retain the original Tests archive and use the exact source and
# restore maps; this never changes a frozen RED project or grants runtime scope.
_TEST_MVC_PREDECESSOR='e6a61a84f1d8b44d71915700cc2e0c57364d5fae'
_TEST_MVC_CURRENT='9a12b2553d633aef669b85dd3694a5d4aea0eaa8'
_test_mvc_previous_transform=transformed
_test_mvc_previous_profile=expected_profile
_test_mvc_original,_test_mvc_native=_net11_consumer_map_successor[_NET11_GUARD_TEST_PROJECT]
need(_test_mvc_native==_TEST_MVC_PREDECESSOR,'exact current native Tests servicing predecessor')
_net11_consumer_map_successor[_NET11_GUARD_TEST_PROJECT]=(_test_mvc_original,_TEST_MVC_CURRENT)


def transformed(root,name):
    previous=_test_mvc_previous_transform(root,name)
    if name!=_NET11_GUARD_TEST_PROJECT:return previous
    before=b'    <PackageReference Include="Microsoft.AspNetCore.Mvc.NewtonsoftJson" Version="10.0.12" />\n'
    after=b'    <PackageReference Include="Microsoft.AspNetCore.Mvc.NewtonsoftJson" Version="10.0.16" />\n'
    need(blob_bytes(previous)==_TEST_MVC_PREDECESSOR and previous.count(before)==1,'exact Tests MVC servicing preimage')
    current=previous.replace(before,after,1)
    need(blob_bytes(current)==_TEST_MVC_CURRENT,'exact Tests MVC servicing postimage')
    return current


def expected_profile(root):
    active=_test_mvc_previous_profile(root)
    active['schemaVersion']=11
    active['testMvcSecuritySuccessor']=dict(previousProfileGitBlob='66cf70e2b206053e39d2a634349f5d84f69387a9',
        advisory='GHSA-ffhp-5cmr-mj35',path=_NET11_GUARD_TEST_PROJECT,
        previousGitBlob=_TEST_MVC_PREDECESSOR,currentGitBlob=_TEST_MVC_CURRENT)
    return active


need(CONTROL_SHA256=='964365804091c70207940d46859c16b1460a46a977f512781de5261b3b8fc0a4','Retain exact R7 central controls')
CONTROL_SHA256='68f8af77fc01030f87b0943cb4d5a5775fbb2ce73618a1f0310d4697c7eac67f'



# Legacy inverse controls use their exact archived transport-era workflow bytes.
# The distinct native adapter, its proof, and the historic inverse stay unchanged.
_FROZEN_TRANSPORT_TEST='scripts/test_procurement_artifact_transport_consumer.py'
_FROZEN_TRANSPORT_TEST_CURRENT='128db1fb1311a5d76fac62a8f2ea38be755081e7'
_frozen_transport_archive={'archive': 'scripts/dependency-predecessors/frozen-artifact-transport-test.bin',
 'bytes': 4233,
 'gitBlob': 'f31d246ebe95b6ef82035c3b479068a0188ba0bb',
 'sha256': '58f7d1b5d144ed760947da987bf6cb84a5e05861c7bd1eb417d4b225231be9dc'}
_frozen_transport_edits=[(b'import procurement_artifact_transport_consumer as transport\n',
  b'import procurement_artifact_transport_consumer as transport\nimport procurement_dependency_consumer as dependency'
  b'\n'),
 (b'        self.source = (Path(__file__).resolve().parents[1] / transport.WORKFLOW).read_bytes()\n',
  b'        # This suite proves the old transport-only inverse, not the active native workflow adapter.\n        self'
  b'.source = dependency.archived(Path(__file__).resolve().parents[1], transport.WORKFLOW)\n        self.assertEqual('
  b'transport.git_blob(self.source), transport.CURRENT_BLOB)\n')]
need(_FROZEN_TRANSPORT_TEST not in (set(TRANSFORMS)|set(ARCHIVES))
     and all(_frozen_transport_archive[k]==ORIGINAL[_FROZEN_TRANSPORT_TEST][k]
             for k in ('bytes','sha256','gitBlob')),'exact legacy transport test archive')
ARCHIVES[_FROZEN_TRANSPORT_TEST]=_frozen_transport_archive
TRANSFORMS[_FROZEN_TRANSPORT_TEST]=[]
_frozen_transport_previous_transform=transformed
_frozen_transport_previous_profile=expected_profile


def transformed(root,name):
    previous=_frozen_transport_previous_transform(root,name)
    if name!=_FROZEN_TRANSPORT_TEST:return previous
    need(blob_bytes(previous)==ORIGINAL[name]['gitBlob'],'exact legacy artifact transport tests before fixture swap')
    current=previous
    for before,after in _frozen_transport_edits:
        need(current.count(before)==1,'exact legacy artifact transport fixture edit')
        current=current.replace(before,after,1)
    need(blob_bytes(current)==_FROZEN_TRANSPORT_TEST_CURRENT,'exact legacy transport fixture successor')
    return current


def expected_profile(root):
    active=_frozen_transport_previous_profile(root)
    active['schemaVersion']=12
    active['frozenArtifactTransportFixtureSuccessor']=dict(previousProfileGitBlob='c3397c4482b682ca944fb9a5dc6523d79eaa8f31',
        path=_FROZEN_TRANSPORT_TEST,previousGitBlob=ORIGINAL[_FROZEN_TRANSPORT_TEST]['gitBlob'],
        currentGitBlob=_FROZEN_TRANSPORT_TEST_CURRENT,verifiedTransportGitBlob='69dd38abb2b72f8b295ce1a160a68a47a2dbc89d')
    return active


need(CONTROL_SHA256=='68f8af77fc01030f87b0943cb4d5a5775fbb2ce73618a1f0310d4697c7eac67f','Retain exact test MVC controls')
CONTROL_SHA256='e4e402b2d00b444e2a093bcc215db54d6603695ae8992bae619c58cd98a52e82'



# Hosted native SDK 11.0.101 / runtime 11.0.1 independently witnessed the same
# nine RED identities and outcomes. Its type-level diagnostic explicitly targets
# System.String, while the original exact archived DTO-level evidence stays intact.
_NATIVE_RED_VERIFY_PATH='scripts/verify-po-header-hosted-red.py'
_NATIVE_RED_VERIFY_PREVIOUS='09bd9ff15acb1332c1986512643a8d5a16f0cedb'
_NATIVE_RED_VERIFY_CURRENT='3fbda7b9315f54e7a5c6e5b7b4208bd5d8abb6d6'
_native_red_edits=[(b'def binder_failure(message, stack, category, expected_failure):\n',
  b'NATIVE_RED_SDK = "11.0.101"\nNATIVE_RED_RUNTIME = "11.0.1"\nNATIVE_RED_WORKSPACE = Path("/home/runner/work/Legacy.'
  b'Maliev.ProcurementService/Legacy.Maliev.ProcurementService")\nNATIVE_RED_ASSEMBLY = NATIVE_RED_WORKSPACE.as_posix'
  b'() + "/Legacy.Maliev.ProcurementService.Tests/bin/Release/net11.0/Legacy.Maliev.ProcurementService.Tests.dll"\nNA'
  b'TIVE_RED_ADAPTER = "executor://xunit/VsTestRunner3/netcore/"\n\n\ndef require_native_red_runtime(root):\n    req'
  b'uire(root == NATIVE_RED_WORKSPACE, "Exact native RED workspace")\n    version = subprocess.check_output(["dotnet"'
  b', "--version"], cwd=root, timeout=10).decode().strip()\n    runtimes = subprocess.check_output(["dotnet", "--list'
  b'-runtimes"], cwd=root, timeout=10).decode().splitlines()\n    require(version == NATIVE_RED_SDK and all(any(\n    '
  b'    line.startswith(framework + " " + NATIVE_RED_RUNTIME + " [") for line in runtimes)\n        for framework in '
  b'("Microsoft.NETCore.App", "Microsoft.AspNetCore.App")),\n        "Exact native SDK and serviced RED runtimes are '
  b'required")\n    return NATIVE_RED_RUNTIME\n\n\ndef binder_failure(message, stack, category, expected_failure, na'
  b'tive_runtime=None):\n    require(native_runtime in (None, NATIVE_RED_RUNTIME), "Only the witnessed native RED pro'
  b'file is admitted")\n    outer_target = "System.String" if native_runtime == NATIVE_RED_RUNTIME else category["out'
  b'erTarget"]\n'),
 (b'+ category["outerTarget"] + ". Path: " + category["propertyPath"]\n',
  b'+ outer_target + ". Path: " + category["propertyPath"]\n'),
 (b'def verify_trx(root, contract):\n',
  b'def verify_trx(root, contract, *, native_runtime=None):\n    require(native_runtime in (None, NATIVE_RED_RUNTIME)'
  b', "Only the witnessed native RED profile is admitted")\n'),
 (b'        method = one(definition, "./t:TestMethod")\n        require(method.get("className", "").split(",")[0] == '
  b'contract["className"]\n',
  b'        method = one(definition, "./t:TestMethod")\n        if native_runtime == NATIVE_RED_RUNTIME:\n            '
  b'require(definition.get("storage") == NATIVE_RED_ASSEMBLY.lower()\n                    and method.get("codeBase") '
  b'== NATIVE_RED_ASSEMBLY\n                    and method.get("adapterTypeName") == NATIVE_RED_ADAPTER,\n            '
  b'        "Exact native RED assembly and adapter")\n        require(method.get("className", "").split(",")[0] == co'
  b'ntract["className"]\n'),
 (b'binder_failure(message_node.text or "", stack_node.text or "", category, expected_cases[name]["bindingFailure"])',
  b'binder_failure(message_node.text or "", stack_node.text or "", category, expected_cases[name]["bindingFailure"],'
  b' native_runtime)'),
 (b'    require(not evidence.exists(), "Use fresh isolated RED evidence directory")\n',
  b'    native_runtime = require_native_red_runtime(root)\n    require(not evidence.exists(), "Use fresh isolated RED'
  b' evidence directory")\n'),
 (b'        proof = verify_trx(evidence / "baseline-trx", contract)\n        save(evidence / "baseline-proof.json", {'
  b'"head": head, **proof})\n',
  b'        proof = verify_trx(evidence / "baseline-trx", contract, native_runtime=native_runtime)\n        save(evid'
  b'ence / "baseline-proof.json", {"head": head, "nativeRedRuntime": native_runtime, **proof})\n')]
_native_red_previous_transformed=transformed
_native_red_previous_profile=expected_profile


def transformed(root,name):
    previous=_native_red_previous_transformed(root,name)
    if name!=_NATIVE_RED_VERIFY_PATH:return previous
    need(blob_bytes(previous)==_NATIVE_RED_VERIFY_PREVIOUS,'exact native RED evidence verifier predecessor')
    current=previous
    for before,after in _native_red_edits:
        need(current.count(before)==1,'exact native RED evidence verifier transform anchor')
        current=current.replace(before,after,1)
    need(blob_bytes(current)==_NATIVE_RED_VERIFY_CURRENT,'exact native RED evidence verifier postimage')
    return current


def expected_profile(root):
    active=_native_red_previous_profile(root)
    active['schemaVersion']=13
    active['nativeRedWitnessSuccessor']=dict(previousProfileGitBlob='90baf55656aa701ed578f77233ac984642f722eb',nativeSdk='11.0.101',
        nativeRuntime='11.0.1',nativeOuterTarget='System.String',path=_NATIVE_RED_VERIFY_PATH,
        previousGitBlob=_NATIVE_RED_VERIFY_PREVIOUS,currentGitBlob=_NATIVE_RED_VERIFY_CURRENT,
        hostedRun='48923713168',hostedJob='150468903727',
        nativeWitnessTrxSha256='9715b269b9adfa637468196451899ef6ae9ec622c855b4bf36d7970569c1adbc')
    return active


need(CONTROL_SHA256=='e4e402b2d00b444e2a093bcc215db54d6603695ae8992bae619c58cd98a52e82','Retain exact archived transport controls')
CONTROL_SHA256='6f22c193ad126ad49ffb73b33019036bea195b1b53446c59fd91b6ec30e4bda1'



# The baseline and frozen net10 receipt keep their exact recorded assembly.
# The live candidate binds only the witnessed net11 path with the same adapter.
_HEADER_PHASE_VERIFIER='scripts/verify-header-ignored-fields-results.py'
_header_phase_archive={'archive': 'scripts/dependency-predecessors/header-assembly-verifier-original.bin',
 'bytes': 13571,
 'gitBlob': '009579c8ec2790bd0d0338a4fd61cb083cfdbcd6',
 'sha256': '8b864d1b74f500e4f64e267a533fcae775389485cb22731d1e42a8557f014b3b'}
_header_phase_edits={'scripts/prepare-header-ignored-fields-baseline.py': {'current': 'b9bed31ba8e2cd204d0732b328c762b59e7946ef',
                                                       'edits': [(b'                                     output / "basel'
                                                                  b'ine-header" if phase == "candidate" else None,\n     '
                                                                  b'                                record_proof=False)\n',
                                                                  b'                                     output / "basel'
                                                                  b'ine-header" if phase == "candidate" else None,\n     '
                                                                  b'                                record_proof=False, '
                                                                  b'native_candidate=(phase == "candidate"))\n')],
                                                       'previous': '0bcc8b9ff1c8e0ca3bc6eeb84d06e9d8dc59372a'},
 'scripts/verify-header-ignored-fields-results.py': {'current': '673d971a63684fdfc23258e94ac0d6698e6d4ee6',
                                                     'edits': [(b'def require_assembly(definition, method, manifest, phase'
                                                                b'):\n',
                                                                b'NATIVE_CANDIDATE_ASSEMBLY_SUFFIX = "Legacy.Maliev.Procur'
                                                                b'ementService.Tests/bin/Release/net11.0/Legacy.Maliev.Pro'
                                                                b'curementService.Tests.dll"\n\n\ndef require_assembly(de'
                                                                b'finition, method, manifest, phase, *, native_candidate=F'
                                                                b'alse):\n    require(not native_candidate or phase == "can'
                                                                b'didate", "Native header assembly is candidate-only")\n'),
                                                               (b'    require(bindings[phase] == expected, "Reviewed Relea'
                                                                b'se assembly binding changed")\n    require(definition.get'
                                                                b'("storage") == expected["storage"]\n',
                                                                b'    require(bindings[phase] == expected, "Reviewed Relea'
                                                                b'se assembly binding changed")\n    if native_candidat'
                                                                b'e:\n        code_base = ASSEMBLY_WORKSPACE + "/" + NATIVE'
                                                                b'_CANDIDATE_ASSEMBLY_SUFFIX\n        expected = {"storage"'
                                                                b': code_base.lower(), "codeBase": code_base, "adapterType'
                                                                b'Name": ASSEMBLY_ADAPTER}\n    require(definition.get("sto'
                                                                b'rage") == expected["storage"]\n'),
                                                               (b'            "Actual definition must bind exact reviewed '
                                                                b'Release/net10.0 test assembly and adapter")\n',
                                                                b'            "Actual definition must bind exact reviewed '
                                                                b'Release test assembly and adapter for its immutable phas'
                                                                b'e")\n'),
                                                               (b'def verify(directory, manifest, phase, family, exit_code'
                                                                b', baseline_directory=None, record_proof=True):\n',
                                                                b'def verify(directory, manifest, phase, family, exit_code'
                                                                b', baseline_directory=None, record_proof=True, *, native_'
                                                                b'candidate=False):\n    require(not native_candidate or ph'
                                                                b'ase == "candidate", "Native header assembly is candidate'
                                                                b'-only")\n'),
                                                               (b'        require_assembly(definition, method, manifest, p'
                                                                b'hase)\n',
                                                                b'        require_assembly(definition, method, manifest, p'
                                                                b'hase, native_candidate=native_candidate)\n'),
                                                               (b'    if record_proof:\n        path = directory / "header-'
                                                                b'ignored-fields-proof.json"\n',
                                                                b'    if native_candidate:\n        proof["nativeCandidateA'
                                                                b'ssembly"] = NATIVE_CANDIDATE_ASSEMBLY_SUFFIX\n    if reco'
                                                                b'rd_proof:\n        path = directory / "header-ignored-fie'
                                                                b'lds-proof.json"\n'),
                                                               (b'    proof = verify(directory, manifest, phase, family, c'
                                                                b'ode, prior)\n',
                                                                b'    proof = verify(directory, manifest, phase, family, c'
                                                                b'ode, prior, native_candidate=(phase == "candidate"))\n')],
                                                     'previous': '009579c8ec2790bd0d0338a4fd61cb083cfdbcd6'}}
need(_HEADER_PHASE_VERIFIER not in (set(TRANSFORMS)|set(ARCHIVES))
     and all(_header_phase_archive[k]==ORIGINAL[_HEADER_PHASE_VERIFIER][k]
             for k in ('bytes','sha256','gitBlob')),'exact legacy header assembly verifier archive')
ARCHIVES[_HEADER_PHASE_VERIFIER]=_header_phase_archive
TRANSFORMS[_HEADER_PHASE_VERIFIER]=[]
_header_phase_previous_transform=transformed
_header_phase_previous_profile=expected_profile


def transformed(root,name):
    previous=_header_phase_previous_transform(root,name)
    row=_header_phase_edits.get(name)
    if row is None:return previous
    need(blob_bytes(previous)==row['previous'],'exact header phase witness predecessor: '+name)
    current=previous
    for before,after in row['edits']:
        need(current.count(before)==1,'exact header phase witness transform: '+name)
        current=current.replace(before,after,1)
    need(blob_bytes(current)==row['current'],'exact header phase witness postimage: '+name)
    return current


def expected_profile(root):
    active=_header_phase_previous_profile(root)
    active['schemaVersion']=14
    active['headerAssemblyPhaseSuccessor']=dict(previousProfileGitBlob='198db91b28fdfb8549550ac586296725b8bdd6f6',
        baselineFramework='net10.0',candidateFramework='net11.0',hostedRun='48923713434',hostedJob='150468904508',
        baselineTrxSha256='de4cb20f896b4d349f00f79e1b34718643bc07587793af6d03cb9f3bca907884',
        candidateTrxSha256='9797d44799931624c8204ddaf8155d4cd23f7c1e18852c537bef3afd982d0643',
        postimages=[dict(path=name,previousGitBlob=row['previous'],currentGitBlob=row['current'])
            for name,row in sorted(_header_phase_edits.items())])
    return active


need(CONTROL_SHA256=='6f22c193ad126ad49ffb73b33019036bea195b1b53446c59fd91b6ec30e4bda1','Retain exact native RED diagnostic controls')
CONTROL_SHA256='6f93ede4d9d45dac83b89a9a8535cd1a4c89712218fa5c1935913b3fbd0afe8b'



# Preserve the exact historical browser-independent UTF-16 binding fixture.
# Only its test-client URI changes; the API and value assertions stay fixed.
_UTF16_URI_TEST='Legacy.Maliev.ProcurementService.Tests/Integration/PurchaseOrderFileBucketWriteGuardTests.cs'
_UTF16_URI_POSTIMAGE='0befeff919090e4ac85baeabe126e0631517f67b'
_utf16_uri_archive={'archive': 'scripts/dependency-predecessors/utf16-url-transport-fixture-original.bin', 'bytes': 10702, 'sha256': '1dd7233e3b670f7da43db431c873abeabb8c5c0e9c215c3b7ec536b142d6f429', 'gitBlob': '4053059853b34e541ea0e9bfc8a4c3178e7ec4d8'}
_utf16_uri_preimage_line=b'    private static Task<HttpResponseMessage> CreateAsync(HttpClient client, int owner, string bucket, string objectName) => client.PostAsync($"/purchaseorders/{owner}/files?bucket={Uri.EscapeDataString(bucket)}&objectName={Uri.EscapeDataString(objectName)}", null);\n'
_utf16_uri_postimage_lines=b'    // Keep the final encoded object-name space out of the URI\'s trailing-whitespace normalization.\n    private static Task<HttpResponseMessage> CreateAsync(HttpClient client, int owner, string bucket, string objectName) => client.PostAsync($"/purchaseorders/{owner}/files?bucket={Uri.EscapeDataString(bucket)}&objectName={Uri.EscapeDataString(objectName)}&", null);\n'
need(_UTF16_URI_TEST not in (set(TRANSFORMS)|set(ARCHIVES))
     and all(_utf16_uri_archive[k]==ORIGINAL[_UTF16_URI_TEST][k]
             for k in ('bytes','sha256','gitBlob')),'exact UTF-16 URI fixture archive')
ARCHIVES[_UTF16_URI_TEST]=_utf16_uri_archive
TRANSFORMS[_UTF16_URI_TEST]=[]
_utf16_uri_prior_transform=transformed
_utf16_uri_prior_profile=expected_profile


def transformed(root,name):
    prior=_utf16_uri_prior_transform(root,name)
    if name!=_UTF16_URI_TEST:return prior
    need(blob_bytes(prior)==ORIGINAL[name]['gitBlob'],'exact UTF-16 URI fixture predecessor')
    need(prior.count(_utf16_uri_preimage_line)==1,'exact UTF-16 URI fixture edit')
    current=prior.replace(_utf16_uri_preimage_line,_utf16_uri_postimage_lines,1)
    need(blob_bytes(current)==_UTF16_URI_POSTIMAGE,'exact UTF-16 URI fixture successor')
    return current


def expected_profile(root):
    active=_utf16_uri_prior_profile(root)
    active['schemaVersion']=15
    active['utf16UriTransportFixtureSuccessor']=dict(previousProfileGitBlob='4a7ebd79dfa76f532e99e68af37fd9da352739b3',
        path=_UTF16_URI_TEST,previousGitBlob=ORIGINAL[_UTF16_URI_TEST]['gitBlob'],
        currentGitBlob=_UTF16_URI_POSTIMAGE)
    return active


need(CONTROL_SHA256=='6f93ede4d9d45dac83b89a9a8535cd1a4c89712218fa5c1935913b3fbd0afe8b','Retain exact header assembly phase controls')
CONTROL_SHA256='d6d9a5c33ace4d6805571bd154e91d870f025250607ac2a795dd90f06c6e5ecf'


# Preserve each immutable baseline but qualify the exact native candidate only.
_native_four_archives={'scripts/verify-metadata-identity-results.py': {'archive': 'scripts/dependency-predecessors/native-phase-verify-metadata-identity-results-original.bin',
                                                 'bytes': 13481,
                                                 'gitBlob': 'a1cb8d97044e6c4aa9da33549e967551074b616d',
                                                 'sha256': '5a54a6b559b2147cf48aa8d5a94f68c6864f317685909f769e7f57607a4d0a95'},
 'scripts/verify-metadata-ignored-audits-results.py': {'archive': 'scripts/dependency-predecessors/native-phase-verify-metadata-ignored-audits-results-original.bin',
                                                       'bytes': 13230,
                                                       'gitBlob': 'ffb85569c189055a9fb8a2ae66aaa8cd6d3c8005',
                                                       'sha256': '4b8c6360978d077eab829471e08578b4658c464d19f6eea52a2a64a5323701d3'},
 'scripts/verify-supplier-identity-results.py': {'archive': 'scripts/dependency-predecessors/native-phase-verify-supplier-identity-results-original.bin',
                                                 'bytes': 13074,
                                                 'gitBlob': 'bbadbca13c01738aa29c4fcb92d8d62eba2e19d7',
                                                 'sha256': 'd85e60eb1dcd236ba476e9d99d097e323e04b4cec363c7cf87c111ffee5922be'},
 'scripts/verify-supplier-ignored-audits-results.py': {'archive': 'scripts/dependency-predecessors/native-phase-verify-supplier-ignored-audits-results-original.bin',
                                                       'bytes': 13227,
                                                       'gitBlob': '2b718a0b66baeab9ee321f23482df27addabd9f3',
                                                       'sha256': 'f3141468b8b0dd7dc557c24a144d5cb5ea834d2916f4a0edf973513b1f9ab023'}}
_native_four_edits={'scripts/prepare-metadata-identity-baseline.py': {'current': 'b3a97e35f6bb72cc88960f0c355fc9db78f8c8c3',
                                                   'edits': [(b'                                    '
                                                              b' record_proof=False)\n',
                                                              b'                                    '
                                                              b' record_proof=False, native_candidat'
                                                              b'e=(phase == "candidate"))\n')],
                                                   'prior': '98b48b359e6889673cf3685eb179267fcce6b7aa'},
 'scripts/prepare-metadata-ignored-audits-baseline.py': {'current': '4b4b12d54af2ee6e47b42c1465b3edd4aff9824d',
                                                         'edits': [(b'                            '
                                                                    b'         record_proof=False)\n',
                                                                    b'                            '
                                                                    b'         record_proof=False,'
                                                                    b' native_candidate=(phase == '
                                                                    b'"candidate"))\n')],
                                                         'prior': '356bc35838c02f53ff1f724e9af9f4627936f861'},
 'scripts/prepare-supplier-ignored-audits-baseline.py': {'current': 'bbba5d1685df180aa3b06c70fd3b42c449f0cf93',
                                                         'edits': [(b'                            '
                                                                    b'         record_proof=False)\n',
                                                                    b'                            '
                                                                    b'         record_proof=False,'
                                                                    b' native_candidate=(phase == '
                                                                    b'"candidate"))\n')],
                                                         'prior': '6d9ea2bfeca8c9c3a9df50d4ec4a4c8a39ecc3b9'},
 'scripts/verify-metadata-identity-results.py': {'current': '5362a6515a12bbef35fefae980e39b357e6a163d',
                                                 'edits': [(b'def require_assembly(definition, met'
                                                            b'hod, manifest, phase):\n',
                                                            b'NATIVE_CANDIDATE_SUFFIX = "Legacy.Ma'
                                                            b'liev.ProcurementService.Tests/bin/Re'
                                                            b'lease/net11.0/Legacy.Maliev.Procurem'
                                                            b'entService.Tests.dll"\n\n\ndef require_'
                                                            b'assembly(definition, method, manifes'
                                                            b't, phase, *, native_candidate=False)'
                                                            b':\n    require(not native_candidate o'
                                                            b'r phase == "candidate", "Native witn'
                                                            b'ess is candidate-only")\n'),
                                                           (b'    require(definition.get("storage"'
                                                            b') == expected["storage"]\n',
                                                            b'    if native_candidate:\n        cod'
                                                            b'e_base = ASSEMBLY_WORKSPACE + "/" + '
                                                            b'NATIVE_CANDIDATE_SUFFIX\n        expe'
                                                            b'cted = {"storage": code_base.lower()'
                                                            b', "codeBase": code_base, "adapterTyp'
                                                            b'eName": ASSEMBLY_ADAPTER}\n    requir'
                                                            b'e(definition.get("storage") == expec'
                                                            b'ted["storage"]\n'),
                                                           (b'def verify(directory, manifest, phas'
                                                            b'e, family, exit_code, baseline_direc'
                                                            b'tory=None, record_proof=True):\n',
                                                            b'def verify(directory, manifest, phas'
                                                            b'e, family, exit_code, baseline_direc'
                                                            b'tory=None, record_proof=True, *, nat'
                                                            b'ive_candidate=False):\n    require(no'
                                                            b't native_candidate or phase == "cand'
                                                            b'idate", "Native witness is candidate'
                                                            b'-only")\n'),
                                                           (b'        require_assembly(definition,'
                                                            b' method, manifest, phase)\n',
                                                            b'        require_assembly(definition,'
                                                            b' method, manifest, phase, native_can'
                                                            b'didate=native_candidate)\n'),
                                                           (b'    proof = verify(directory, manife'
                                                            b'st, phase, family, code, prior)\n',
                                                            b'    proof = verify(directory, manife'
                                                            b'st, phase, family, code, prior, nati'
                                                            b've_candidate=(phase == "candidate"))'
                                                            b'\n')],
                                                 'prior': 'a1cb8d97044e6c4aa9da33549e967551074b616d'},
 'scripts/verify-metadata-ignored-audits-results.py': {'current': '426a62930b6fd97e525ffa33fa44c02cf401e4e1',
                                                       'edits': [(b'def require_assembly(definition,'
                                                                  b' method, manifest, phase):\n',
                                                                  b'NATIVE_CANDIDATE_SUFFIX = "Legac'
                                                                  b'y.Maliev.ProcurementService.Test'
                                                                  b's/bin/Release/net11.0/Legacy.Mal'
                                                                  b'iev.ProcurementService.Tests.dll'
                                                                  b'"\n\n\ndef require_assembly(def'
                                                                  b'inition, method, manifest, phase'
                                                                  b', *, native_candidate=False):\n  '
                                                                  b'  require(not native_candidate o'
                                                                  b'r phase == "candidate", "Native '
                                                                  b'witness is candidate-only")\n'),
                                                                 (b'    require(definition.get("stor'
                                                                  b'age") == expected["storage"]\n',
                                                                  b'    if native_candidate:\n       '
                                                                  b' code_base = ASSEMBLY_WORKSPACE '
                                                                  b'+ "/" + NATIVE_CANDIDATE_SUFFIX\n'
                                                                  b'        expected = {"storage": c'
                                                                  b'ode_base.lower(), "codeBase": co'
                                                                  b'de_base, "adapterTypeName": ASSE'
                                                                  b'MBLY_ADAPTER}\n    require(defini'
                                                                  b'tion.get("storage") == expected['
                                                                  b'"storage"]\n'),
                                                                 (b'def verify(directory, manifest, '
                                                                  b'phase, family, exit_code, baseli'
                                                                  b'ne_directory=None, record_proof='
                                                                  b'True):\n',
                                                                  b'def verify(directory, manifest, '
                                                                  b'phase, family, exit_code, baseli'
                                                                  b'ne_directory=None, record_proof='
                                                                  b'True, *, native_candidate=False)'
                                                                  b':\n    require(not native_candida'
                                                                  b'te or phase == "candidate", "Nat'
                                                                  b'ive witness is candidate-only")\n'),
                                                                 (b'        require_assembly(definit'
                                                                  b'ion, method, manifest, phase)\n',
                                                                  b'        require_assembly(definit'
                                                                  b'ion, method, manifest, phase, na'
                                                                  b'tive_candidate=native_candidate)'
                                                                  b'\n'),
                                                                 (b'    proof = verify(directory, ma'
                                                                  b'nifest, phase, family, code, pri'
                                                                  b'or)\n',
                                                                  b'    proof = verify(directory, ma'
                                                                  b'nifest, phase, family, code, pri'
                                                                  b'or, native_candidate=(phase == "'
                                                                  b'candidate"))\n')],
                                                       'prior': 'ffb85569c189055a9fb8a2ae66aaa8cd6d3c8005'},
 'scripts/verify-supplier-identity-results.py': {'current': 'fcb0e70aa9a45906c448fcd9a43c8e3f7a17c49c',
                                                 'edits': [(b'def require_assembly(definition, met'
                                                            b'hod, manifest, phase):\n',
                                                            b'NATIVE_CANDIDATE_SUFFIX = "Legacy.Ma'
                                                            b'liev.ProcurementService.Tests/bin/Re'
                                                            b'lease/net11.0/Legacy.Maliev.Procurem'
                                                            b'entService.Tests.dll"\n\n\ndef require_'
                                                            b'assembly(definition, method, manifes'
                                                            b't, phase, *, native_candidate=False)'
                                                            b':\n    require(not native_candidate o'
                                                            b'r phase == "candidate", "Native witn'
                                                            b'ess is candidate-only")\n'),
                                                           (b'    require(definition.get("storage"'
                                                            b') == expected["storage"]\n',
                                                            b'    if native_candidate:\n        cod'
                                                            b'e_base = ASSEMBLY_WORKSPACE + "/" + '
                                                            b'NATIVE_CANDIDATE_SUFFIX\n        expe'
                                                            b'cted = {"storage": code_base.lower()'
                                                            b', "codeBase": code_base, "adapterTyp'
                                                            b'eName": ASSEMBLY_ADAPTER}\n    requir'
                                                            b'e(definition.get("storage") == expec'
                                                            b'ted["storage"]\n'),
                                                           (b'def verify(directory, manifest, phas'
                                                            b'e, family, exit_code, baseline_direc'
                                                            b'tory=None, record_proof=True):\n',
                                                            b'def verify(directory, manifest, phas'
                                                            b'e, family, exit_code, baseline_direc'
                                                            b'tory=None, record_proof=True, *, nat'
                                                            b'ive_candidate=False):\n    require(no'
                                                            b't native_candidate or phase == "cand'
                                                            b'idate", "Native witness is candidate'
                                                            b'-only")\n'),
                                                           (b'        require_assembly(definition,'
                                                            b' method, manifest, phase)\n',
                                                            b'        require_assembly(definition,'
                                                            b' method, manifest, phase, native_can'
                                                            b'didate=native_candidate)\n'),
                                                           (b'    proof = verify(directory, manife'
                                                            b'st, phase, family, code, prior)\n',
                                                            b'    proof = verify(directory, manife'
                                                            b'st, phase, family, code, prior, nati'
                                                            b've_candidate=(phase == "candidate"))'
                                                            b'\n')],
                                                 'prior': 'bbadbca13c01738aa29c4fcb92d8d62eba2e19d7'},
 'scripts/verify-supplier-ignored-audits-results.py': {'current': 'a9c8af5bbd3321020ad8eb6bee5b2c4acae5cded',
                                                       'edits': [(b'def require_assembly(definition,'
                                                                  b' method, manifest, phase):\n',
                                                                  b'NATIVE_CANDIDATE_SUFFIX = "Legac'
                                                                  b'y.Maliev.ProcurementService.Test'
                                                                  b's/bin/Release/net11.0/Legacy.Mal'
                                                                  b'iev.ProcurementService.Tests.dll'
                                                                  b'"\n\n\ndef require_assembly(def'
                                                                  b'inition, method, manifest, phase'
                                                                  b', *, native_candidate=False):\n  '
                                                                  b'  require(not native_candidate o'
                                                                  b'r phase == "candidate", "Native '
                                                                  b'witness is candidate-only")\n'),
                                                                 (b'    require(definition.get("stor'
                                                                  b'age") == expected["storage"]\n',
                                                                  b'    if native_candidate:\n       '
                                                                  b' code_base = ASSEMBLY_WORKSPACE '
                                                                  b'+ "/" + NATIVE_CANDIDATE_SUFFIX\n'
                                                                  b'        expected = {"storage": c'
                                                                  b'ode_base.lower(), "codeBase": co'
                                                                  b'de_base, "adapterTypeName": ASSE'
                                                                  b'MBLY_ADAPTER}\n    require(defini'
                                                                  b'tion.get("storage") == expected['
                                                                  b'"storage"]\n'),
                                                                 (b'def verify(directory, manifest, '
                                                                  b'phase, family, exit_code, baseli'
                                                                  b'ne_directory=None, record_proof='
                                                                  b'True):\n',
                                                                  b'def verify(directory, manifest, '
                                                                  b'phase, family, exit_code, baseli'
                                                                  b'ne_directory=None, record_proof='
                                                                  b'True, *, native_candidate=False)'
                                                                  b':\n    require(not native_candida'
                                                                  b'te or phase == "candidate", "Nat'
                                                                  b'ive witness is candidate-only")\n'),
                                                                 (b'        require_assembly(definit'
                                                                  b'ion, method, manifest, phase)\n',
                                                                  b'        require_assembly(definit'
                                                                  b'ion, method, manifest, phase, na'
                                                                  b'tive_candidate=native_candidate)'
                                                                  b'\n'),
                                                                 (b'    proof = verify(directory, ma'
                                                                  b'nifest, phase, family, code, pri'
                                                                  b'or)\n',
                                                                  b'    proof = verify(directory, ma'
                                                                  b'nifest, phase, family, code, pri'
                                                                  b'or, native_candidate=(phase == "'
                                                                  b'candidate"))\n')],
                                                       'prior': '2b718a0b66baeab9ee321f23482df27addabd9f3'}}
need(not set(_native_four_archives).intersection(set(ARCHIVES)|set(TRANSFORMS)),
     'nonoverlapping native phase verifier archives')
for name,row in _native_four_archives.items():
    need(all(row[key]==ORIGINAL[name][key] for key in ('bytes','gitBlob','sha256')),
         'exact native phase verifier archive: '+name)
    ARCHIVES[name]=row
    TRANSFORMS[name]=[]
_native_four_previous_transform=transformed
_native_four_previous_profile=expected_profile


def transformed(root,name):
    previous=_native_four_previous_transform(root,name)
    row=_native_four_edits.get(name)
    if row is None:return previous
    need(blob_bytes(previous)==row['prior'],'exact native phase predecessor: '+name)
    current=previous
    for before,after in row['edits']:
        need(current.count(before)==1,'exact native phase edit: '+name)
        current=current.replace(before,after,1)
    need(blob_bytes(current)==row['current'],'exact native phase postimage: '+name)
    return current


def expected_profile(root):
    active=_native_four_previous_profile(root)
    active['schemaVersion']=16
    active['fourNativeAssemblyPhaseSuccessor']={'baselineFramework': 'net10.0',
 'candidateFramework': 'net11.0',
 'postimages': [{'currentGitBlob': 'b3a97e35f6bb72cc88960f0c355fc9db78f8c8c3',
                 'path': 'scripts/prepare-metadata-identity-baseline.py',
                 'previousGitBlob': '98b48b359e6889673cf3685eb179267fcce6b7aa'},
                {'currentGitBlob': '4b4b12d54af2ee6e47b42c1465b3edd4aff9824d',
                 'path': 'scripts/prepare-metadata-ignored-audits-baseline.py',
                 'previousGitBlob': '356bc35838c02f53ff1f724e9af9f4627936f861'},
                {'currentGitBlob': 'bbba5d1685df180aa3b06c70fd3b42c449f0cf93',
                 'path': 'scripts/prepare-supplier-ignored-audits-baseline.py',
                 'previousGitBlob': '6d9ea2bfeca8c9c3a9df50d4ec4a4c8a39ecc3b9'},
                {'currentGitBlob': '5362a6515a12bbef35fefae980e39b357e6a163d',
                 'path': 'scripts/verify-metadata-identity-results.py',
                 'previousGitBlob': 'a1cb8d97044e6c4aa9da33549e967551074b616d'},
                {'currentGitBlob': '426a62930b6fd97e525ffa33fa44c02cf401e4e1',
                 'path': 'scripts/verify-metadata-ignored-audits-results.py',
                 'previousGitBlob': 'ffb85569c189055a9fb8a2ae66aaa8cd6d3c8005'},
                {'currentGitBlob': 'fcb0e70aa9a45906c448fcd9a43c8e3f7a17c49c',
                 'path': 'scripts/verify-supplier-identity-results.py',
                 'previousGitBlob': 'bbadbca13c01738aa29c4fcb92d8d62eba2e19d7'},
                {'currentGitBlob': 'a9c8af5bbd3321020ad8eb6bee5b2c4acae5cded',
                 'path': 'scripts/verify-supplier-ignored-audits-results.py',
                 'previousGitBlob': '2b718a0b66baeab9ee321f23482df27addabd9f3'}],
 'previousProfileGitBlob': '847eb7fb7c10edab31aa158747ae69d3bcbdd4fd'}
    return active


need(CONTROL_SHA256=='d6d9a5c33ace4d6805571bd154e91d870f025250607ac2a795dd90f06c6e5ecf','Retain exact UTF-16 fixture controls')
CONTROL_SHA256='acfaf4025774e2200f272112fba38acaaf21b3179cc01c177e8e4bb9a193eb7f'
need(CONTROL_SHA256=='acfaf4025774e2200f272112fba38acaaf21b3179cc01c177e8e4bb9a193eb7f','Retain exact native framework controls')
CONTROL_SHA256='a07d076cc19b2b59a18a38daa790d872280bb9bbb1d3600b7f776b65e339b989'



# Audit remediation for exact validation-only ServiceDefaults checkouts.
# Product publish, Auth graph, historical source qualifications, and the
# supplier-address causal baseline remain out of this distinct scope.
_defaults_restore_checkout_roster={'.github/workflows/procurement-defaults-owner-deadline.yml': {'archive': {'archive': 'scripts/dependency-predecessors/defaults-restore-procurement-defaults-owner-deadline-original.bin', 'bytes': 2267, 'sha256': '2256f685463e4496a53bb1cb5f9e43542db75b209f0c095d489b874b39e12632', 'gitBlob': '3559f1e7f466231ed569123e8ffd0e8a77b08f70'}, 'postimage': {'bytes': 2267, 'sha256': '968a73c6b0e82f0e2b12fdbb9ce7717afe10b646646acc7fa919198050086d7e', 'gitBlob': '5471c30b7e345416f4e00614f3eadb1a65ed7307'}}, '.github/workflows/procurement-health-aliases.yml': {'archive': {'archive': 'scripts/dependency-predecessors/defaults-restore-procurement-health-aliases-original.bin', 'bytes': 2480, 'sha256': 'a0cb07d8d265fe77b5cd99dea9204ca3a71159ea7e9a85c0054bbb247cceb51f', 'gitBlob': 'c3e8a65839f44d60a291e2ab64fb423567a24309'}, 'postimage': {'bytes': 2480, 'sha256': '907224327fb6aa4a764586de3d9c301b14c8388ff81e68e3a09e7716beb11cd6', 'gitBlob': '7fa552ad30e8a663702a08d2a27f33a46a74c666'}}, '.github/workflows/procurement-lifecycle-focused-validation.yml': {'archive': {'archive': 'scripts/dependency-predecessors/defaults-restore-procurement-lifecycle-focused-validation-original.bin', 'bytes': 2794, 'sha256': '72026b3271e795fe5a24743af6563c8a60f6c9fd0d83b9db8e90467ddd10df8f', 'gitBlob': '52df14a3f6905b7e6443ad490dbe46ab81d90e91'}, 'postimage': {'bytes': 2794, 'sha256': 'd0e8cf5f371c89ed953cb91c5da61a812faeb54deda5f1de39c39a310af3e437', 'gitBlob': '3cecc026f0bfc2d008da254baf86ae9cac9fa667'}}, '.github/workflows/procurement-literal-boundaries.yml': {'archive': {'archive': 'scripts/dependency-predecessors/defaults-restore-procurement-literal-boundaries-original.bin', 'bytes': 2336, 'sha256': 'b22d5a102487b0f698e6f86a6b1a8f0c01310548b7eee29cd3b22b74e87df731', 'gitBlob': '0b03662ff4013dbca4abf49ed699360b0d0af321'}, 'postimage': {'bytes': 2336, 'sha256': '335cda7a36e4a849ef6ccf4c173d90bdc6ce863974ec11700a312df2ac91bfd5', 'gitBlob': '91f2ab21539d64529ca735e64b3f7039f7a6dac7'}}, '.github/workflows/procurement-master-query-validation.yml': {'archive': {'archive': 'scripts/dependency-predecessors/defaults-restore-procurement-master-query-validation-original.bin', 'bytes': 2536, 'sha256': 'ee72aad2b4e66a0cbcc075a396089178319ca50df2246e2283d959ca496ac0b8', 'gitBlob': 'e9f8e78bd38746094a18210c8b4a7f592bb5c7fb'}, 'postimage': {'bytes': 2536, 'sha256': 'b44e304a2752e4caeb6f788de4592b6c34bc4b913b3a48621930dba28701c168', 'gitBlob': 'fa5442691038cc7fb449fc39d526edef481efbef'}}, '.github/workflows/procurement-nullable-sort-source.yml': {'archive': {'archive': 'scripts/dependency-predecessors/defaults-restore-procurement-nullable-sort-source-original.bin', 'bytes': 2261, 'sha256': '6521a20c8e70b23c9e67b50313241571048eee0d5305de26ed867efed2a3bdfd', 'gitBlob': '800609ac83accd77b9834e3f785ce2fba06155ba'}, 'postimage': {'bytes': 2261, 'sha256': '3f8cb7c7c38765011b27781ea46c601d127f13d4bacc6bea0ff39ce806f0e072', 'gitBlob': 'd0863fa96ad13d760051a6a735d5cb09d88b93f8'}}, '.github/workflows/procurement-string-boundaries.yml': {'archive': {'archive': 'scripts/dependency-predecessors/defaults-restore-procurement-string-boundaries-original.bin', 'bytes': 2546, 'sha256': 'd9e7ec70b4644a14194b07c1b16011528416722d082e171b9a4eae82f15eec7b', 'gitBlob': 'a43e13c07060e107986960d07f191ef4ba409dc8'}, 'postimage': {'bytes': 2546, 'sha256': '43faf5c7012437f6a168b8afb1b7a496189aaf47c66bcdab5d034d91b1888174', 'gitBlob': '6a743ee9ab2b527da49faf2039fa707ee94dce26'}}, '.github/workflows/supplier-address-parent-audit-source.yml': {'archive': {'archive': 'scripts/dependency-predecessors/defaults-restore-supplier-address-parent-audit-source-original.bin', 'bytes': 2410, 'sha256': '01f42c76d6e5ca807fe9ea5a90e8bca5812d6fabd6fb0d5515e78b9549166038', 'gitBlob': '394e0d3efb74dce7b8a4a01794c32a429c560e4a'}, 'postimage': {'bytes': 2410, 'sha256': '0083c7cb3d63c3bdf4c47384407227854e5873a2199ead895401ebad8648399d', 'gitBlob': '6d7eea94681e70676ea02473477aac6d9c49f0bd'}}}
_defaults_restore_legacy_checkout=b'          repository: MALIEV-Co-Ltd/Legacy.Maliev.ServiceDefaults\n          ref: ecb05cbbd68717e415f69df2ac488c1d323b1da3\n          path: .dependencies/Legacy.Maliev.ServiceDefaults\n          persist-credentials: false\n'
_defaults_restore_secured_checkout=b'          repository: MALIEV-Co-Ltd/Legacy.Maliev.ServiceDefaults\n          ref: 2ae77236d9c61dbe25b77693e5fd46e9c1867b65\n          path: .dependencies/Legacy.Maliev.ServiceDefaults\n          persist-credentials: false\n'
_defaults_restore_profile_prior=expected_profile
_defaults_restore_transform_prior=transformed
need(not set(_defaults_restore_checkout_roster).intersection(set(TRANSFORMS)|set(ARCHIVES)),
     'new validation-only Defaults workflow archive roster')
for _name,_binding in _defaults_restore_checkout_roster.items():
    need(all(_binding['archive'][k]==ORIGINAL[_name][k] for k in ('bytes','sha256','gitBlob')),
         'exact Defaults workflow predecessor: '+_name)
    ARCHIVES[_name]=_binding['archive']
    TRANSFORMS[_name]=[]

def transformed(root,name):
    if name not in _defaults_restore_checkout_roster:
        return _defaults_restore_transform_prior(root,name)
    original=archived(root,name)
    need(original.count(_defaults_restore_legacy_checkout)==1
         and original.count(b'ecb05cbbd68717e415f69df2ac488c1d323b1da3')==1,'unique accepted Defaults checkout: '+name)
    current=original.replace(_defaults_restore_legacy_checkout,_defaults_restore_secured_checkout,1)
    need(same(record(current),_defaults_restore_checkout_roster[name]['postimage']),
         'exact validation-only Defaults successor: '+name)
    return current

def expected_profile(root):
    profile=_defaults_restore_profile_prior(root)
    profile['schemaVersion']=17
    profile['validationOnlyDefaultsAuditRestore']={
        'previousProfileGitBlob':'944f178bf6d340f392c9954fcc11d85c8caf3f32',
        'previousDefaults':'ecb05cbbd68717e415f69df2ac488c1d323b1da3','reviewedDefaults':'2ae77236d9c61dbe25b77693e5fd46e9c1867b65',
        'affectedWorkflows':sorted(_defaults_restore_checkout_roster),
        'directReference':'Microsoft.Bcl.Cryptography 10.0.16',
        'publishChanged':False,'authGraphChanged':False,'auditSuppressed':False,
    }
    return profile

need(CONTROL_SHA256=='a07d076cc19b2b59a18a38daa790d872280bb9bbb1d3600b7f776b65e339b989','Retain preceding fixture roster controls')
CONTROL_SHA256='50c7395d9d65c3e86a3b17939f2e5fe838327610b64a73b6926ec6df472b6df6'
CONTROL_SHA256='361f8a2890107e28fa1389efdb5ac08b7ec825e730449ce9397b35555a6b5d39'

_AUDITED_SUPPLIER_VALIDATION={
    '.github/workflows/procurement-auth-program-audited-defaults.yml':'fe4b2aa78c1c4324d6ace8f05ad9e40aec251486',
    '.github/workflows/procurement-supplier-address-audited-defaults.yml':'18f2d25f5b7d06a45854d445483980999b434261',
    'scripts/verify_supplier_defaults_input.py':'cec2b5757a5bca43d5ccb2596aa71c2d766e569d',
}


# Exact canonical replacements; independently bound draft proof is retained.
_canonical_audited_workflows = {'.github/workflows/procurement-auth-program-validation.yml': {'archive': {'archive': 'scripts/dependency-predecessors/audited-procurement-auth-program-validation-original.bin',
                                                                           'bytes': 3584,
                                                                           'sha256': '00532d335b48d1ef8c7c08cd567c11d13569f7816394ba9f67ac3bce2f6d843d',
                                                                           'gitBlob': 'a1e63d16116e2468653845640b5cbb21177c6d48'},
                                                               'edits': [{'startLine': 65,
                                                                          'oldLineCount': 0,
                                                                          'before': '',
                                                                          'after': '      - name: Check out '
                                                                                   'only the audited '
                                                                                   'dependency successor\n'
                                                                                   '        uses: '
                                                                                   'actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1\n'
                                                                                   '        with:\n'
                                                                                   '          repository: '
                                                                                   'MALIEV-Co-Ltd/Legacy.Maliev.ServiceDefaults\n'
                                                                                   '          ref: '
                                                                                   '2ae77236d9c61dbe25b77693e5fd46e9c1867b65\n'
                                                                                   '          fetch-depth: 2\n'
                                                                                   '          path: '
                                                                                   '.joined-audited-defaults\n'
                                                                                   '          '
                                                                                   'persist-credentials: '
                                                                                   'false\n'},
                                                                         {'startLine': 69,
                                                                          'oldLineCount': 0,
                                                                          'before': '',
                                                                          'after': '      - name: Substitute '
                                                                                   'exactly the audited '
                                                                                   'package-only checkout for '
                                                                                   'validation\n'
                                                                                   '        run: |\n'
                                                                                   '          test "$(git -C '
                                                                                   '.joined-public/Legacy.Maliev.ServiceDefaults '
                                                                                   'rev-parse HEAD)" = '
                                                                                   'ecb05cbbd68717e415f69df2ac488c1d323b1da3\n'
                                                                                   '          test -z "$(git '
                                                                                   '-C '
                                                                                   '.joined-public/Legacy.Maliev.ServiceDefaults '
                                                                                   'status --porcelain '
                                                                                   '--untracked-files=all)"\n'
                                                                                   '          test ! -e '
                                                                                   '.joined-original-defaults\n'
                                                                                   '          mkdir -p '
                                                                                   'auth-program-results\n'
                                                                                   '          python3 -B '
                                                                                   'scripts/verify_supplier_defaults_input.py '
                                                                                   '.joined-audited-defaults > '
                                                                                   'auth-program-results/audited-defaults-provenance.txt\n'
                                                                                   '          mv '
                                                                                   '.joined-public/Legacy.Maliev.ServiceDefaults '
                                                                                   '.joined-original-defaults\n'
                                                                                   '          mv '
                                                                                   '.joined-audited-defaults '
                                                                                   '.joined-public/Legacy.Maliev.ServiceDefaults\n'
                                                                                   '          python3 -B '
                                                                                   'scripts/verify_supplier_defaults_input.py '
                                                                                   '.joined-public/Legacy.Maliev.ServiceDefaults\n'
                                                                                   '      - name: Apply the '
                                                                                   'exact reviewed Auth '
                                                                                   'Infrastructure package '
                                                                                   'overlay\n'
                                                                                   '        run: |\n'
                                                                                   '          python3 -B - '
                                                                                   "<<'PYTHON'\n"
                                                                                   '          import hashlib, '
                                                                                   'json, subprocess, '
                                                                                   'xml.etree.ElementTree as '
                                                                                   'ET\n'
                                                                                   '          from pathlib '
                                                                                   'import Path\n'
                                                                                   '          '
                                                                                   "root=Path('.joined-public/Legacy.Maliev.AuthService').resolve(strict=True)\n"
                                                                                   '          '
                                                                                   "rel=Path('Legacy.Maliev.AuthService.Infrastructure/Legacy.Maliev.AuthService.Infrastructure.csproj')\n"
                                                                                   '          '
                                                                                   'target=(root/rel).resolve(strict=True)\n'
                                                                                   '          '
                                                                                   "baseline='b27fbef06a3aa58c1f4fc0e75d7c70b32be76266'\n"
                                                                                   '          def git(*args):\n'
                                                                                   '              return '
                                                                                   "subprocess.check_output(['git','-C',str(root),*args],timeout=10)\n"
                                                                                   '          def '
                                                                                   'require(good,message):\n'
                                                                                   '              if not good: '
                                                                                   'raise ValueError(message)\n'
                                                                                   '          '
                                                                                   'require(target==root/rel '
                                                                                   'and '
                                                                                   "git('rev-parse','HEAD').decode().strip()==baseline "
                                                                                   'and not '
                                                                                   "git('status','--porcelain','--untracked-files=all'), "
                                                                                   "'exact clean Auth producer "
                                                                                   "before audit overlay')\n"
                                                                                   '          '
                                                                                   'before=target.read_bytes()\n'
                                                                                   "          anchor=b'    "
                                                                                   '<PackageReference '
                                                                                   'Include="Microsoft.AspNetCore.Authentication.JwtBearer" '
                                                                                   'Version="10.0.12" />\\n\'\n'
                                                                                   "          reference=b'    "
                                                                                   '<PackageReference '
                                                                                   'Include="Microsoft.Bcl.Cryptography" '
                                                                                   'Version="10.0.16" />\\n\'\n'
                                                                                   '          digest=lambda '
                                                                                   'b:hashlib.sha256(b).hexdigest()\n'
                                                                                   '          '
                                                                                   "require(digest(before)=='63c5c09375663419c3b1d5555ce66c8705f1c91bda08f12eaf8e72ea2fe0e54a' "
                                                                                   'and '
                                                                                   'before.count(anchor)==1 '
                                                                                   'and reference not in '
                                                                                   "before, 'exact frozen "
                                                                                   "Infrastructure bytes')\n"
                                                                                   '          '
                                                                                   'after=before.replace(anchor,reference+anchor,1)\n'
                                                                                   '          '
                                                                                   "require(digest(after)=='8a9dffa465b39bc7107ef28e88c2fe82789134a03f2f91b698df900ad7b8b348' "
                                                                                   'and '
                                                                                   "after.replace(reference,b'',1)==before, "
                                                                                   "'exact one-package "
                                                                                   "Infrastructure delta')\n"
                                                                                   '          '
                                                                                   "require(any(x.get('Include')=='Microsoft.Bcl.Cryptography' "
                                                                                   'and '
                                                                                   "x.get('Version')=='10.0.16' "
                                                                                   'for x in '
                                                                                   "ET.fromstring(after).iter('PackageReference')), "
                                                                                   "'valid direct package "
                                                                                   "reference')\n"
                                                                                   '          '
                                                                                   'target.write_bytes(after)\n'
                                                                                   '          '
                                                                                   "require(git('diff','--numstat','HEAD').decode().strip()==f'1\\t0\\t{rel.as_posix()}' "
                                                                                   'and not '
                                                                                   "git('diff','--cached','--name-only'),'only "
                                                                                   'the scoped package '
                                                                                   "changed')\n"
                                                                                   '          '
                                                                                   "Path('auth-program-results/audited-auth-infrastructure.json').write_text(json.dumps({'frozenAuth':baseline,'path':rel.as_posix(),'beforeSha256':digest(before),'afterSha256':digest(after)},sort_keys=True)+'\\n')\n"
                                                                                   '          PYTHON\n'},
                                                                         {'startLine': 81,
                                                                          'oldLineCount': 1,
                                                                          'before': '          name: '
                                                                                    'procurement-auth-program-${{ '
                                                                                    'github.sha }}\n',
                                                                          'after': '          name: '
                                                                                   'procurement-auth-audited-defaults-${{ '
                                                                                   'github.sha }}\n'}],
                                                               'postimage': {'bytes': 7150,
                                                                             'sha256': '11cc8d6a87dd84df87b52b570f57830c3223cb80d7baf778252b053be3413d66',
                                                                             'gitBlob': '7b8ef5bda024089ef7ac24e667d5d954f7bb7190'}},
 '.github/workflows/procurement-supplier-address-causal-validation.yml': {'archive': {'archive': 'scripts/dependency-predecessors/audited-procurement-supplier-address-causal-validation-original.bin',
                                                                                      'bytes': 5018,
                                                                                      'sha256': '1631f3c161b4e5c982107db1c5685f7cf9c1ec2298ebac87b3b3d6591ecbcb93',
                                                                                      'gitBlob': 'bb72c837b0c9f9e0f16e7e61167218313b1c867f'},
                                                                          'edits': [{'startLine': 44,
                                                                                     'oldLineCount': 1,
                                                                                     'before': '          ref: '
                                                                                               'ecb05cbbd68717e415f69df2ac488c1d323b1da3\n',
                                                                                     'after': '          ref: '
                                                                                              '2ae77236d9c61dbe25b77693e5fd46e9c1867b65\n'
                                                                                              '          '
                                                                                              'fetch-depth: '
                                                                                              '2\n'},
                                                                                    {'startLine': 57,
                                                                                     'oldLineCount': 1,
                                                                                     'before': '          '
                                                                                               'dotnet-version: '
                                                                                               '10.0.x\n',
                                                                                     'after': '          '
                                                                                              'dotnet-version: '
                                                                                              '|\n'
                                                                                              '            '
                                                                                              '10.0.x\n'
                                                                                              '            '
                                                                                              '11.0.101\n'
                                                                                              '      - name: '
                                                                                              'Require exact '
                                                                                              'SDK and audited '
                                                                                              'shared producer '
                                                                                              'before either '
                                                                                              'restore\n'
                                                                                              '        run: |\n'
                                                                                              '          test '
                                                                                              '"$(dotnet '
                                                                                              '--version)" = '
                                                                                              '11.0.101\n'
                                                                                              '          '
                                                                                              'dotnet '
                                                                                              '--list-runtimes '
                                                                                              '| grep -F '
                                                                                              "'Microsoft.NETCore.App "
                                                                                              "10.0.'\n"
                                                                                              '          '
                                                                                              'dotnet '
                                                                                              '--list-runtimes '
                                                                                              '| grep -F '
                                                                                              "'Microsoft.AspNetCore.App "
                                                                                              "10.0.'\n"
                                                                                              '          '
                                                                                              'dotnet '
                                                                                              '--list-runtimes '
                                                                                              '| grep -F '
                                                                                              "'Microsoft.NETCore.App "
                                                                                              "11.0.1 '\n"
                                                                                              '          '
                                                                                              'dotnet '
                                                                                              '--list-runtimes '
                                                                                              '| grep -F '
                                                                                              "'Microsoft.AspNetCore.App "
                                                                                              "11.0.1 '\n"
                                                                                              '          mkdir '
                                                                                              '-p '
                                                                                              'address-causal-results\n'
                                                                                              '          '
                                                                                              'python3 -B '
                                                                                              'scripts/verify_supplier_defaults_input.py '
                                                                                              '.dependencies/Legacy.Maliev.ServiceDefaults '
                                                                                              '> '
                                                                                              'address-causal-results/audited-defaults-provenance.txt\n'},
                                                                                    {'startLine': 96,
                                                                                     'oldLineCount': 1,
                                                                                     'before': '          '
                                                                                               'name: '
                                                                                               'procurement-supplier-address-causal-${{ '
                                                                                               'github.sha '
                                                                                               '}}\n',
                                                                                     'after': '          name: '
                                                                                              'procurement-supplier-address-audited-defaults-${{ '
                                                                                              'github.sha '
                                                                                              '}}\n'}],
                                                                          'postimage': {'bytes': 5741,
                                                                                        'sha256': '8b177ec0c925918559ab29cfb7b592d80c8926e4cccc83f73002fee37bdc6d81',
                                                                                        'gitBlob': '6c4f631cc7ae2daba3388f3f6252b203aff82ad9'}}}
_canonical_audited_profile_prior = expected_profile
_canonical_audited_transform_prior = transformed
need(not set(_canonical_audited_workflows).intersection(set(TRANSFORMS) | set(ARCHIVES)),
     'new canonical validation workflow archive roster')
for _name, _binding in _canonical_audited_workflows.items():
    need(all(_binding['archive'][k] == ORIGINAL[_name][k] for k in ('bytes', 'sha256', 'gitBlob')),
         'exact canonical workflow predecessor: ' + _name)
    ARCHIVES[_name] = _binding['archive']
    TRANSFORMS[_name] = _binding['edits']

def transformed(root, name):
    current = _canonical_audited_transform_prior(root, name)
    if name in _canonical_audited_workflows:
        need(same(record(current), _canonical_audited_workflows[name]['postimage']),
             'exact canonical audited successor: ' + name)
    return current

def expected_profile(root):
    profile = _canonical_audited_profile_prior(root)
    profile['schemaVersion'] = 18
    profile['canonicalAuditedValidation'] = {
        'previousProfileGitBlob': '581b7a5379a63271129b70f674bc0f688a0142de',
        'affectedWorkflows': sorted(_canonical_audited_workflows),
        'auditSuppressed': False,
        'publishChanged': False,
    }
    return profile

CONTROL_SHA256 = '1cb5eb5728b419483497795655f8209719f4ab56cecf7b8d4020c3866e02209a'


# Audit-specific structural contract, layered over the immutable central source.
# This pin is a public Git blob object ID, not an authentication credential.
_AUDITED_WORKFLOW_CONTRACT_GIT_BLOB_POSTIMAGE = '2c6233069a501d5061e51cf481adc6456bf8b35c'
_audited_auth_contract_transform_prior = transformed
_audited_auth_contract_profile_prior = expected_profile
_audited_auth_contract_edits = [{'after': '        var auditedDefaults = !historicalFixture && steps.Length == 13\n'
           '            && steps[5].Children.TryGetValue(new YamlScalarNode("name"), out var auditedStepName)\n'
           '            && auditedStepName is YamlScalarNode { Value: "Check out only the audited dependency '
           'successor" };\n'
           '        if (auditedDefaults)\n'
           '        {\n'
           '            if (ReadScalar(job, "timeout-minutes") != "30")\n'
           '                throw new InvalidOperationException("Audited Auth join must retain the bounded '
           'deadline.");\n'
           '            ValidateAuditedAuthDefaultsOverlay(steps[5], steps[8], steps[9]);\n'
           '        }\n'
           '        else if (steps.Length == 13)\n',
  'before': '        if (steps.Length == 13)\n',
  'oldLineCount': 1,
  'startLine': 351},
 {'after': '        var checkouts = steps.Where(step => (!auditedDefaults || !ReferenceEquals(step, steps[5]))\n'
           '            && step.Children.TryGetValue(new YamlScalarNode("with"), out var node)\n',
  'before': '        var checkouts = steps.Where(step => step.Children.TryGetValue(new YamlScalarNode("with"), '
            'out var node)\n',
  'oldLineCount': 1,
  'startLine': 368},
 {'after': '\n'
           '    private static void ValidateAuditedAuthDefaultsOverlay(YamlMappingNode checkout, YamlMappingNode '
           'swap, YamlMappingNode patch)\n'
           '    {\n'
           '        RequireExactKeys(checkout, "name", "uses", "with");\n'
           '        RequireValue(checkout, "uses", "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1");\n'
           '        var settings = (YamlMappingNode)ReadNode(checkout, "with");\n'
           '        RequireExactKeys(settings, "repository", "ref", "fetch-depth", "path", '
           '"persist-credentials");\n'
           '        RequireValue(settings, "repository", "MALIEV-Co-Ltd/Legacy.Maliev.ServiceDefaults");\n'
           '        RequireValue(settings, "ref", "2ae77236d9c61dbe25b77693e5fd46e9c1867b65");\n'
           '        RequireValue(settings, "fetch-depth", "2");\n'
           '        RequireValue(settings, "path", ".joined-audited-defaults");\n'
           '        RequireValue(settings, "persist-credentials", "false");\n'
           '        VerifyReviewedRun(swap, "Substitute exactly the audited package-only checkout for '
           'validation", "1351E5181663145C3BB037464871CF832A7B2EBDB7F8E144CAE25DD9EB5E9C1A");\n'
           '        VerifyReviewedRun(patch, "Apply the exact reviewed Auth Infrastructure package overlay", '
           '"981473443EB5EA90A109FDD8B7D13F5C6325283BA753B375A9FCC5094AA97C24");\n'
           '\n'
           '        static void RequireExactKeys(YamlMappingNode node, params string[] keys)\n'
           '        {\n'
           '            if (node.Children.Count != keys.Length || keys.Any(key => !node.Children.ContainsKey(new '
           'YamlScalarNode(key))))\n'
           '                throw new InvalidOperationException("Audited Auth steps must retain only reviewed '
           'properties.");\n'
           '        }\n'
           '\n'
           '        static void RequireValue(YamlMappingNode node, string key, string expected)\n'
           '        {\n'
           '            if (!node.Children.TryGetValue(new YamlScalarNode(key), out var actual)\n'
           '                || actual is not YamlScalarNode scalar || scalar.Value != expected)\n'
           '                throw new InvalidOperationException($"Audited Auth step changed \'{key}\'.");\n'
           '        }\n'
           '\n'
           '        static void VerifyReviewedRun(YamlMappingNode node, string name, string expectedHash)\n'
           '        {\n'
           '            RequireExactKeys(node, "name", "run");\n'
           '            RequireValue(node, "name", name);\n'
           '            var command = ReadScalar(node, "run").Replace("\\r\\n", "\\n", '
           "StringComparison.Ordinal).TrimEnd('\\n');\n"
           '            var hash = '
           'Convert.ToHexString(System.Security.Cryptography.SHA256.HashData(System.Text.Encoding.UTF8.GetBytes(command)));\n'
           '            if (hash != expectedHash)\n'
           '                throw new InvalidOperationException("Audited Auth commands differ from the reviewed '
           'exact input.");\n'
           '        }\n'
           '    }\n'
           '\n'
           '    [Theory]\n'
           '    [InlineData("ref: 2ae77236d9c61dbe25b77693e5fd46e9c1867b65", "ref: main")]\n'
           '    [InlineData("path: .joined-audited-defaults", "path: .joined-audited-defaults\\n          token: '
           'unreviewed")]\n'
           '    [InlineData("mkdir -p auth-program-results", "mkdir -p different-results")]\n'
           '    [InlineData("exact one-package Infrastructure delta", "unreviewed overlay")]\n'
           '    public void ActualAuthProgramJoin_RejectsUnreviewedAuditedOverlayChanges(string original, string '
           'replacement)\n'
           '    {\n'
           '        var source = File.ReadAllText(FindRepositoryFile(".github", "workflows", '
           '"procurement-auth-program-validation.yml"));\n'
           '        Assert.Contains(original, source, StringComparison.Ordinal);\n'
           '        Assert.Throws<InvalidOperationException>(() => '
           'ValidateAuthProgramJoin(source.Replace(original, replacement, StringComparison.Ordinal)));\n'
           '    }\n',
  'before': '',
  'oldLineCount': 0,
  'startLine': 394}]

def transformed(root, name):
    prior = _audited_auth_contract_transform_prior(root, name)
    if name != _CENTRAL_CONTRACT:
        return prior
    need(blob_bytes(prior) == _CENTRAL_CONTRACT_CURRENT, 'preserve exact central Auth workflow contract')
    lines = prior.splitlines(keepends=True)
    for edit in reversed(_audited_auth_contract_edits):
        at = edit['startLine'] - 1
        end = at + edit['oldLineCount']
        need(b''.join(lines[at:end]) == edit['before'].encode(), 'exact audited Auth contract edit preimage')
        lines[at:end] = [edit['after'].encode()]
    successor = b''.join(lines)
    need(blob_bytes(successor) == _AUDITED_WORKFLOW_CONTRACT_GIT_BLOB_POSTIMAGE, 'exact audited Auth contract successor')
    return successor

def expected_profile(root):
    result = _audited_auth_contract_profile_prior(root)
    result['schemaVersion'] = 19
    result['auditedAuthWorkflowContract'] = dict(
        previousProfileGitBlob='a04b8cf267c2bb8cf4dbb2f21f801fa2202a2022',
        previousContractGitBlob=_CENTRAL_CONTRACT_CURRENT,
        currentContractGitBlob=_AUDITED_WORKFLOW_CONTRACT_GIT_BLOB_POSTIMAGE,
        auditSuppressed=False,
        publishChanged=False)
    return result

CONTROL_SHA256 = '38d267f4f2283dd8690253dea3575b775258fb294f61dbd239362b3c9be55ac3'

# Security-only test project update for GHSA-r5w3-c3gf-w53h.
# Preserve every historical archive and grant, including the MVC predecessor.
_TEST_YAML_CURRENT = 'f2f199170f7232732affadaaf59cb2323f55a639'
_test_yaml_security_previous_transform = transformed
_test_yaml_security_previous_profile = expected_profile
_test_yaml_original, _test_yaml_native = _net11_consumer_map_successor[_NET11_GUARD_TEST_PROJECT]
need(_test_yaml_native == _TEST_MVC_CURRENT, 'exact native Tests YamlDotNet predecessor')
_net11_consumer_map_successor[_NET11_GUARD_TEST_PROJECT] = (_test_yaml_original, _TEST_YAML_CURRENT)

def transformed(root, name):
    previous = _test_yaml_security_previous_transform(root, name)
    if name != _NET11_GUARD_TEST_PROJECT:
        return previous
    before = b'    <PackageReference Include="YamlDotNet" Version="16.3.0" />\n'
    after = b'    <PackageReference Include="YamlDotNet" Version="18.1.2" />\n'
    need(blob_bytes(previous) == _TEST_MVC_CURRENT and previous.count(before) == 1,
         'exact Tests YamlDotNet security preimage')
    current = previous.replace(before, after, 1)
    need(blob_bytes(current) == _TEST_YAML_CURRENT, 'exact Tests YamlDotNet security postimage')
    return current

def expected_profile(root):
    active = _test_yaml_security_previous_profile(root)
    active['schemaVersion'] = 20
    active['testYamlSecuritySuccessor'] = dict(
        previousProfileGitBlob='5ecd54baa8c50ec1675a5f3ab71b4ef56ae8765f',
        advisory='GHSA-r5w3-c3gf-w53h', path=_NET11_GUARD_TEST_PROJECT,
        previousGitBlob=_TEST_MVC_CURRENT, currentGitBlob=_TEST_YAML_CURRENT,
        auditSuppressed=False, publishChanged=False)
    return active

need(CONTROL_SHA256 == '38d267f4f2283dd8690253dea3575b775258fb294f61dbd239362b3c9be55ac3',
     'retain exact prior controls')
CONTROL_SHA256 = '8d7ad4ca1d9326e8b841bcdc9d06b5aa0bcdd29643f51d2a31e24b7127ab331b'

# Build an immutable historical witness with only its vulnerable test-only
# package temporarily serviced. Never alter production source or frozen Git bytes.
_YAML_BASELINE_PROJECT_BLOBS = {
    '95d5b212b64f56ba3dfdfe4abe05b18110fc248d': '1d196cdd5f9421fbf99623a59ca3c2db549706b8',
    '0c0f622d07a03c7bd5dcbb731d3b8afa07b1fbc4': '69b4ebf74c1a85d0949321360e81105db0f671a6',
    '44c79ed24c142883563e037bbb5be724ea87322a': '69b4ebf74c1a85d0949321360e81105db0f671a6',
    '9005cfbae5e5ef2b5e4267d1700b343256e7a821': '69b4ebf74c1a85d0949321360e81105db0f671a6',
    '665f796eab8a6eea37fd1189d3c0821fc1dc5fa9': '69b4ebf74c1a85d0949321360e81105db0f671a6',
    'e8850889cb81b5bdf5bac5fdd1c55f2ed08cae8d': '69b4ebf74c1a85d0949321360e81105db0f671a6',
    '1ab8e59d4941ba9caad9c50ca67ad54b2ddf6b79': '69b4ebf74c1a85d0949321360e81105db0f671a6',
}

def baseline_yaml_overlay_bytes(raw, head):
    expected = _YAML_BASELINE_PROJECT_BLOBS.get(head)
    need(expected is not None and blob_bytes(raw) == expected, 'exact historical test project identity')
    before = b'    <PackageReference Include="YamlDotNet" Version="16.3.0" />\n'
    after = b'    <PackageReference Include="YamlDotNet" Version="18.1.2" />\n'
    need(raw.count(before) == 1, 'exact historical YamlDotNet preimage')
    result = raw.replace(before, after, 1)
    need(result.replace(after, before, 1) == raw, 'reversible historical test package overlay')
    return result

def build_yaml_secured_baseline(root, disable_servers=False):
    root = Path(root).resolve()
    name = _NET11_GUARD_TEST_PROJECT
    head = metadata_git(root, 'rev-parse', 'HEAD').decode().strip()
    raw = read(root, name)
    need(raw == metadata_git(root, 'show', head + ':' + name), 'untouched historical test project')
    need(not metadata_git(root, 'diff', '--name-only') and not metadata_git(root, 'diff', '--cached', '--name-only'),
         'historical tracked source untouched before validation overlay')
    patched = baseline_yaml_overlay_bytes(raw, head)
    path = root / name
    common = ['-p:UseLocalMalievDependencies=true']
    restore = ['dotnet', 'restore', 'Legacy.Maliev.ProcurementService.slnx'] + common
    build = ['dotnet', 'build', 'Legacy.Maliev.ProcurementService.slnx', '--configuration', 'Release', '--no-restore']
    if disable_servers: build.append('--disable-build-servers')
    build += ['-warnaserror'] + common
    try:
        path.write_bytes(patched)
        need(read(root, name) == patched, 'verified temporary test package overlay')
        subprocess.run(restore, cwd=root, check=True)
        assets = path.parent / 'obj' / 'project.assets.json'
        need(assets.is_file() and not assets.is_symlink() and assets.stat().st_size <= 32 * 1024 * 1024,
             'bounded resolved baseline package assets')
        libraries = parse(assets.read_bytes())['libraries']
        yaml_packages = [key for key in libraries if key.split('/',1)[0].lower() == 'yamldotnet']
        need(yaml_packages == ['YamlDotNet/18.1.2'], 'exact resolved YamlDotNet security pin')
        print(json.dumps({'baselineHead':head,'originalProject':blob_bytes(raw),'validationProject':blob_bytes(patched),
                          'resolvedYamlDotNet':'18.1.2','auditSuppressed':False},sort_keys=True))
        subprocess.run(build, cwd=root, check=True)
        need(read(root, name) == patched, 'temporary package pin remained exact through build')
    finally:
        path.write_bytes(raw)
        need(read(root, name) == raw, 'restore exact historical project bytes')
        need(not metadata_git(root, 'diff', '--name-only') and not metadata_git(root, 'diff', '--cached', '--name-only'),
             'historical tracked source restored after validation')


CONTROL_SHA256 = '917a1a573983b8f7d54f9192770f92405735462c4ea07b5831e8d24d184f2bb8'


# One security-only build-step substitution per known historical validation lane.
_yaml_baseline_workflows = {'.github/workflows/procurement-file-metadata-binding.yml': {'after': b'          python3 -B "$GITHUB_WORKSP'
                                                                      b'ACE/scripts/procurement_dependency_c'
                                                                      b'onsumer.py" --build-yaml-secured-bas'
                                                                      b'eline\n',
                                                             'before': b'          dotnet restore Legacy.Mali'
                                                                       b'ev.ProcurementService.slnx -p:UseLoc'
                                                                       b'alMalievDependencies=true\n      '
                                                                       b'    dotnet build Legacy.Maliev.Procu'
                                                                       b'rementService.slnx --configuration R'
                                                                       b'elease --no-restore -warnaserror -p:'
                                                                       b'UseLocalMalievDependencies=true\n',
                                                             'current': '313101ceb17e63881da87cf9db9d1ce121dd669a',
                                                             'prior': 'c3147c9c8814c2ca16001653ab9ccb8b9ed31451'},
 '.github/workflows/procurement-header-ignored-fields.yml': {'after': b'          python3 -B "$GITHUB_WORKSP'
                                                                      b'ACE/scripts/procurement_dependency_c'
                                                                      b'onsumer.py" --build-yaml-secured-bas'
                                                                      b'eline --disable-build-servers\n',
                                                             'before': b'          dotnet restore Legacy.Mali'
                                                                       b'ev.ProcurementService.slnx -p:UseLoc'
                                                                       b'alMalievDependencies=true\n      '
                                                                       b'    dotnet build Legacy.Maliev.Procu'
                                                                       b'rementService.slnx --configuration R'
                                                                       b'elease --no-restore --disable-build-'
                                                                       b'servers -warnaserror -p:UseLocalMali'
                                                                       b'evDependencies=true\n',
                                                             'current': '92d93ecc9d1d8f64ab79af1f0eded367c58a589a',
                                                             'prior': '1b18db1f18270720ab5b6c2d4867d275dcd38fdc'},
 '.github/workflows/procurement-metadata-identity.yml': {'after': b'          python3 -B "$GITHUB_WORKSPACE/'
                                                                  b'scripts/procurement_dependency_consumer.'
                                                                  b'py" --build-yaml-secured-baseline --disa'
                                                                  b'ble-build-servers\n',
                                                         'before': b'          dotnet restore Legacy.Maliev.P'
                                                                   b'rocurementService.slnx -p:UseLocalMaliev'
                                                                   b'Dependencies=true\n          dotnet b'
                                                                   b'uild Legacy.Maliev.ProcurementService.sl'
                                                                   b'nx --configuration Release --no-restore '
                                                                   b'--disable-build-servers -warnaserror -p:'
                                                                   b'UseLocalMalievDependencies=true\n',
                                                         'current': 'd0e97077a2d0800342aaa782fd3998a2fd6c15be',
                                                         'prior': 'f8da8fcf24898609599bf0a2904d9841eb47acb2'},
 '.github/workflows/procurement-metadata-ignored-audits.yml': {'after': b'          python3 -B "$GITHUB_WO'
                                                                        b'RKSPACE/scripts/procurement_depe'
                                                                        b'ndency_consumer.py" --build-yaml'
                                                                        b'-secured-baseline --disable-buil'
                                                                        b'd-servers\n',
                                                               'before': b'          dotnet restore Legacy.'
                                                                         b'Maliev.ProcurementService.slnx -'
                                                                         b'p:UseLocalMalievDependencies=tru'
                                                                         b'e\n          dotnet build Legacy.'
                                                                         b'Maliev.ProcurementService.slnx -'
                                                                         b'-configuration Release --no-rest'
                                                                         b'ore --disable-build-servers -war'
                                                                         b'naserror -p:UseLocalMalievDepend'
                                                                         b'encies=true\n',
                                                               'current': '81f6b79b1dd427cf02ccfcc536a73aaa125bc580',
                                                               'prior': 'adb2ca9e4cce427aed5c92dc4fd2dbd6e5729522'},
 '.github/workflows/procurement-supplier-address-audited-defaults.yml': {'after': b'          python3 -B "$G'
                                                                                  b'ITHUB_WORKSPACE/scripts/'
                                                                                  b'procurement_dependency_c'
                                                                                  b'onsumer.py" --build-yaml'
                                                                                  b'-secured-baseline\n',
                                                                         'before': b'          dotnet restore'
                                                                                   b' Legacy.Maliev.Procureme'
                                                                                   b'ntService.slnx -p:UseLoc'
                                                                                   b'alMalievDependencies=tru'
                                                                                   b'e\n          dotnet b'
                                                                                   b'uild Legacy.Maliev.Procu'
                                                                                   b'rementService.slnx --con'
                                                                                   b'figuration Release --no-'
                                                                                   b'restore -warnaserror -p:'
                                                                                   b'UseLocalMalievDependenci'
                                                                                   b'es=true\n',
                                                                         'current': '91a9990a11c24e4fe4a327b4c6f530bd588db770',
                                                                         'prior': '18f2d25f5b7d06a45854d445483980999b434261'},
 '.github/workflows/procurement-supplier-address-causal-validation.yml': {'after': b'          python3 -B "$G'
                                                                                   b'ITHUB_WORKSPACE/scripts/'
                                                                                   b'procurement_dependency_c'
                                                                                   b'onsumer.py" --build-yaml'
                                                                                   b'-secured-baseline\n',
                                                                          'before': b'          dotnet res'
                                                                                    b'tore Legacy.Maliev.P'
                                                                                    b'rocurementService.sl'
                                                                                    b'nx -p:UseLocalMaliev'
                                                                                    b'Dependencies=true\n  '
                                                                                    b'        dotnet build'
                                                                                    b' Legacy.Maliev.Procu'
                                                                                    b'rementService.slnx -'
                                                                                    b'-configuration Relea'
                                                                                    b'se --no-restore -war'
                                                                                    b'naserror -p:UseLocal'
                                                                                    b'MalievDependencies=t'
                                                                                    b'rue\n',
                                                                          'current': 'd3c0e74b4d75029aac333c3a0ca04da5df37c8ab',
                                                                          'prior': '6c4f631cc7ae2daba3388f3f6252b203aff82ad9'},
 '.github/workflows/procurement-supplier-identity.yml': {'after': b'          python3 -B "$GITHUB_WORKSPACE/'
                                                                  b'scripts/procurement_dependency_consumer.'
                                                                  b'py" --build-yaml-secured-baseline\n',
                                                         'before': b'          dotnet restore Legacy.Maliev.P'
                                                                   b'rocurementService.slnx -p:UseLocalMaliev'
                                                                   b'Dependencies=true\n          dotnet b'
                                                                   b'uild Legacy.Maliev.ProcurementService.sl'
                                                                   b'nx --configuration Release --no-restore '
                                                                   b'-warnaserror -p:UseLocalMalievDependenci'
                                                                   b'es=true\n',
                                                         'current': 'ef8cdd9171c8449e2ec2f07b1deae76ae3b64033',
                                                         'prior': '68ec1e3751d454d13f6b0ed6edbb95fdd454b94a'},
 '.github/workflows/procurement-supplier-ignored-audits.yml': {'after': b'          python3 -B "$GITHUB_WO'
                                                                        b'RKSPACE/scripts/procurement_depe'
                                                                        b'ndency_consumer.py" --build-yaml'
                                                                        b'-secured-baseline --disable-buil'
                                                                        b'd-servers\n',
                                                               'before': b'          dotnet restore Legacy.'
                                                                         b'Maliev.ProcurementService.slnx -'
                                                                         b'p:UseLocalMalievDependencies=tru'
                                                                         b'e\n          dotnet build Legacy.'
                                                                         b'Maliev.ProcurementService.slnx -'
                                                                         b'-configuration Release --no-rest'
                                                                         b'ore --disable-build-servers -war'
                                                                         b'naserror -p:UseLocalMalievDepend'
                                                                         b'encies=true\n',
                                                               'current': '2f9082cbfc65a9d3a541632aa9a927dec171c918',
                                                               'prior': '786609c62984f8824d0afe13fccd88f448c6b01a'}}
_yaml_baseline_workflow_previous_transform = transformed
_yaml_baseline_workflow_previous_profile = expected_profile
_YAML_BASELINE_AUDITED_WORKFLOW = '.github/workflows/procurement-supplier-address-audited-defaults.yml'
need(_AUDITED_SUPPLIER_VALIDATION[_YAML_BASELINE_AUDITED_WORKFLOW] ==
     _yaml_baseline_workflows[_YAML_BASELINE_AUDITED_WORKFLOW]['prior'],
     'exact prior audited address validation source')
_AUDITED_SUPPLIER_VALIDATION[_YAML_BASELINE_AUDITED_WORKFLOW] = _yaml_baseline_workflows[_YAML_BASELINE_AUDITED_WORKFLOW]['current']

def transformed(root,name):
    old = _yaml_baseline_workflow_previous_transform(root,name)
    row = _yaml_baseline_workflows.get(name)
    if row is None:
        return old
    need(name != _YAML_BASELINE_AUDITED_WORKFLOW and blob_bytes(old) == row['prior'],
         'exact historical validation workflow preimage: '+name)
    # The baseline and candidate build commands can be identical. Identify the
    # unique baseline working-directory block before replacing only that pair.
    needle=b'        run: |\n          export GITHUB_ACTIONS=false\n'+row['before']
    index=old.find(b'        working-directory: .')
    need(index>=0 and old[index:].find(needle)>=0,'exact baseline scope: '+name)
    at=old.index(needle,index)+len(needle)-len(row['before'])
    current=old[:at]+row['after']+old[at+len(row['before']):]
    need(blob_bytes(current)==row['current'],'exact secured baseline workflow postimage: '+name)
    return current

def expected_profile(root):
    active=_yaml_baseline_workflow_previous_profile(root)
    active['schemaVersion']=21
    active['historicalYamlValidationSuccessor']={
        'previousProfileGitBlob':'76c61605b6acabee81d926d9c34e4b0091df218b',
        'advisory':'GHSA-r5w3-c3gf-w53h',
        'baselineProjectBlobs':_YAML_BASELINE_PROJECT_BLOBS,
        'workflowPostimages':[dict(path=name,previousGitBlob=row['prior'],currentGitBlob=row['current'])
                              for name,row in sorted(_yaml_baseline_workflows.items())],
        'auditSuppressed':False,'publishChanged':False,'trackedBaselineRestored':True,
    }
    return active

CONTROL_SHA256 = 'a7dd7c2f4fe04b7f287974df1b383faeadacc8689b51b291f7f02bef6814923c'


# Expand the frozen workflow witness by the four exact native audited-overlay
# negative cases; retain all 28 original identities and their custody checks.
_focused_roster_successor = {'docs/procurement-focused-workflow-contract.json': {'archive': {'archive': 'scripts/dependency-predecessors/focused-28-procurement-focused-workflow-contract.json.bin',
                                                                 'bytes': 8901,
                                                                 'gitBlob': '5e2952e22083adb18d633b5e2e8a781bff3f5936',
                                                                 'sha256': '9be8fd79d5f47fee695dd9ae26f2d6b5953b9cf1cd2cb4ca135aa3ed7de2e697'},
                                                     'edits': [{'after': '  "expectedCases": 32,\n',
                                                                'before': '  "expectedCases": 28,\n',
                                                                'oldLineCount': 1,
                                                                'startLine': 2},
                                                               {'after': '    },\n'
                                                                         '    {\n'
                                                                         '      "name": '
                                                                         '"Legacy.Maliev.ProcurementService.Tests.Workflows.WorkflowContractTests.ActualAuthProgramJoin_RejectsUnreviewedAuditedOverlayChanges(original: '
                                                                         '\\"mkdir -p '
                                                                         'auth-program-results\\", '
                                                                         'replacement: \\"mkdir -p '
                                                                         'different-results\\")",\n'
                                                                         '      "id": '
                                                                         '"018e6657-15c3-8b20-9d48-b1754709d4ca"\n'
                                                                         '    },\n'
                                                                         '    {\n'
                                                                         '      "name": '
                                                                         '"Legacy.Maliev.ProcurementService.Tests.Workflows.WorkflowContractTests.ActualAuthProgramJoin_RejectsUnreviewedAuditedOverlayChanges(original: '
                                                                         '\\"ref: '
                                                                         '2ae77236d9c61dbe25b77693e5fd46e9c1867b65\\", '
                                                                         'replacement: \\"ref: main\\")",\n'
                                                                         '      "id": '
                                                                         '"87c46bbe-7b4a-9d2d-f4ce-eb376ba2f825"\n'
                                                                         '    },\n'
                                                                         '    {\n'
                                                                         '      "name": '
                                                                         '"Legacy.Maliev.ProcurementService.Tests.Workflows.WorkflowContractTests.ActualAuthProgramJoin_RejectsUnreviewedAuditedOverlayChanges(original: '
                                                                         '\\"exact one-package '
                                                                         'Infrastructure delta\\", '
                                                                         'replacement: \\"unreviewed '
                                                                         'overlay\\")",\n'
                                                                         '      "id": '
                                                                         '"6a18e542-7bc3-2a2c-4942-30a6e1bcfca2"\n'
                                                                         '    },\n'
                                                                         '    {\n'
                                                                         '      "name": '
                                                                         '"Legacy.Maliev.ProcurementService.Tests.Workflows.WorkflowContractTests.ActualAuthProgramJoin_RejectsUnreviewedAuditedOverlayChanges(original: '
                                                                         '\\"path: '
                                                                         '.joined-audited-defaults\\", '
                                                                         'replacement: \\"path: '
                                                                         '.joined-audited-defaults\\\\n          '
                                                                         'token: u\\"···)",\n'
                                                                         '      "id": '
                                                                         '"979993fc-3eff-e535-3f19-5faf6ef47d1e"\n',
                                                                'before': '',
                                                                'oldLineCount': 0,
                                                                'startLine': 115},
                                                               {'after': '  "productionEnrollmentProven": '
                                                                         'false,\n'
                                                                         '  "currentRosterHead": '
                                                                         '"0a0770fc4781abe882def9c2d314c40274a4e8f2",\n'
                                                                         '  "nativeRosterEvidence": {\n'
                                                                         '    "run": 51225209817,\n'
                                                                         '    "job": 158224732327,\n'
                                                                         '    "trxSha256": '
                                                                         '"96fadb5d7b423a0ba72eef22fb79506b69b326011cdd8117a72455025f9fe4b3",\n'
                                                                         '    "oldRosterRetained": true\n'
                                                                         '  }\n',
                                                                'before': '  "productionEnrollmentProven": '
                                                                          'false\n',
                                                                'oldLineCount': 1,
                                                                'startLine': 118}],
                                                     'postimage': {'bytes': 10409,
                                                                   'gitBlob': 'f6f0c89755b8ce5bd7f4afff22b14166805338ee',
                                                                   'sha256': '8fafe2aebde8287e1b56a5f7f580ea091d793c78b24cfe950a011bba6c9802b8'}},
 'scripts/test_focused_workflow_results.py': {'archive': {'archive': 'scripts/dependency-predecessors/focused-28-test_focused_workflow_results.py.bin',
                                                          'bytes': 12649,
                                                          'gitBlob': '83e45737d20ae821d6d3e57cce80d0b863431cba',
                                                          'sha256': 'f852b3fd701ebf6df9fb0dcb67efb99b6b920dbaede94e37a0957bf198465679'},
                                              'edits': [{'after': '        ET.SubElement(summary, '
                                                                  '"Counters", total="32", executed="32", '
                                                                  'passed="32", **counters)\n',
                                                         'before': '        ET.SubElement(summary, '
                                                                   '"Counters", total="28", executed="28", '
                                                                   'passed="28", **counters)\n',
                                                         'oldLineCount': 1,
                                                         'startLine': 29},
                                                        {'after': '        self.assertEqual(32, '
                                                                  'self.check()["passed"])\n',
                                                         'before': '        self.assertEqual(28, '
                                                                   'self.check()["passed"])\n',
                                                         'oldLineCount': 1,
                                                         'startLine': 47},
                                                        {'after': '                '
                                                                  'self.document.find("./ResultSummary/Counters").set("total", '
                                                                  '"31")\n'
                                                                  '                '
                                                                  'self.document.find("./ResultSummary/Counters").set("executed", '
                                                                  '"31")\n'
                                                                  '                '
                                                                  'self.document.find("./ResultSummary/Counters").set("passed", '
                                                                  '"31")\n',
                                                         'before': '                '
                                                                   'self.document.find("./ResultSummary/Counters").set("total", '
                                                                   '"27")\n'
                                                                   '                '
                                                                   'self.document.find("./ResultSummary/Counters").set("executed", '
                                                                   '"27")\n'
                                                                   '                '
                                                                   'self.document.find("./ResultSummary/Counters").set("passed", '
                                                                   '"27")\n',
                                                         'oldLineCount': 3,
                                                         'startLine': 122},
                                                        {'after': '            '
                                                                  'self.document.find("./ResultSummary/Counters").set(key, '
                                                                  '"33")\n',
                                                         'before': '            '
                                                                   'self.document.find("./ResultSummary/Counters").set(key, '
                                                                   '"29")\n',
                                                         'oldLineCount': 1,
                                                         'startLine': 135}],
                                              'postimage': {'bytes': 12649,
                                                            'gitBlob': 'a2c738f8820a49e6c669d2f569d5b2b20e2d98f2',
                                                            'sha256': 'db63f747395ec218fb20d1b51fdd904b3c2b88a9f2ba77199c6361f51298e083'}},
 'scripts/verify-focused-workflow-results.py': {'archive': {'archive': 'scripts/dependency-predecessors/focused-28-verify-focused-workflow-results.py.bin',
                                                            'bytes': 5775,
                                                            'gitBlob': '4ee7a1337d00fb8db29ca20af80911cd48460335',
                                                            'sha256': '7e4aadc17a6fa4b48eee9cf39ea7c5c8edf55fbb11746f7db74d74bc40b9b819'},
                                                'edits': [{'after': '"""Require the separately executed, '
                                                                    'frozen 32 workflow regressions and raw '
                                                                    'evidence."""\n',
                                                           'before': '"""Require the separately executed, '
                                                                     'frozen 28 workflow regressions and raw '
                                                                     'evidence."""\n',
                                                           'oldLineCount': 1,
                                                           'startLine': 1},
                                                          {'after': '    if manifest["expectedCases"] != 32 '
                                                                    'or len(expected) != 32 or '
                                                                    'len(manifest["cases"]) != 32:\n'
                                                                    '        raise ValueError("The reviewed '
                                                                    'focused roster must contain exactly 32 '
                                                                    'distinct identities.")\n',
                                                           'before': '    if manifest["expectedCases"] != 28 '
                                                                     'or len(expected) != 28 or '
                                                                     'len(manifest["cases"]) != 28:\n'
                                                                     '        raise ValueError("The reviewed '
                                                                     'focused roster must contain exactly 28 '
                                                                     'distinct identities.")\n',
                                                           'oldLineCount': 2,
                                                           'startLine': 12},
                                                          {'after': '        if len(rows) != 32 or '
                                                                    'len(list(run.iter(namespace + name))) '
                                                                    '!= 32:\n',
                                                           'before': '        if len(rows) != 28 or '
                                                                     'len(list(run.iter(namespace + name))) '
                                                                     '!= 28:\n',
                                                           'oldLineCount': 1,
                                                           'startLine': 44},
                                                          {'after': '    required_counters = {"total": "32", '
                                                                    '"executed": "32", "passed": "32",\n',
                                                           'before': '    required_counters = {"total": '
                                                                     '"28", "executed": "28", "passed": '
                                                                     '"28",\n',
                                                           'oldLineCount': 1,
                                                           'startLine': 48},
                                                          {'after': '        raise ValueError("All 16 '
                                                                    'focused counters must report exactly 32 '
                                                                    'passed and no adverse outcome.")\n'
                                                                    '    if len(list(run.iter(namespace + '
                                                                    '"Execution"))) != 32:\n',
                                                           'before': '        raise ValueError("All 16 '
                                                                     'focused counters must report exactly '
                                                                     '28 passed and no adverse outcome.")\n'
                                                                     '    if len(list(run.iter(namespace + '
                                                                     '"Execution"))) != 28:\n',
                                                           'oldLineCount': 2,
                                                           'startLine': 51},
                                                          {'after': '    if len(defs) != 32 or len(joins) != '
                                                                    '32:\n',
                                                           'before': '    if len(defs) != 28 or len(joins) '
                                                                     '!= 28:\n',
                                                           'oldLineCount': 1,
                                                           'startLine': 56},
                                                          {'after': '    proof = {"passed": 32, "failed": 0, '
                                                                    '"skipped": 0, "strictTrxJoins": True,\n',
                                                           'before': '    proof = {"passed": 28, "failed": '
                                                                     '0, "skipped": 0, "strictTrxJoins": '
                                                                     'True,\n',
                                                           'oldLineCount': 1,
                                                           'startLine': 85}],
                                                'postimage': {'bytes': 5775,
                                                              'gitBlob': '127228916aad4a73d140eed8ef91c0b12b123222',
                                                              'sha256': 'aed6aefbb88e93358d982caf748e3a362a6b2936f0177319be3d4aca9b3e09bd'}}}
_focused_roster_previous_transform = transformed
_focused_roster_previous_profile = expected_profile
need(not set(_focused_roster_successor).intersection(ARCHIVES), 'distinct historical focused roster archives')
for name,row in _focused_roster_successor.items():
    need(all(row['archive'][key] == ORIGINAL[name][key] for key in ('bytes','sha256','gitBlob')),
         'exact original focused evidence roster: '+name)
    ARCHIVES[name] = row['archive']
    TRANSFORMS[name] = row['edits']

def transformed(root,name):
    current = _focused_roster_previous_transform(root,name)
    if name in _focused_roster_successor:
        need(same(record(current),_focused_roster_successor[name]['postimage']),
             'exact 32-case focused roster successor: '+name)
    return current

def expected_profile(root):
    active=_focused_roster_previous_profile(root)
    active['schemaVersion']=22
    active['focusedRosterSuccessor']={
        'previousProfileGitBlob':'76c61605b6acabee81d926d9c34e4b0091df218b',
        'sourceHead':'0a0770fc4781abe882def9c2d314c40274a4e8f2',
        'hostedRun':51225209817,'hostedJob':158224732327,
        'trxSha256':'96fadb5d7b423a0ba72eef22fb79506b69b326011cdd8117a72455025f9fe4b3',
        'previousCases':28,'currentCases':32,'productionEnrollmentProven':False,
    }
    return active

CONTROL_SHA256 = 'ef5aaa50f103fccf49e2e1e87f6a7f70f1904c67cce4934b519fbb2b4aa175ee'


# A separately reviewed C# structural-contract successor. The old source is
# indispensable to the exact historical Git tree; admit only the fixed line
# replacements and exact candidate bytes, never a resealed historical map.
_SUPPLIER_CAUSAL_TEST = 'Legacy.Maliev.ProcurementService.Tests/Workflows/SupplierAddressCausalWorkflowTests.cs'
_supplier_causal_test_successor = {'archive': {'archive': 'scripts/dependency-predecessors/supplier-address-causal-workflow-tests-original.bin',
             'bytes': 8463,
             'sha256': 'a7de20c862739e50d9428d2fbea5ad60cb20902a301e37c6b3088b1f8bc49165',
             'gitBlob': '9310e8d97698f895b6c85944cd869e7d83145880'},
 'edits': [{'startLine': 8,
            'oldLineCount': 0,
            'before': '',
            'after': '    private const string AuditedDefaults = "2ae77236d9c61dbe25b77693e5fd46e9c1867b65";\n'},
           {'startLine': 21,
            'oldLineCount': 1,
            'before': '            ("ref: ecb05cbbd68717e415f69df2ac488c1d323b1da3", "ref: main"),\n',
            'after': '            ("ref: " + AuditedDefaults, "ref: main"),\n'
                     '            ("ref: " + AuditedDefaults, "ref: ecb05cbbd68717e415f69df2ac488c1d323b1da3"),\n'
                     '            ("fetch-depth: 2", "fetch-depth: 1"),\n'
                     '            ("repository: MALIEV-Co-Ltd/Legacy.Maliev.ServiceDefaults", "repository: '
                     'MALIEV-Co-Ltd/Legacy.Maliev.CompatibilityContracts"),\n'
                     '            ("path: .dependencies/Legacy.Maliev.ServiceDefaults", "path: '
                     '.dependencies/unreviewed-defaults"),\n'
                     '            ("11.0.101", "11.0.x"),\n'
                     '            ("name: Require exact SDK and audited shared producer before either restore", "name: '
                     'Require exact SDK and audited shared producer before either restore\\n        if: false"),\n'
                     '            ("python3 -B scripts/verify_supplier_defaults_input.py '
                     '.dependencies/Legacy.Maliev.ServiceDefaults > '
                     'address-causal-results/audited-defaults-provenance.txt", "echo verified"),\n'
                     '            ("python3 -B \\"$GITHUB_WORKSPACE/scripts/procurement_dependency_consumer.py\\" '
                     '--build-yaml-secured-baseline", "dotnet build Legacy.Maliev.ProcurementService.slnx"),\n'
                     '            ("retention-days: 7", "retention-days: 1"),\n'},
           {'startLine': 23,
            'oldLineCount': 0,
            'before': '',
            'after': '            ("timeout-minutes: 30", "timeout-minutes: 30\\n    if: false"),\n'
                     '            ("name: Check out candidate\\n", "name: Check out candidate\\n        if: '
                     'false\\n"),\n'
                     '            ("persist-credentials: false", "persist-credentials: true"),\n'},
           {'startLine': 49,
            'oldLineCount': 0,
            'before': '',
            'after': '        Require(!job.Children.ContainsKey(new YamlScalarNode("if")) && '
                     '!job.Children.ContainsKey(new YamlScalarNode("continue-on-error")));\n'},
           {'startLine': 53,
            'oldLineCount': 1,
            'before': '            "Check out CompatibilityContracts", "Set up accepted SDK", "Verify causal verifier '
                      'controls",\n',
            'after': '            "Check out CompatibilityContracts", "Set up accepted SDK",\n'
                     '            "Require exact SDK and audited shared producer before either restore", "Verify '
                     'causal verifier controls",\n'},
           {'startLine': 64,
            'oldLineCount': 1,
            'before': '            Require(index == 13 || !steps[index].Children.ContainsKey(new '
                      'YamlScalarNode("if")));\n',
            'after': '            Require(index == 14 || !steps[index].Children.ContainsKey(new '
                     'YamlScalarNode("if")));\n'},
           {'startLine': 71,
            'oldLineCount': 0,
            'before': '',
            'after': '        Require(Map(steps[0], "with").Children.Count == 1);\n'
                     '        Require(Map(steps[1], "with").Children.Count == 3);\n'},
           {'startLine': 73,
            'oldLineCount': 2,
            'before': '        Require(Scalar(Map(steps[2], "with"), "ref") == '
                      '"ecb05cbbd68717e415f69df2ac488c1d323b1da3");\n'
                      '        Require(Scalar(Map(steps[3], "with"), "ref") == '
                      '"78e48ffc4ee000df0510cba5e7c7a3c4c4d539d7");\n',
            'after': '        var defaults = Map(steps[2], "with");\n'
                     '        Require(Scalar(defaults, "repository") == '
                     '"MALIEV-Co-Ltd/Legacy.Maliev.ServiceDefaults");\n'
                     '        Require(Scalar(defaults, "ref") == AuditedDefaults);\n'
                     '        Require(Scalar(defaults, "fetch-depth") == "2");\n'
                     '        Require(Scalar(defaults, "path") == ".dependencies/Legacy.Maliev.ServiceDefaults");\n'
                     '        var contracts = Map(steps[3], "with");\n'
                     '        Require(Scalar(contracts, "repository") == '
                     '"MALIEV-Co-Ltd/Legacy.Maliev.CompatibilityContracts");\n'
                     '        Require(Scalar(contracts, "ref") == "78e48ffc4ee000df0510cba5e7c7a3c4c4d539d7");\n'
                     '        Require(Scalar(contracts, "path") == '
                     '".dependencies/Legacy.Maliev.CompatibilityContracts");\n'},
           {'startLine': 76,
            'oldLineCount': 2,
            'before': '        Require(Scalar(Map(steps[4], "with"), "dotnet-version") == "10.0.x");\n'
                      '        Commands(steps[5], "python3 -B -m unittest discover -s scripts -p '
                      'test_supplier_address_causal_results.py\\n"\n',
            'after': '        Require(Scalar(Map(steps[4], "with"), "dotnet-version").Replace("\\r\\n", "\\n", '
                     'StringComparison.Ordinal).TrimEnd() == "10.0.x\\n11.0.101");\n'
                     '        Commands(steps[5], "test \\"$(dotnet --version)\\" = 11.0.101\\n"\n'
                     '            + "dotnet --list-runtimes | grep -F \'Microsoft.NETCore.App 10.0.\'\\n"\n'
                     '            + "dotnet --list-runtimes | grep -F \'Microsoft.AspNetCore.App 10.0.\'\\n"\n'
                     '            + "dotnet --list-runtimes | grep -F \'Microsoft.NETCore.App 11.0.1 \'\\n"\n'
                     '            + "dotnet --list-runtimes | grep -F \'Microsoft.AspNetCore.App 11.0.1 \'\\n"\n'
                     '            + "mkdir -p address-causal-results\\n"\n'
                     '            + "python3 -B scripts/verify_supplier_defaults_input.py '
                     '.dependencies/Legacy.Maliev.ServiceDefaults > '
                     'address-causal-results/audited-defaults-provenance.txt");\n'
                     '        Commands(steps[6], "python3 -B -m unittest discover -s scripts -p '
                     'test_supplier_address_causal_results.py\\n"\n'},
           {'startLine': 81,
            'oldLineCount': 1,
            'before': '        Commands(steps[6], "python3 -B scripts/prepare-supplier-address-causal-baseline.py '
                      '.address-baseline docs/procurement-supplier-address-causal-contract.json");\n',
            'after': '        Commands(steps[7], "python3 -B scripts/prepare-supplier-address-causal-baseline.py '
                     '.address-baseline docs/procurement-supplier-address-causal-contract.json");\n'},
           {'startLine': 84,
            'oldLineCount': 9,
            'before': '        Commands(steps[7], build);\n'
                      '        Require(Scalar(steps[7], "working-directory") == ".address-baseline");\n'
                      '        Commands(steps[10], build);\n'
                      '        foreach (var index in new[] { 7, 10 }) Require(Scalar(steps[index], "timeout-minutes") '
                      '== "5");\n'
                      '        foreach (var index in new[] { 8, 11 }) Require(Scalar(steps[index], "timeout-minutes") '
                      '== "6");\n'
                      '        Commands(steps[8], "python3 -B scripts/observe-supplier-address-providers.py '
                      '.address-baseline address-causal-results/baseline baseline");\n'
                      '        Commands(steps[9], "python3 -B scripts/verify-supplier-address-causal-results.py '
                      'address-causal-results/baseline docs/procurement-supplier-address-causal-contract.json baseline '
                      '\\"$(cat address-causal-results/baseline/test-exit-code.txt)\\"");\n'
                      '        Commands(steps[11], "python3 -B scripts/observe-supplier-address-providers.py . '
                      'address-causal-results/candidate candidate");\n'
                      '        Commands(steps[12], "python3 -B scripts/verify-supplier-address-causal-results.py '
                      'address-causal-results/candidate docs/procurement-supplier-address-causal-contract.json '
                      'candidate \\"$(cat address-causal-results/candidate/test-exit-code.txt)\\"\\n"\n',
            'after': '        Commands(steps[8], "export GITHUB_ACTIONS=false\\n"\n'
                     '            + "python3 -B \\"$GITHUB_WORKSPACE/scripts/procurement_dependency_consumer.py\\" '
                     '--build-yaml-secured-baseline");\n'
                     '        Require(Scalar(steps[8], "working-directory") == ".address-baseline");\n'
                     '        Commands(steps[11], build);\n'
                     '        foreach (var index in new[] { 8, 11 }) Require(Scalar(steps[index], "timeout-minutes") '
                     '== "5");\n'
                     '        foreach (var index in new[] { 9, 12 }) Require(Scalar(steps[index], "timeout-minutes") '
                     '== "6");\n'
                     '        Commands(steps[9], "python3 -B scripts/observe-supplier-address-providers.py '
                     '.address-baseline address-causal-results/baseline baseline");\n'
                     '        Commands(steps[10], "python3 -B scripts/verify-supplier-address-causal-results.py '
                     'address-causal-results/baseline docs/procurement-supplier-address-causal-contract.json baseline '
                     '\\"$(cat address-causal-results/baseline/test-exit-code.txt)\\"");\n'
                     '        Commands(steps[12], "python3 -B scripts/observe-supplier-address-providers.py . '
                     'address-causal-results/candidate candidate");\n'
                     '        Commands(steps[13], "python3 -B scripts/verify-supplier-address-causal-results.py '
                     'address-causal-results/candidate docs/procurement-supplier-address-causal-contract.json '
                     'candidate \\"$(cat address-causal-results/candidate/test-exit-code.txt)\\"\\n"\n'},
           {'startLine': 94,
            'oldLineCount': 3,
            'before': '        Require(Scalar(steps[13], "if") == "always()");\n'
                      '        Require(Scalar(steps[13], "uses") == '
                      '"actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02");\n'
                      '        Require(Scalar(Map(steps[13], "with"), "path") == "address-causal-results");\n',
            'after': '        Require(Scalar(steps[14], "if") == "always()");\n'
                     '        Require(Scalar(steps[14], "uses") == '
                     '"actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02");\n'
                     '        var artifact = Map(steps[14], "with");\n'
                     '        Require(Scalar(artifact, "name") == "procurement-supplier-address-audited-defaults-${{ '
                     'github.sha }}");\n'
                     '        Require(Scalar(artifact, "path") == "address-causal-results");\n'
                     '        Require(Scalar(artifact, "if-no-files-found") == "warn");\n'
                     '        Require(Scalar(artifact, "retention-days") == "7");\n'}],
 'postimage': {'bytes': 11756,
               'sha256': '6f52bd93487176d5cddd8b292971b6783d6b6d9dc89dff8c6057c33371760f80',
               'gitBlob': 'c6290d427abb3a855a81da25b4ec80b4f99ee024'}}
_supplier_causal_previous_transform = transformed
_supplier_causal_previous_profile = expected_profile
_supplier_causal_previous_compiled = require_native_compiled_test_successors
need(_SUPPLIER_CAUSAL_TEST not in ARCHIVES and _SUPPLIER_CAUSAL_TEST not in TRANSFORMS,
     'distinct historical supplier causal contract archive')
need(all(_supplier_causal_test_successor['archive'][key] == ORIGINAL[_SUPPLIER_CAUSAL_TEST][key]
         for key in ('bytes','sha256','gitBlob')), 'exact original supplier causal contract')
ARCHIVES[_SUPPLIER_CAUSAL_TEST] = _supplier_causal_test_successor['archive']
TRANSFORMS[_SUPPLIER_CAUSAL_TEST] = _supplier_causal_test_successor['edits']


def transformed(root,name):
    current = _supplier_causal_previous_transform(root,name)
    if name == _SUPPLIER_CAUSAL_TEST:
        need(same(record(current),_supplier_causal_test_successor['postimage']),
             'exact supplier causal contract successor')
    return current


def require_native_compiled_test_successors(candidate,blob,git):
    current_set = _supplier_causal_previous_compiled(candidate,blob,git)
    name = _SUPPLIER_CAUSAL_TEST
    need(same(record(archived(candidate,name)),ORIGINAL[name]), 'exact supplier causal compiled predecessor')
    current = transformed(candidate,name)
    need(same(record(_previous_upload(name, _previous_setup(name, current))), _supplier_causal_test_successor['postimage']),
         'exact prior supplier causal test')
    digest = _SETUP_PAIRS[name][1]
    need(read(candidate,name)==current and blob_bytes(current)==digest
         and blob(candidate,name)==digest
         and git(candidate,'rev-parse','HEAD:'+name).decode().strip()==digest,
         'exact native compiled test source and HEAD: '+name)
    return current_set | {name}


def expected_profile(root):
    active = _supplier_causal_previous_profile(root)
    active['schemaVersion'] = 23
    active['supplierCausalContractSuccessor'] = {
        'previousProfileGitBlob':'4b62e4e4a207d7f7b4371d0d050a115519345e7a',
        'sourceHead':'91b9e8aa0b3ba70952a1b6991b29537c606e45d2',
        'path':_SUPPLIER_CAUSAL_TEST,
        'previousGitBlob':ORIGINAL[_SUPPLIER_CAUSAL_TEST]['gitBlob'],
        'currentGitBlob':_supplier_causal_test_successor['postimage']['gitBlob'],
        'productionEnrollmentProven':False,
    }
    return active


need(CONTROL_SHA256=='ef5aaa50f103fccf49e2e1e87f6a7f70f1904c67cce4934b519fbb2b4aa175ee',
     'retain exact 32-case controls lineage')
CONTROL_SHA256='a4cd37d603eaee138a6b721e7ecd0dd195b83f3853e9db6baca6e6cf9ca270c5'



# Exact publication security successor plus independently bound wire acceptance.
_PUBLISH_WORKFLOW = '.github/workflows/publish-image.yml'
_RAW_KES_TEST = 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementRawKestrelFileLiteralTests.cs'
_publish_successor_archive = {'archive': 'scripts/dependency-predecessors/publication-workflow-original.bin', 'bytes': 1279, 'sha256': '1f8789e555794dd7f0785cc1086f1db71609a43a6fe47f60d14ee5267bc08482', 'gitBlob': '226d1c7964c798b2d5d2018bb6ec521212eb3090'}
_publish_successor_edits = [{'startLine': 34, 'oldLineCount': 1, 'before': '      legacy-service-defaults-ref: ecb05cbbd68717e415f69df2ac488c1d323b1da3\n', 'after': '      legacy-service-defaults-ref: 2ae77236d9c61dbe25b77693e5fd46e9c1867b65\n'}]
_publish_successor_postimage = {'bytes': 1279, 'sha256': 'cd8d581783ccd9e6c5b6b73c8980b20e00a6878e4028349108f8100a73b79215', 'gitBlob': 'c0d5a41f0f95614e05a5685e7cbe0259c82ca1cc'}
_publish_new_inputs = {'.github/workflows/procurement-container-security.yml': 'df92a2835568546392029753382f18cacae48dd0', 'scripts/verify-procurement-container-security.py': '9d2ac1d1678706f9779d7f2b4648c5677364697b', 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementRawKestrelFileLiteralTests.cs': 'f16b87a873bcbf3aa4facdb18a7b7e0c7dc9e36d'}
need(_PUBLISH_WORKFLOW not in ARCHIVES and _PUBLISH_WORKFLOW not in TRANSFORMS, 'distinct publication predecessor')
need(all(_publish_successor_archive[k]==ORIGINAL[_PUBLISH_WORKFLOW][k] for k in ('bytes','sha256','gitBlob')), 'exact original publication workflow')
ARCHIVES[_PUBLISH_WORKFLOW] = _publish_successor_archive
TRANSFORMS[_PUBLISH_WORKFLOW] = _publish_successor_edits
need(not set(_publish_new_inputs)&(set(ORIGINAL)|set(_AUDITED_SUPPLIER_VALIDATION)), 'distinct new validation-only input paths')
_AUDITED_SUPPLIER_VALIDATION.update(_publish_new_inputs)
_publish_previous_transform = transformed
_publish_previous_profile = expected_profile
_publish_previous_compiled = require_native_compiled_test_successors

def transformed(root,name):
    current = _publish_previous_transform(root,name)
    if name == _PUBLISH_WORKFLOW:
        need(same(record(current),_publish_successor_postimage), 'exact publication successor')
    return current

def expected_profile(root):
    active = _publish_previous_profile(root)
    active['schemaVersion'] = 24
    active['publicationSecuritySuccessor'] = {
        'previousProfileGitBlob': '88f08805cbbb7c2619de76a122889ac19abd6afb',
        'sourceHead': '17985c5af3abe03b2e4d7849eb045b65f2ef2e1b',
        'publisherPath': _PUBLISH_WORKFLOW,
        'publisherBefore': ORIGINAL[_PUBLISH_WORKFLOW]['gitBlob'],
        'publisherAfter': _publish_successor_postimage['gitBlob'],
        'validationOnlyInputs': _publish_new_inputs,
        'productionEnrollmentProven': False,
    }
    return active

def require_native_compiled_test_successors(candidate,blob,git):
    current = _publish_previous_compiled(candidate,blob,git)
    digest = _publish_new_inputs[_RAW_KES_TEST]
    need(blob_bytes(read(candidate,_RAW_KES_TEST))==digest
        and blob(candidate,_RAW_KES_TEST)==digest
        and git(candidate,'rev-parse','HEAD:'+_RAW_KES_TEST).decode().strip()==digest,
        'exact raw Kestrel compiled test source and HEAD')
    return current | {_RAW_KES_TEST}

need(CONTROL_SHA256 == 'a4cd37d603eaee138a6b721e7ecd0dd195b83f3853e9db6baca6e6cf9ca270c5', 'retain exact prior dependency control lineage')
CONTROL_SHA256 = '496f92671e55dc5d2c9c012b43a05ea219aac1954cc17a987a4f6182c60a65ef'


# Exact permission-contract synchronization: only the already-audited Defaults SHA changes.
_PUBLISH_PERMISSION_TEST = 'Legacy.Maliev.ProcurementService.Tests/PublishWorkflowPermissionContractTests.cs'
_publish_perm_archive = {'archive':'scripts/dependency-predecessors/publication-permission-contract-original.bin', **{'bytes': 6315, 'sha256': 'b835d916d0808f566e71a63184be5fe8c608cae4a8e95d8669f14a036c12d7df', 'gitBlob': '1909a03f285ceaaae0df1c4bccaa1e54f81f600a'}}
_publish_perm_edits = [{'startLine': 63, 'oldLineCount': 1, 'before': '        Assert.Equal("ecb05cbbd68717e415f69df2ac488c1d323b1da3", Scalar(inputs, "legacy-service-defaults-ref"));\n', 'after': '        Assert.Equal("2ae77236d9c61dbe25b77693e5fd46e9c1867b65", Scalar(inputs, "legacy-service-defaults-ref"));\n'}]
_publish_perm_postimage = {'bytes': 6315, 'sha256': 'ab26ace1083ef88c50070a52903fd8f5e4c9c9510026055ea50481613b6fcbc4', 'gitBlob': '61037065651c9fdb2521c0b95b0466e15e675037'}
need(_PUBLISH_PERMISSION_TEST not in ARCHIVES and _PUBLISH_PERMISSION_TEST not in TRANSFORMS, 'distinct publisher permission predecessor')
need(all(_publish_perm_archive[k]==ORIGINAL[_PUBLISH_PERMISSION_TEST][k] for k in ('bytes','sha256','gitBlob')), 'exact original publisher permission test')
ARCHIVES[_PUBLISH_PERMISSION_TEST] = _publish_perm_archive
TRANSFORMS[_PUBLISH_PERMISSION_TEST] = _publish_perm_edits
_publish_perm_previous_transform = transformed
_publish_perm_previous_profile = expected_profile
_publish_perm_previous_compiled = require_native_compiled_test_successors

def transformed(root,name):
    current = _publish_perm_previous_transform(root,name)
    if name == _PUBLISH_PERMISSION_TEST:
        need(same(record(current),_publish_perm_postimage), 'exact publisher permission successor')
    return current

def expected_profile(root):
    profile = _publish_perm_previous_profile(root)
    profile['schemaVersion'] = 25
    profile['publisherPermissionContractSuccessor'] = {
        'previousProfileGitBlob': '3425b2b52d05355e8468811e997f249be1051ccc',
        'sourceHead': '28fb566a9d2787aeb3ae8a7a4c6f1f9e5a7854dd',
        'path': _PUBLISH_PERMISSION_TEST,
        'previousGitBlob': ORIGINAL[_PUBLISH_PERMISSION_TEST]['gitBlob'],
        'currentGitBlob': _publish_perm_postimage['gitBlob'],
        'productionEnrollmentProven': False,
    }
    return profile

def require_native_compiled_test_successors(candidate,blob,git):
    current = _publish_perm_previous_compiled(candidate,blob,git)
    name = _PUBLISH_PERMISSION_TEST
    digest = _publish_perm_postimage['gitBlob']
    need(read(candidate,name)==transformed(candidate,name)
        and blob(candidate,name)==digest
        and git(candidate,'rev-parse','HEAD:'+name).decode().strip()==digest,
        'exact publisher permission compiled test source and HEAD')
    return current | {name}

need(CONTROL_SHA256=='496f92671e55dc5d2c9c012b43a05ea219aac1954cc17a987a4f6182c60a65ef', 'retain exact prior publication controls')
CONTROL_SHA256='e8a40110611dfbc137f1f981d3af2fec354c6cf1cfcc69fff6c1ccd634ff311e'

# The focused native jobs use the same candidate SDK as central validation.
# Keep the six independent historical/candidate comparisons unchanged.
_focused_sdk_previous_transform = transformed
_focused_sdk_previous_profile = expected_profile
_focused_sdk_workflows = {
    '.github/workflows/procurement-auth-program-audited-defaults.yml':
        ('fe4b2aa78c1c4324d6ace8f05ad9e40aec251486', '0aa13c650f6db9f15a20213ae1ab76ce693363fe'),
    '.github/workflows/procurement-auth-program-validation.yml':
        ('7b8ef5bda024089ef7ac24e667d5d954f7bb7190', '0886e6ec41e0f91499023ee7f109d79882ce7a6b'),
    '.github/workflows/procurement-defaults-owner-deadline.yml':
        ('5471c30b7e345416f4e00614f3eadb1a65ed7307', 'c7fc692bd25f3a8850b53d381dc6648edc4a4d77'),
    '.github/workflows/procurement-health-aliases.yml':
        ('7fa552ad30e8a663702a08d2a27f33a46a74c666', 'cdd69a0b86063abf74fd28055fff14780636f2a4'),
    '.github/workflows/procurement-lifecycle-focused-validation.yml':
        ('3cecc026f0bfc2d008da254baf86ae9cac9fa667', '2a9b39abad0090abd740f0500be4f9ae3ed512e0'),
    '.github/workflows/procurement-literal-boundaries.yml':
        ('91f2ab21539d64529ca735e64b3f7039f7a6dac7', '941e331bf453d28e3a599c5979a88120a02520e1'),
    '.github/workflows/procurement-master-query-validation.yml':
        ('fa5442691038cc7fb449fc39d526edef481efbef', 'a535f8c42889fcf48475b3288c5dde058f9d3603'),
    '.github/workflows/procurement-nullable-sort-source.yml':
        ('d0863fa96ad13d760051a6a735d5cb09d88b93f8', '6a365ddbdc494f08eca3a432d7c61c9d80e20488'),
    '.github/workflows/procurement-string-boundaries.yml':
        ('6a743ee9ab2b527da49faf2039fa707ee94dce26', 'e5d922f016bbfeb3e4f310e9b58a97584cd5d6ea'),
    '.github/workflows/supplier-address-parent-audit-source.yml':
        ('6d7eea94681e70676ea02473477aac6d9c49f0bd', '2dbac8a46570ad503ff533deaada15873a115806'),
}
_FOCUSED_AUDITED_AUTH = '.github/workflows/procurement-auth-program-audited-defaults.yml'
need(set(_focused_sdk_workflows) == set(_defaults_restore_checkout_roster) | {
    '.github/workflows/procurement-auth-program-validation.yml', _FOCUSED_AUDITED_AUTH,
}, 'exact native validation SDK callers')
# This additional validation input has no predecessor archive.
need(_AUDITED_SUPPLIER_VALIDATION[_FOCUSED_AUDITED_AUTH] == _focused_sdk_workflows[_FOCUSED_AUDITED_AUTH][0],
     'exact prior audited Auth validation caller')
_AUDITED_SUPPLIER_VALIDATION[_FOCUSED_AUDITED_AUTH] = _focused_sdk_workflows[_FOCUSED_AUDITED_AUTH][1]

def transformed(root,name):
    old = _focused_sdk_previous_transform(root,name)
    if name not in _focused_sdk_workflows:
        return old
    previous,current = _focused_sdk_workflows[name]
    marker = b"          use-local-maliev-dependencies: 'true'\n"
    need(blob_bytes(old) == previous and old.count(marker) == 1 and b'dotnet-version:' not in old,
         'exact native validation caller before SDK setup: '+name)
    result = old.replace(marker,b'          dotnet-version: 11.0.101\n'+marker,1)
    need(blob_bytes(result) == current,'exact native validation caller SDK setup: '+name)
    return result

def expected_profile(root):
    profile = _focused_sdk_previous_profile(root)
    profile['schemaVersion'] = 26
    profile['focusedSdkSuccessor'] = {
        'previousProfileGitBlob': 'cf5bbab683d3c442dac9a0e708d5e03ee3448ef3',
        'sourceHead': '3508a5a2b4b9e125fbbda07cf56db9d6a41e6502',
        'requestedSdk': '11.0.101',
        'workflows': [
            dict(path=name,previousGitBlob=old,currentGitBlob=new)
            for name,(old,new) in sorted(_focused_sdk_workflows.items())
        ],
    }
    return profile

need(CONTROL_SHA256=='e8a40110611dfbc137f1f981d3af2fec354c6cf1cfcc69fff6c1ccd634ff311e', 'retain exact publisher permission controls')
CONTROL_SHA256='6533a4f2ef45e3d7cbfe5172f1e21d75e5835640ca895b79d9de58fdf612ef1e'

# Add the exact exporter pin after MVC servicing. The archived projects, test
# inventories of the original baselines and all source manifests stay frozen.
_metrics_previous_transform = transformed
_metrics_previous_profile = expected_profile
_metrics_previous_compiled = require_native_compiled_test_successors
_METRICS_PROJECT_GIT_BLOB = '6a31fd3418ead6e48c7b2a5d8824d673d31a5dd4'
_METRICS_TEST = 'Legacy.Maliev.ProcurementService.Tests/Integration/ProcurementMetricsHttpTests.cs'
_METRICS_TEST_BLOB = 'edd4b4f315295ab0c86e36454b426a8d03c75008'
need(DEPENDENCIES[_MVC_SECURITY_PROJECT]['after'] == _MVC_SECURITY_AFTER,'exact serviced API project')
DEPENDENCIES[_MVC_SECURITY_PROJECT] = {
    'before': DEPENDENCIES[_MVC_SECURITY_PROJECT]['before'], 'after': _METRICS_PROJECT_GIT_BLOB,
}
need(_METRICS_TEST not in ORIGINAL and _METRICS_TEST not in _AUDITED_SUPPLIER_VALIDATION,
     'distinct metrics validation input')
_AUDITED_SUPPLIER_VALIDATION[_METRICS_TEST] = _METRICS_TEST_BLOB

def transformed(root,name):
    old = _metrics_previous_transform(root,name)
    if name != _MVC_SECURITY_PROJECT:
        return old
    anchor = b'    <PackageReference Include="Microsoft.AspNetCore.Mvc.NewtonsoftJson" Version="10.0.16" />\n'
    pin = b'    <PackageReference Include="OpenTelemetry.Exporter.Prometheus.AspNetCore" Version="[1.19.1-beta.1]" />\n'
    need(blob_bytes(old) == _MVC_SECURITY_AFTER and old.count(anchor) == 1,'exact API preimage for metrics')
    current = old.replace(anchor,anchor+pin,1)
    need(blob_bytes(current) == _METRICS_PROJECT_GIT_BLOB,'exact exporter pin on API project')
    return current

def expected_profile(root):
    profile = _metrics_previous_profile(root)
    profile['schemaVersion'] = 27
    profile['metricsDependencySuccessor'] = {
        'previousProfileGitBlob': '41375289cae3544de2a7b50805f6cdc9310b0718',
        'sourceHead': 'da5786d262b459e9ff6a7e2c1d27c600ab582bb6',
        'path': _MVC_SECURITY_PROJECT,
        'previousGitBlob': _MVC_SECURITY_AFTER,
        'currentGitBlob': _METRICS_PROJECT_GIT_BLOB,
        'validationOnlyInputs': {_METRICS_TEST: _METRICS_TEST_BLOB},
    }
    return profile

def require_native_compiled_test_successors(candidate,blob,git):
    current = _metrics_previous_compiled(candidate,blob,git)
    need(blob_bytes(read(candidate,_METRICS_TEST)) == _METRICS_TEST_BLOB
         and blob(candidate,_METRICS_TEST) == _METRICS_TEST_BLOB
         and git(candidate,'rev-parse','HEAD:'+_METRICS_TEST).decode().strip() == _METRICS_TEST_BLOB,
         'exact metrics compiled test source and HEAD')
    return current | {_METRICS_TEST}

need(CONTROL_SHA256=='6533a4f2ef45e3d7cbfe5172f1e21d75e5835640ca895b79d9de58fdf612ef1e', 'retain exact focused SDK controls')
CONTROL_SHA256='bfd14486c32f920e45aadd0b6d9e28f654c82c3d171e799a32de12037e7a3ecf'


# Bind only the reviewed, read-only PR observer. It grants no execution authority.
_observer_previous_profile = expected_profile
_SOURCE_ONLY_OBSERVER = '.github/workflows/source-only-preflight.yml'
_SOURCE_ONLY_OBSERVER_GIT_BLOB = 'e8259a0f15d27c7ae05fd5d192378744cb82eede'
need(_SOURCE_ONLY_OBSERVER not in ORIGINAL and _SOURCE_ONLY_OBSERVER not in _AUDITED_SUPPLIER_VALIDATION,
     'distinct source-only observer')
_AUDITED_SUPPLIER_VALIDATION[_SOURCE_ONLY_OBSERVER] = _SOURCE_ONLY_OBSERVER_GIT_BLOB

def expected_profile(root):
    profile = _observer_previous_profile(root)
    profile['schemaVersion'] = 28
    profile['sourceOnlyPreflight'] = {
        'validationOnlyInputs': {_SOURCE_ONLY_OBSERVER: _SOURCE_ONLY_OBSERVER_GIT_BLOB},
    }
    return profile



# Read the resolver in the same working directory after validation. The Auth
# result reader retains its original command, mandatory checks and always-run upload.
_sdk_readback_previous_transform = transformed
_sdk_readback_previous_profile = expected_profile
_SDK_READBACK = 'scripts/verify_focused_sdk.py'
_SDK_READBACK_GIT_BLOB = '30888671ac2d7640aed38c559dda5798e3db3e87'
_SDK_AUTH_RESULTS = 'scripts/verify-procurement-auth-program.py'
_SDK_STEP = (b'      - name: Verify the focused restore and selected SDK\n'
             b'        run: python3 -B scripts/verify_focused_sdk.py\n')
_SDK_AUTH_TAIL = (b'        import verify_focused_sdk\n'
                  b'        verify_focused_sdk.require_focused_sdk(verify_focused_sdk.AUTH)\n')
need(_SDK_READBACK not in ORIGINAL and _SDK_READBACK not in _AUDITED_SUPPLIER_VALIDATION,
     'distinct focused SDK reader')
_AUDITED_SUPPLIER_VALIDATION[_SDK_READBACK] = _SDK_READBACK_GIT_BLOB

def transformed(root,name):
    original = _sdk_readback_previous_transform(root,name)
    if name in _defaults_restore_checkout_roster:
        need(blob_bytes(original) == _focused_sdk_workflows[name][1], 'exact prior focused caller')
        return original + _SDK_STEP
    if name == _SDK_AUTH_RESULTS:
        anchor = b'        results(root, manifest)\n'
        need(blob_bytes(original) == 'ca96b0c0e5521d020fa999dd0ab3c82741e1f9e9' and original.count(anchor) == 1,
             'exact prior Auth result reader')
        return original.replace(anchor,anchor+_SDK_AUTH_TAIL,1)
    return original

def expected_profile(root):
    profile = _sdk_readback_previous_profile(root)
    profile['schemaVersion'] = 29
    profile['focusedSdkReadback'] = {
        'validationOnlyInputs': {_SDK_READBACK: _SDK_READBACK_GIT_BLOB},
        'authResultReader': _SDK_AUTH_RESULTS,
        'serviceCallers': sorted(_defaults_restore_checkout_roster),
    }
    return profile

need(CONTROL_SHA256=='bfd14486c32f920e45aadd0b6d9e28f654c82c3d171e799a32de12037e7a3ecf', 'retain exact observer profile controls')
CONTROL_SHA256='6a191fba9d60a09db92b3a0136014ce3b727ecffdf89534acad564850b04dbbb'


# Upload transport only. Earlier profiles, archives and SDK checks keep their original bytes.
_upload_previous_transform = transformed
_upload_previous_profile = expected_profile
_UPLOAD_TARGET = b'actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9'
_UPLOAD_V4 = b'actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02'
_UPLOAD_V71 = b'actions/upload-artifact@043fb46d1a93c77aae656e7c1c64a875d1fc6a0a'
_UPLOAD_PAIRS = {
    '.github/workflows/commerce-source-intake.yml':
        ('6ec8c5005e07828aefb9f40d0c9f34e9e301fb80', '934c281663f5ddb99d58174e1fa16a5eac9c7e7d', _UPLOAD_V4),
    '.github/workflows/procurement-file-metadata-binding.yml':
        ('313101ceb17e63881da87cf9db9d1ce121dd669a', '3c38d5a8cabe73258bda921e38c8607479260210', _UPLOAD_V4),
    '.github/workflows/procurement-header-ignored-fields.yml':
        ('92d93ecc9d1d8f64ab79af1f0eded367c58a589a', '89568f0cc296ef5b3f6482b1f4b8c61396cf49ad', _UPLOAD_V4),
    '.github/workflows/procurement-health-aliases.yml':
        ('e8f2c3382482725031c9e1d5d13c47564b0be846', '3764920c85cbcc63ac0f026e9548ad04af94d95f', _UPLOAD_V71),
    '.github/workflows/procurement-metadata-identity.yml':
        ('d0e97077a2d0800342aaa782fd3998a2fd6c15be', '4ca9666438fb1f4588409e6beb9d2fe95e135165', _UPLOAD_V4),
    '.github/workflows/procurement-metadata-ignored-audits.yml':
        ('81f6b79b1dd427cf02ccfcc536a73aaa125bc580', '6ddb738fa6473cad416840a533d669c1a38f20a5', _UPLOAD_V4),
    '.github/workflows/procurement-pagination-source-qualification.yml':
        ('24ea85ab07b69908026e92f7444755ec0bc03671', '2b3e3efb02a1f0a15740c21dd33fcc994606d90b', _UPLOAD_V4),
    '.github/workflows/procurement-supplier-address-causal-validation.yml':
        ('d3c0e74b4d75029aac333c3a0ca04da5df37c8ab', '177e10f95e635c937a9842ca0f757fe073525442', _UPLOAD_V4),
    '.github/workflows/procurement-supplier-identity.yml':
        ('ef8cdd9171c8449e2ec2f07b1deae76ae3b64033', '603dec88d6ba4a6579f0c8f23ce1d083ef2de080', _UPLOAD_V4),
    '.github/workflows/procurement-supplier-ignored-audits.yml':
        ('2f9082cbfc65a9d3a541632aa9a927dec171c918', '02dc0640c6c593a23c2cc1593ff20ac16f4393b3', _UPLOAD_V4),
    '.github/workflows/supplier-address-parent-audit-source.yml':
        ('8ed8cc1e3260668ee2b75e30d1a895ab36e555b2', '3e25b27d64ce215df262739ea4979982b7457fad', _UPLOAD_V4),
    _SUPPLIER_CAUSAL_TEST:
        ('c6290d427abb3a855a81da25b4ec80b4f99ee024', '16addf97209ab77e786579a1ee34147c1f3bf379', _UPLOAD_V4),
}
# These two files previously came directly from the historical Git tree.
_UPLOAD_DIRECT = ('.github/workflows/commerce-source-intake.yml',
                  '.github/workflows/procurement-pagination-source-qualification.yml')
need(set(_UPLOAD_PAIRS) - set(TRANSFORMS) == set(_UPLOAD_DIRECT), 'exact upload transformation roster')
for _path in _UPLOAD_DIRECT:
    need(_path not in ARCHIVES and _UPLOAD_PAIRS[_path][0] == ORIGINAL[_path]['gitBlob'],
         'exact unarchived upload source: '+_path)


def _upgrade_upload(name, previous):
    before, after, old = _UPLOAD_PAIRS[name]
    need(blob_bytes(previous) == before and previous.count(old) == 1 and _UPLOAD_TARGET not in previous,
         'exact previous uploader: '+name)
    current = previous.replace(old, _UPLOAD_TARGET, 1)
    need(blob_bytes(current) == after, 'exact current uploader: '+name)
    return current


def _previous_upload(name, current):
    _, after, old = _UPLOAD_PAIRS[name]
    need(blob_bytes(current) == after and current.count(_UPLOAD_TARGET) == 1, 'exact upload source: '+name)
    previous = current.replace(_UPLOAD_TARGET, old, 1)
    need(_upgrade_upload(name, previous) == current, 'reversible upload source: '+name)
    return previous


def transformed(root, name):
    previous = _upload_previous_transform(root, name)
    return _upgrade_upload(name, previous) if name in _UPLOAD_PAIRS else previous


def expected_profile(root):
    profile = _upload_previous_profile(root)
    profile['schemaVersion'] = 30
    profile['artifactUploadSuccessor'] = {
        'previousProfileGitBlob': '4123b71b357da7a034f2167f864d84c60ec239b2',
        'sourceHead': 'c16dc6c0d7093cd47d5937c63086637e8905efdf',
        'action': _UPLOAD_TARGET.decode(),
        'postimages': [
            dict(path=name, previousGitBlob=before, currentGitBlob=after)
            for name, (before, after, _) in sorted(_UPLOAD_PAIRS.items())
        ],
        'validationOnlyInputs': {name: _UPLOAD_PAIRS[name][1] for name in _UPLOAD_DIRECT},
    }
    return profile


need(CONTROL_SHA256 == '6a191fba9d60a09db92b3a0136014ce3b727ecffdf89534acad564850b04dbbb',
     'retain exact SDK readback controls')
CONTROL_SHA256 = '4eba054e2b57bbeeb2d65ae36243d9276bdc8eb1c88775d92d65643dcfd7a500'


# Keep setup pins and the two compiled recipe contracts together. The previous
# profile still defines the complete SDK, provider and upload behavior.
_setup_previous_transform = transformed
_setup_previous_profile = expected_profile
_SETUP_DOTNET = (b'actions/setup-dotnet@a98b56852c35b8e3190ac28c8c2271da59106c68',
                 b'actions/setup-dotnet@0f4a354dd5547a28c70b7853dbd95d5b67886e73')
_SETUP_PYTHON = (b'actions/setup-python@5fda3b95a4ea91299a34e894583c3862153e4b97',
                 b'actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0')
_SETUP_COMMERCE = '.github/workflows/commerce-source-intake.yml'
_SETUP_AUDITED = '.github/workflows/procurement-supplier-address-audited-defaults.yml'
_SETUP_PAIRS = {
    '.github/workflows/_build-and-test.yml':
        ('5043f355426b6e71b501141e0e5cccfde954e850', '0c79d0748c46d251acd929e99b2a50f7118b5b4d', 1),
    '.github/workflows/commerce-source-intake.yml':
        ('934c281663f5ddb99d58174e1fa16a5eac9c7e7d', '8ead40f98d3dd3e39cd63c86274e2ecb5dffe508', 1),
    '.github/workflows/procurement-file-metadata-binding.yml':
        ('3c38d5a8cabe73258bda921e38c8607479260210', '27f90450e6592096e15c727d080626bc0e6fc049', 2),
    '.github/workflows/procurement-header-ignored-fields.yml':
        ('89568f0cc296ef5b3f6482b1f4b8c61396cf49ad', 'e0db9876bc382fbe1b111c4cde82ae24c3687f2b', 2),
    '.github/workflows/procurement-metadata-identity.yml':
        ('4ca9666438fb1f4588409e6beb9d2fe95e135165', '6c28a705b5c8bf37d1273295967adb38dbe45c0e', 2),
    '.github/workflows/procurement-metadata-ignored-audits.yml':
        ('6ddb738fa6473cad416840a533d669c1a38f20a5', 'd579aeff199cb597d4a83d7b5d6e97a46c6ab003', 2),
    '.github/workflows/procurement-pagination-source-qualification.yml':
        ('2b3e3efb02a1f0a15740c21dd33fcc994606d90b', 'ad2ed02d1c0c79d8a619e9d65dd81527808cb465', 1),
    '.github/workflows/procurement-supplier-address-audited-defaults.yml':
        ('91a9990a11c24e4fe4a327b4c6f530bd588db770', 'e1358e7b1ed466ced719c8713ea7b23bdd008305', 1),
    '.github/workflows/procurement-supplier-address-causal-validation.yml':
        ('177e10f95e635c937a9842ca0f757fe073525442', '42e07ec91be0d9a7bd8a6bde7c012c645d82d3f1', 1),
    '.github/workflows/procurement-supplier-identity.yml':
        ('603dec88d6ba4a6579f0c8f23ce1d083ef2de080', 'ec0acfeae7a14986d6cddebdf21e6e8ac2cd8198', 2),
    '.github/workflows/procurement-supplier-ignored-audits.yml':
        ('02dc0640c6c593a23c2cc1593ff20ac16f4393b3', '77eaf2f568e0878bea3d3f81dac88900d8d2d8e2', 2),
    'Legacy.Maliev.ProcurementService.Tests/Workflows/SupplierAddressCausalWorkflowTests.cs':
        ('16addf97209ab77e786579a1ee34147c1f3bf379', '9cd2fe1339acc6bf3317393a6a23b155511fc7fc', 1),
    'Legacy.Maliev.ProcurementService.Tests/Workflows/WorkflowContractTests.cs':
        ('2c6233069a501d5061e51cf481adc6456bf8b35c', '387d37b6b2d90766dbf3cf13ab728c100f7f4ff3', 1),
}
need(set(_SETUP_PAIRS) - set(TRANSFORMS) == set(_UPLOAD_DIRECT) | {_SETUP_AUDITED},
     'exact setup transformation roster')
need(_AUDITED_SUPPLIER_VALIDATION[_SETUP_AUDITED] == _SETUP_PAIRS[_SETUP_AUDITED][0],
     'exact prior audited supplier setup')
_AUDITED_SUPPLIER_VALIDATION[_SETUP_AUDITED] = _SETUP_PAIRS[_SETUP_AUDITED][1]


def _upgrade_setup(name, previous):
    before, after, count = _SETUP_PAIRS[name]
    old, new = _SETUP_PYTHON if name == _SETUP_COMMERCE else _SETUP_DOTNET
    need(blob_bytes(previous) == before and previous.count(old) == count and new not in previous,
         'exact previous setup source: '+name)
    current = previous.replace(old, new, count)
    need(blob_bytes(current) == after, 'exact current setup source: '+name)
    return current


def _previous_setup(name, current):
    _, after, count = _SETUP_PAIRS[name]
    old, new = _SETUP_PYTHON if name == _SETUP_COMMERCE else _SETUP_DOTNET
    need(blob_bytes(current) == after and current.count(new) == count, 'exact setup source: '+name)
    previous = current.replace(new, old, count)
    need(_upgrade_setup(name, previous) == current, 'reversible setup source: '+name)
    return previous


def transformed(root, name):
    previous = _setup_previous_transform(root, name)
    return _upgrade_setup(name, previous) if name in _SETUP_PAIRS else previous


def expected_profile(root):
    profile = _setup_previous_profile(root)
    profile['schemaVersion'] = 31
    profile['setupActionSuccessor'] = {
        'previousProfileGitBlob': 'fe529544ce718eaaf4a0793298c0f3492ae6d8b2',
        'sourceHead': '4724a400591bc515e40b7f7422124b90a5b24e51',
        'actions': [dict(previous=old.decode(), current=new.decode()) for old, new in (_SETUP_DOTNET, _SETUP_PYTHON)],
        'postimages': [
            dict(path=name, previousGitBlob=before, currentGitBlob=after, occurrences=count)
            for name, (before, after, count) in sorted(_SETUP_PAIRS.items())
        ],
        'validationOnlyInputs': {name: _SETUP_PAIRS[name][1] for name in (*_UPLOAD_DIRECT, _SETUP_AUDITED)},
    }
    return profile


need(CONTROL_SHA256 == '4eba054e2b57bbeeb2d65ae36243d9276bdc8eb1c88775d92d65643dcfd7a500',
     'retain exact artifact upload controls')
CONTROL_SHA256 = 'c6df3e8ab448ac3be20f9b89eee56b2b146520d0c93154b8c362ea781c793579'


if __name__=='__main__':
    import sys
    if sys.argv[1:] in (['--build-yaml-secured-baseline'], ['--build-yaml-secured-baseline','--disable-build-servers']):
        build_yaml_secured_baseline(Path.cwd(),len(sys.argv)==3)
    else:
        need(sys.argv[1:]==['--require-live-restore-provider'],'one source-only provider proof command')
        root=Path(__file__).resolve().parents[1]
        authenticate_dependency(root)
        print(json.dumps(require_live_restore_provider(root),sort_keys=True))
