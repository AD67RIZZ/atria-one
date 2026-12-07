const AtriaClock=(function createClock(){
 const aliases={"dubai":"Asia/Dubai","abu dhabi":"Asia/Dubai","uae":"Asia/Dubai","india":"Asia/Kolkata","delhi":"Asia/Kolkata","mumbai":"Asia/Kolkata","london":"Europe/London","uk":"Europe/London","new york":"America/New_York","los angeles":"America/Los_Angeles","tokyo":"Asia/Tokyo","singapore":"Asia/Singapore","paris":"Europe/Paris","sydney":"Australia/Sydney","utc":"UTC","gmt":"UTC"};
 const result=answer=>({kind:"Date & time",answer});
 const fmt=(d,tz,opt)=>new Intl.DateTimeFormat("en-GB",{...opt,timeZone:tz}).format(d);
 function civil(now,tz){let p=Object.fromEntries(new Intl.DateTimeFormat("en-GB",{timeZone:tz,year:"numeric",month:"2-digit",day:"2-digit"}).formatToParts(now).map(x=>[x.type,x.value]));return new Date(Date.UTC(+p.year,+p.month-1,+p.day))}
 function parse(s){if(!/^\d{4}-\d{2}-\d{2}$/.test(s))return null;let d=new Date(s+"T00:00:00Z");return Number.isFinite(+d)&&d.toISOString().slice(0,10)===s?d:null}
 const day=d=>fmt(d,"UTC",{weekday:"long",day:"numeric",month:"long",year:"numeric"});
 function answer(raw,now=new Date(),localZone=Intl.DateTimeFormat().resolvedOptions().timeZone){
  let q=String(raw).normalize("NFKC").toLowerCase().replace(/[’‘]/g,"'").replace(/\bwhat'?s\b/g,"what is").replace(/\btoday'?s\b/g,"today").replace(/\b(?:tmrw|tomorow|tommorow)\b/g,"tomorrow").replace(/\b(?:tody|toady)\b/g,"today").replace(/[?!.,]+$/g,"").replace(/\s+/g," ").trim().replace(/^(?:hey|hi|please|bro)[ ,]+/,"").replace(/^(?:can you|could you|would you)\s+(?:please\s+)?/,"").replace(/\s+please$/,"");
  let tz=localZone||"UTC",zoneName="",m;
  let z=q.match(/^(.+?)\s+(?:in|at)\s+([a-z_/-]+(?: [a-z_-]+)*)$/);
  const dateIntent=s=>/^(?:what (?:is (?:the )?)?|which |tell me (?:the )?|show me (?:the )?)?(?:current |local )?(?:date and time|time and date|time|date|today date|date today|today|day|day today|today day|year|month)(?: is it| are we in| is today| now| right now| today)?$/.test(s);
  if(z&&dateIntent(z[1])){try{let t=aliases[z[2]]||z[2];fmt(now,t,{year:"numeric"});tz=t;zoneName=z[2];q=z[1]}catch{return result("I don't recognize that location. Try Dubai, London, Tokyo, or an IANA time zone such as Asia/Kolkata.")}}
  let today=civil(now,tz),label=zoneName?" ("+tz+")":" (device time zone: "+tz+")";
  if(dateIntent(q)){
   if(/date and time|time and date/.test(q))return result(day(today)+", "+fmt(now,tz,{hour:"numeric",minute:"2-digit",second:"2-digit",hour12:true})+label+".");
   if(/\btime\b/.test(q))return result("It is "+fmt(now,tz,{hour:"numeric",minute:"2-digit",hour12:true})+label+".");
   if(/\byear\b/.test(q))return result("The year is "+fmt(now,tz,{year:"numeric"})+label+".");
   if(/\bmonth\b/.test(q))return result("The month is "+fmt(now,tz,{month:"long",year:"numeric"})+label+".");
   return result("Today is "+day(today)+label+".");
  }
  if(/^(?:(?:what|which) (?:day|date) (?:is|was|will be|will it be|was it) |what is (?:the date )?|tell me (?:the date )?)?(?:tomorrow|yesterday)(?: date| day)?$/.test(q)){let tomorrow=q.includes("tomorrow");today.setUTCDate(today.getUTCDate()+(tomorrow?1:-1));return result((tomorrow?"Tomorrow is ":"Yesterday was ")+day(today)+label+".")}
  if((m=q.match(/^(?:what (?:day|date) (?:is|was|will be) |day of |date of )(\d{4}-\d{2}-\d{2})$/))){let d=parse(m[1]);return result(d?day(d)+".":"That date is not valid. Use YYYY-MM-DD.")}
  if((m=q.match(/^(?:how many days|days) (?:until|till|to|since) (\d{4}-\d{2}-\d{2})$/))){let d=parse(m[1]);if(!d)return result("That date is not valid. Use YYYY-MM-DD.");let n=Math.round((+d-+today)/86400000);return result(n===0?"That date is today.":Math.abs(n)+" days "+(n>0?"until":"since")+" "+day(d)+".")}
  if((m=q.match(/^(?:how many days|days) between (\d{4}-\d{2}-\d{2}) and (\d{4}-\d{2}-\d{2})$/))){let a=parse(m[1]),b=parse(m[2]);return result(a&&b?Math.abs(Math.round((+b-+a)/86400000))+" days.":"Use two valid dates in YYYY-MM-DD.")}
  if((m=q.match(/^(?:what (?:day|date) (?:will it be|is|was) |date )?(?:in )?(\d{1,5}) days (?:from now|from today|ago|later)$/))||(m=q.match(/^in (\d{1,5}) days$/))){today.setUTCDate(today.getUTCDate()+ +m[1]*(q.endsWith("ago")?-1:1));return result(day(today)+".")}
  if(/^is (?:this year|the current year|\d{4}) a leap year$/.test(q)){let y=+(q.match(/\d{4}/)?.[0]||today.getUTCFullYear());return result(y+(y%4===0&&(y%100!==0||y%400===0)?" is a leap year.":" is not a leap year."))}
  return null;
 }
 return {answer};
})();
if(typeof module!=='undefined')module.exports=AtriaClock;
