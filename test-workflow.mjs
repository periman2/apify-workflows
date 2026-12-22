import {readFileSync} from "node:fs";
import assert from "node:assert/strict";
const workflow=JSON.parse(readFileSync(new URL("./n8n/mobile-change.json",import.meta.url)));
const byName=Object.fromEntries(workflow.nodes.map(n=>[n.name,n]));
const [trigger,http,code]=workflow.nodes;
assert.equal(workflow.active,false);
assert.equal(trigger.type,'n8n-nodes-base.manualTrigger');
assert.equal(http.parameters.genericAuthType,'httpHeaderAuth');
assert(!http.credentials);
assert.equal(http.parameters.url,'https://api.apify.com/v2/actors/mr_script~website-screenshot-monitor/run-sync-get-dataset-items?maxTotalChargeUsd=0.05&format=json');
assert.deepEqual(JSON.parse(http.parameters.jsonBody),JSON.parse(readFileSync(new URL('./examples/screenshots.json',import.meta.url))));
for (const [a,b] of [[trigger,http],[http,code]]) assert.equal(byName[workflow.connections[a.name].main[0][0].node],b);
const check=new Function('$input',code.parameters.jsCode);
const baseline={comparison:{baseline:true}}, change={comparison:{baseline:false,changed:true,diffPixels:501,diffImageUrl:'https://example.com/diff.png'}};
for(const [row,state] of [[baseline,'baseline'],[change,'changed'],[{comparison:{baseline:false,changed:false}},'unchanged'],[{error:'HTTP 404'},'error'],[{},'unknown']]){
  const [out]=check({all:()=>[{json:row}]});
  assert.equal(out.json.status,state);
  assert.equal(out.json.notify,state==='changed');
}
console.log("Workflow structure, sample input and five decision paths passed offline.");
