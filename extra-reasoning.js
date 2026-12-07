const AtriaExtra=(function extraEngine(){
 const f=n=>Number.isFinite(n)?String(Number(n.toPrecision(10))):'out of range',n='(-?\\d+(?:\\.\\d+)?)',r=(kind,answer)=>({kind,answer});
 function answer(q){
  let s=String(q).toLowerCase().trim().replace(/[?!]$/,'').replace(/−/g,'-'),m;
  if((m=s.match(new RegExp('^(?:find |calculate )?(?:area|perimeter)(?: of)? (?:a )?rectangle(?: with)? (?:length )?'+n+'\\s*(cm|m|km)?\\s*(?:,|and|by|x|×)\\s*(?:width )?'+n+'\\s*(cm|m|km)?$')))){
   let a=+m[1],b=+m[3];if(a<=0||b<=0)return r('Geometry','Use positive lengths.');if(m[2]&&m[4]&&m[2]!==m[4])return r('Geometry','Use the same unit for both lengths.');let u=m[2]||m[4]||'units';return r('Geometry',`Area = length × width = ${f(a*b)} ${u}².\nPerimeter = 2 × (length + width) = ${f(2*(a+b))} ${u}.`);
  }
  if((m=s.match(new RegExp('^(?:find |calculate )?(?:area|circumference)(?: of)? (?:a )?circle (?:with )?radius '+n+'\\s*(cm|m|km)?$')))){let a=+m[1],u=m[2]||'units';if(a<=0)return r('Geometry','Use a positive radius.');return r('Geometry',`Area = πr² = ${f(Math.PI*a*a)} ${u}².\nCircumference = 2πr = ${f(2*Math.PI*a)} ${u}.`);}
  if((m=s.match(new RegExp('^(?:find |calculate )?density(?: of)?(?: an? object)? (?:with )?mass '+n+'\\s*(kg|g) (?:and )?volume '+n+'\\s*(m3|m³|cm3|cm³|l|ml)$')))){let mass=+m[1]*(m[2]==='g'?.001:1),volume=+m[3]*({'m3':1,'m³':1,'cm3':1e-6,'cm³':1e-6,l:.001,ml:1e-6}[m[4]]);if(mass<=0||volume<=0)return r('Physics','Use positive mass and volume.');return r('Physics',`Density = mass ÷ volume = ${f(mass/volume)} kg/m³.`);}
  if((m=s.match(new RegExp('^(?:find |calculate )?simple interest (?:on |for )?'+n+'\\s*(?:aed|usd)? at '+n+'\\s*% (?:per year )?for '+n+'\\s*years?$')))){let [p,rate,t]=m.slice(1).map(Number);if([p,rate,t].some(x=>x<0))return r('Everyday math','Use non-negative values.');let v=p*rate*t/100;return r('Everyday math',`Simple interest = principal × annual rate × years ÷ 100 = ${f(v)}.\nTotal = ${f(p+v)} (ignoring fees and taxes).`);}
  if((m=s.match(/^convert\s+(\d{1,15})\s+(?:from\s+)?decimal\s+to\s+(binary|hexadecimal|octal)$/))){let v=Number(m[1]),base={binary:2,hexadecimal:16,octal:8}[m[2]];return r('Computing',`${m[1]} in decimal = ${v.toString(base).toUpperCase()} in ${m[2]}.`);}
  if((m=s.match(/^convert\s+([01]{1,52})\s+(?:from\s+)?binary\s+to\s+decimal$/)))return r('Computing',`${m[1]} in binary = ${parseInt(m[1],2)} in decimal.`);
  if((m=s.match(/^simplify\s+(?:the\s+)?fraction\s+(\d{1,12})\s*\/\s*(\d{1,12})$/))){let a=+m[1],b=+m[2];if(!b)return r('Math','The denominator cannot be zero.');let x=a,y=b;while(y)[x,y]=[y,x%y];return r('Math',`Divide numerator and denominator by ${x}.\nSimplest fraction: ${a/x}/${b/x}.`);}
  return null;
 }
 return {answer};
})();
if(typeof module!=='undefined')module.exports=AtriaExtra;
