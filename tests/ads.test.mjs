// Ads verification — Imad order 20 Dec 2026: exactly ONE Native per page,
// no leader/box banners, no Smartlink, no popunder/social bar.
// Run: node tests/ads.test.mjs
import { readFileSync, readdirSync, statSync } from "node:fs";
import { join } from "node:path";
import vm from "node:vm";
let pass=0, fail=0;
const check=(n,c)=>{ c?pass++:fail++; console.log(c?"  PASS":"  FAIL",n); };
const adsSrc=readFileSync(new URL("../assets/js/ads.js",import.meta.url),"utf8");
const sandbox={console,setTimeout,document:{readyState:"complete",addEventListener:()=>{},querySelectorAll:()=>[],querySelector:()=>null,createElement:()=>({appendChild:()=>{},classList:{add:()=>{}},setAttribute:()=>{}})},getComputedStyle:()=>({display:"block"})};
sandbox.window=sandbox; vm.createContext(sandbox); vm.runInContext(adsSrc,sandbox);
const NATIVE="8618d4f7c1b49350ec117c579630de78";
check("only native slot configured", JSON.stringify(Object.keys(sandbox.ADS_CONFIG.slots))===JSON.stringify(["native"]));
check("native key preserved on bauval /21/", sandbox.ADS_CONFIG.slots.native.includes(`https://bauval.org/21/${NATIVE}/invoke.js`) && sandbox.ADS_CONFIG.slots.native.includes(`container-${NATIVE}`));
check("smartlink empty + hook inert", sandbox.ADS_CONFIG.smartlink==="" && sandbox.noteGenuineDownload()===false);
check("no araplhn/smartlink/popunder/social in ads.js", !/araplhn|smartlink: "http|\/1\/[0-9a-f]{16,}\/invoke/.test(adsSrc));
const root=new URL("..",import.meta.url).pathname;
function walk(d){return readdirSync(d).flatMap(f=>{const p=join(d,f);return statSync(p).isDirectory()?(f===".git"?[]:walk(p)):(f.endsWith(".html")?[p]:[]);});}
const pages=walk(root);
check("82 html pages found", pages.length===82);
let bad=[];
for(const p of pages){const h=readFileSync(p,"utf8");
  const n=(h.match(/data-slot="native"/g)||[]).length;
  const other=(h.match(/data-slot="(?!native")[^"]*"/g)||[]).length;
  if(n!==1||other!==0||h.includes("araplhn")) bad.push(p+` native=${n} other=${other}`);}
check("every page exactly 1 native, 0 other slots, no smartlink", bad.length===0);
if(bad.length) console.log(bad.join("\n"));
console.log(`\n${pass} passed, ${fail} failed`); process.exit(fail?1:0);
