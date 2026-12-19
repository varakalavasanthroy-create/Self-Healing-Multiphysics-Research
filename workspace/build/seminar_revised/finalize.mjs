import path from 'node:path';
import fs from 'node:fs/promises';
import {pathToFileURL} from 'node:url';
const ROOT='C:/Users/Admin/Desktop/vasanth_25mem4r27';
const SKILL='C:/Users/Admin/.codex/plugins/cache/openai-primary-runtime/presentations/26.1123.11515/skills/presentations';
const PYTHON='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies/python/python.exe';
process.env.RUNTIME_NODE_MODULES='C:/Program Files/WindowsApps/OpenAI.CodexPrimaryRuntime.v26-1123-915-0_26.1123.915.0_x64__3k8sg7r9htsxt/dependencies/node/node_modules';
const {finalizePresentation}=await import(pathToFileURL(path.join(SKILL,'container_tools/artifact_tool_utils.mjs')).href);
await fs.mkdir(path.join(ROOT,'build/seminar_revised/validated_final'),{recursive:true});
const result=await finalizePresentation({
 workspaceDir:ROOT,
 candidatePath:path.join(ROOT,'build/seminar_revised/typography_prepared.pptx'),
 finalPath:path.join(ROOT,'build/seminar_revised/validated_final/Self_Healing_Composite_Seminar_Revised.pptx'),
 pythonExecutable:PYTHON,
 integrityValidatorPath:path.join(SKILL,'container_tools/inspect_presentation_package_integrity.py'),
 layoutValidatorPath:path.join(SKILL,'container_tools/inspect_presentation_layout_geometry.py'),
 layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-bullet-geometry','--validate-heading-fit','--require-native-table-slide','6'],
 explicitTotalSlideCount:9,
 requiredNativeTableOwnerSlides:[6],
 requiredNativeChartOwnerSlides:[],
 fontPolicy:{basis:'user_request',families:['Times New Roman']},
 verifyArtifactToolImport:true,
 receiptPath:path.join(ROOT,'build/seminar_revised/final_validation.json')
});
console.log(JSON.stringify(result));
