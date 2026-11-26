// Separate source text into teaching fields before displaying it.
window.prepareExamUnit = (markdown, unit) => {
  const start = markdown.indexOf(unit.start);
  let text = markdown.slice(start, unit.end ? markdown.indexOf(unit.end, start + 1) : undefined);
  text = text.replace(/\r/g, '').replace(/^C\s*$/gm, '').replace(/^.*姓名[：:].*$/gm, '').replace(/^年\s*班\s*號.*$/gm, '')
    .replace(/^#+.*$/gm, line => /^## [一二三]、/.test(line) ? line : '')
    .replace(/^★表易錯題.*$/gm, '').replace(/^精\s*/gm, '').replace(/天下精大亂/g, '天下大亂').replace(/並列出精圖/g, '並列出圖').replace(/擁有精 /g, '擁有');
  if(unit.key === 'c4') text = text.replace('(D) 15 世紀前期', '(D) 15. 15 世紀前期').replace('(P)康熙', '(C)康熙');
  const sections = [...text.matchAll(/^## ([一二三])、([^：\n]+).*$/gm)];
  const results = [];
  sections.forEach((section, index) => {
    const body = text.slice(section.index + section[0].length, sections[index + 1]?.index ?? text.length);
    const starts = [...body.matchAll(/^[★☆]?\s*[（(]([A-D])[）)]\s*(\d{1,2})[.．、]\s*/gm)];
    const notes = {};
    let firstContext = body.slice(0, starts[0]?.index || 0).trim();
    let secondContext = '';
    const contextStart = unit.key==='c3' ? '宋元時期的泉州與' : unit.key==='c4' ? '國立臺灣歷史博物館舉辦' : '以下為學者對於';
    if(index===1) {
      const cs=body.indexOf(contextStart);
      if(cs>=0) secondContext=body.slice(cs, starts.find(s=>s.index>cs)?.index ?? body.length).trim();
    }
    starts.forEach((match, n) => {
      const number = Number(match[2]);
      let raw = body.slice(match.index + match[0].length, starts[n+1]?.index ?? body.length);
      if(index===1 && raw.includes(contextStart)) raw=raw.slice(0,raw.indexOf(contextStart));
      const q = {number:String(number),section:section[2],answer:match[1],stem:'',context:index===1?(number<=2?firstContext:secondContext):'',options:[],images:[],tables:[],tail:''};
      raw = raw.replace(/<table>[\s\S]*?<\/table>/g, table => {
        q.tables.push([...table.matchAll(/<tr>([\s\S]*?)<\/tr>/g)].map(row=>[...row[1].matchAll(/<t[dh][^>]*>([\s\S]*?)<\/t[dh]>/g)].map(cell=>cell[1].replace(/<[^>]*>/g,''))));return '';
      });
      raw = raw.replace(/!\[[^\]]*\]\((images\/[^)]+)\)/g, (_,path)=>{q.images.push('45/34/34/hybrid_auto/'+path);return '';});
      // Numbered teacher notes can occur beside a stem or option, or before their question.
      raw = raw.replace(/(^|\s|[？。])([0-9]{1,2})\.\s*([^\n]*)/g,(whole,prefix,num,note)=>{
        (notes[num] ||= []).push(note);return prefix.trim();
      });
      const lines=raw.split('\n').map(s=>s.trim()).filter(s=>s && !/^(?:▲?[圖表]\([一二三四五六七]\)|C 圖\(一\)|表|\(一\)|單位：)/.test(s));
      let pending=null;
      for(const line of lines) {
        const matches=[...line.matchAll(/[（(]([ABCD])[）)]/g)];
        if(matches.length && matches[0].index===0) {
          matches.forEach((m,j)=>{
            const value=line.slice(m.index+m[0].length,matches[j+1]?.index??line.length).trim();
            if(q.options.some(o=>o.key===m[1])) { (notes[number] ||= []).push(`(${m[1]})${value}`);pending=null; }
            else {pending={key:m[1],text:value};q.options.push(pending);}
          });
        } else if(pending && !pending.text) {pending.text=line;pending=null;}
        else if(!q.options.length) q.stem+=line;
        else q.context+=(q.context?'\n':'')+line;
      }
      q.id=`${unit.key}-${index}-${number}`;
      results.push(q);
    });
    results.filter(q=>q.section===section[2]).forEach(q=>{q.tail=(notes[q.number]||[]).filter(Boolean).join('\n');});
  });
  const get=(s,n)=>results.find(q=>q.id===`${unit.key}-${s}-${n}`);
  const options=(q,values)=>{q.options=values.map((text,i)=>({key:'ABCD'[i],text}));};
  if(unit.key==='c3') {
    options(get(1,1),['天可汗','元世祖','成吉思汗','宋太祖']);
    get(1,3).images=get(1,4).images;get(1,4).images=[];
    get(0,16).images=[];
    get(0,19).tail=get(0,19).context;get(0,19).context='';
    get(2,1).tail='漢代與西晉的相關外患為匈奴；北宋主要外患為契丹、女真；南宋最後亡於蒙古。';
    const q=get(2,7);q.stem='表（二）是 1021 年宋真宗時期的國家賦稅收入與支出的統計表，表中的稅收支出主要是用於下列何者？';q.context='單位：貫石匹兩';q.images=[];
  }
  if(unit.key==='c4') {
    const q=get(0,6);q.stem='下表是大航海時代某國家的海外拓殖活動，由內容判斷這個國家應是下列何國？';q.context='';q.tables=[['重要事件','成立於17世紀初','亞洲總部設於巴達維亞','在臺灣、南非好望角等地建立殖民地','日本鎖國時期獲准與日本貿易'].map(v=>[v])];q.tail='從巴達維亞、臺灣與日本鎖國時期的貿易特權，可判斷為荷蘭聯合東印度公司。';
    const r=get(2,3);r.stem='中國的經濟週期通常與王朝的興衰更迭互相對應，經濟重心也隨著政治、戰爭、人口遷徙、工農商及海陸交通的發展而不斷改變。老師請同學就明清時期的經濟發展進行討論，下列哪一位同學的說法不正確？';r.tail='(C) 所述為唐代的情況。';
    get(2,7).images=[];
  }
  // Image-based options stay together as original figures instead of being guessed from OCR order.
  const pictureQuestions=unit.key==='c3'?[[2,2],[2,5],[2,6]]:unit.key==='c4'?[[0,16],[2,2],[2,3],[2,5]]:[];
  pictureQuestions.forEach(([s,n])=>{const q=get(s,n);q.pictureOptions=true;q.options=[];q.context='';});
  if(unit.key==='review') {
    get(1,1).tail='甲為上海，乙為杭州，丙為泉州，丁為廣州。';get(1,1).context= get(1,2).context;
    get(0,4).notice='原始辨識資料缺少 C、D 選項，請對照原題本。';
  }
  return results;
};
