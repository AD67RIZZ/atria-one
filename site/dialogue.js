const AtriaDialogue=(function createDialogue(){
 const strip=q=>String(q).trim().replace(/[’‘]/g,"'").replace(/\bwhats\b/gi,"what is").replace(/^(?:(?:hey|bro|hi)[ ,]+)?(?:(?:can|could|would) you (?:please )?|please )/i,"").replace(/[?!.]+$/g,"").replace(/\s+please$/i,"").trim();
 const result=(answer,kind="Conversation")=>({answer,kind});
 function prepare(raw,previous){
  let q=strip(raw),m;
  if(previous&&previous.kind==="Date & time"){
   if((m=q.match(/^(?:and\s+)?(?:what about\s+|how about\s+|in\s+)?(tomorrow|yesterday)$/i)))return m[1];
   if((m=q.match(/^(?:and\s+)?(?:what about\s+|how about\s+|in\s+)([a-z][a-z /_-]{1,45})$/i))&&/^(?:dubai|uae|india|delhi|mumbai|london|uk|new york|los angeles|tokyo|singapore|paris|sydney|utc|gmt|[a-z_]+\/[a-z_]+)$/i.test(m[1]))return (/\btime\b/i.test(previous.query)&&!/\bdate\b/i.test(previous.query)?"what time is it in ":"what is the date in ")+m[1];
  }
  if(previous&&["Calculator","Math","Algebra","Geometry","Everyday math","Statistics","Units","Physics","Computing"].includes(previous.kind)){
   if(/^(?:explain|show)(?: it| that| your answer| the answer| the calculation)?(?: step by step)?$/i.test(q))return previous.query;
   if(Number.isFinite(previous.number)&&(m=q.match(/^(?:and )?(?:multiply (?:it|that|the result) by|divide (?:it|that|the result) by|add|subtract|plus|minus|times|divided by)\s+(-?\d+(?:\.\d+)?)$/i))){
    let op=/multiply|times/i.test(q)?"*":/divide/i.test(q)?"/":/subtract|minus/i.test(q)?"-":"+";
    return "Calculate ("+previous.number+") "+op+" ("+m[1]+")";
   }
  }
  if((m=q.match(/^(?:what is|how much is|find|calculate|evaluate|work out)\s+(.+)$/i))){
   let expr=m[1].replace(/\bmultiplied by\b|\btimes\b/gi,"*").replace(/\bdivided by\b/gi,"/").replace(/\bplus\b/gi,"+").replace(/\bminus\b/gi,"-").replace(/\bto the power of\b/gi,"^").replace(/(\d+(?:\.\d+)?)\s+squared\b/gi,"($1)^2").replace(/(\d+(?:\.\d+)?)\s+cubed\b/gi,"($1)^3").replace(/\bsquare root of\s+(\d+(?:\.\d+)?)/gi,"sqrt($1)");
   if(/^(?:[\d\s.+*/^()−×÷-]|sqrt|pi|π)+$/i.test(expr)&&/\d/.test(expr))return "Calculate "+expr;
  }
  if((m=q.match(/^(?:find|calculate|tell me|what is)\s+(?:the\s+)?value of x\s+(?:in|for|if|when)\s+(.+=.+)$/i)))return "Solve "+m[1];
  if((m=q.match(/^(?:how much|how many)\s+([a-z/°]+)\s+(?:(?:is|are)\s+in|is|are|in)\s+(-?\d+(?:\.\d+)?)\s+([a-z/°]+)$/i)))return "Convert "+m[2]+" "+m[3]+" to "+m[1];
  if(/^what(?: is|'s)?\s+the\s+(?:hcf|gcd|lcm)\s+of\s+.+$/i.test(q))return q.replace(/^what(?: is|'s)?\s+the\s+/i,"Find ");
  return q;
 }
 function direct(q,previous){
  let s=strip(q).toLowerCase();
  if(/^(?:hi|hello|hey|good morning|good afternoon|good evening)$/.test(s))return result("Hello! What would you like to learn, calculate or work on?");
  if(/^(?:who are you|what are you|what model are you|are you (?:chatgpt|an ai|a language model)|which model do you use)$/.test(s))return result("I'm Atria. In this app I use built-in reasoning tools and saved knowledge, not a general language model. A separately installed local model can be connected through the optional computer server.");
  if(/^(?:thanks|thank you|thx|ty|cheers)(?: so much)?$/.test(s))return result("You're welcome.");
  if(previous&&/^(?:repeat|repeat that|say that again|what did you just say)$/.test(s))return result(previous.answer);
  return null;
 }
 function remember(q,r){
  const m=String(r[0]).match(/^Result:\s*(-?\d+(?:\.\d+)?(?:e[+-]?\d+)?)$/i);
  return {query:q,answer:r[0],kind:String(r[1]).replace(/^Atria · /,""),number:m?Number(m[1]):null};
 }
 return {prepare,direct,remember};
})();
if(typeof module!=='undefined')module.exports=AtriaDialogue;
