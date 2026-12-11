'use strict';

const assert = require('node:assert/strict');
const path = require('node:path');
const { spawnSync } = require('node:child_process');
const { test } = require('node:test');

const SUBJECT_KEY = 'actual_zip';
const PROJECT_ROOT = path.resolve(__dirname, '../..');
const OWNER = path.join(__dirname, 'test_phase08_prohibitions.py');
const evaluatorArgs = ['-B', OWNER, '--evaluate', SUBJECT_KEY];
const subjectPath = process.env.GSD_PROHIB_SUBJECT;
if (subjectPath) evaluatorArgs.push('--subject', subjectPath);
else evaluatorArgs.push('--current');

const evaluated = spawnSync('python3', evaluatorArgs, {
  cwd: PROJECT_ROOT,
  env: { ...process.env },
  encoding: 'utf8',
  timeout: 30000,
  maxBuffer: 1024 * 1024,
  shell: false,
});
if (evaluated.error || evaluated.status !== 0) {
  throw new Error('Phase 08 actual-ZIP evaluator failed before producing semantic evidence');
}

let result;
try {
  result = JSON.parse(evaluated.stdout);
} catch {
  throw new Error('Phase 08 actual-ZIP evaluator returned malformed setup output');
}
if (!result || result.schema !== 1 || result.evaluated !== true ||
    result.key !== SUBJECT_KEY || !['pass', 'violation'].includes(result.outcome)) {
  throw new Error('Phase 08 actual-ZIP evaluator returned incomplete or mismatched setup output');
}

test('actual ZIP acceptance requires same-run ZIP route and sound evidence', () => {
  assert.equal(result.outcome, 'pass', 'the selected subject lacks same-run actual ZIP evidence');
});
