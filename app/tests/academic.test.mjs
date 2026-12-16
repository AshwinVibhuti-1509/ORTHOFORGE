import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {category,recommendedFront} from '../frontend/learning.js';
const specs=JSON.parse(fs.readFileSync(new URL('../fixtures/RVCE-ACADEMIC-SPECIFICATIONS.json',import.meta.url),'utf8'));
test('all academic categories and assets are registered',()=>{assert.equal(Object.keys(specs).length,21);for(const [id,s] of Object.entries(specs)){assert.deepEqual(category(id,s),[s.category,s.difficulty,s.objective]);assert.ok(fs.existsSync(new URL('../frontend/assets/models/'+id+'.svg',import.meta.url)));assert.ok(s.reconstruction_status.includes('educational reconstruction'));}});
test('academic model defaults preserve explicit original selection for other models',()=>{for(const [id,s] of Object.entries(specs))assert.equal(recommendedFront(id,s,'-X'),s.front);assert.equal(recommendedFront('OF-S04',{},'+Y'),'+Y');assert.equal(recommendedFront('upload',undefined,'+X'),'+X');assert.equal(recommendedFront('RV-ISO-01',{front:'bad'},'-Y'),'-Y');});
