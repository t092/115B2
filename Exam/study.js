(() => {
  const source = '45/34/34/hybrid_auto/34.md';
  const units = [
    { key: 'c3', title: '第 3 章｜宋元多民族並立的時期', short: '第 3 章', index: '03', start: '第三篇 第3章', end: '第三篇 第4章' },
    { key: 'c4', title: '第 4 章｜明清東亞世界的變動', short: '第 4 章', index: '04', start: '第三篇 第4章', end: '第三篇 3～4 章 複習' },
    { key: 'review', title: '總複習｜第三篇 3～4 章', short: '總複習', index: 'R', start: '第三篇 3～4 章 複習', end: null }
  ];
  const $ = id => document.getElementById(id);
  let activeUnit = 0, questions = [], activeQuestion = 0, answerShown = false;
  const esc = s => s.replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  function renderInline(text) {
    return esc(text).replace(/`([^`]+)`/g, '<code>$1</code>').replace(/\*\*(.+?)\*\*/g, '<b>$1</b>');
  }
  function parseUnit(md, unit) {
    const a = md.indexOf(unit.start), b = unit.end ? md.indexOf(unit.end, a + unit.start.length) : md.length;
    if (a < 0) return [];
    const chunk = md.slice(a, b < 0 ? md.length : b);
    const lines = chunk.split(/\r?\n/), out = [];
    let section = '單題', buffer = [], current = null, groupContext = '';
    const flush = () => { if (current) { current.context = groupContext; current.tail = buffer.join('\n').trim(); out.push(current); current = null; buffer = []; } };
    const startRe = /^\s*[★☆]?\s*[（(]?([A-D])\s*[）)]\s*(\d{1,2})[.、．]\s*(.*)$/;
    for (const raw of lines) {
      const sec = raw.match(/^##\s+(一、單題|二、題組|三、進階思考題)/);
      if (sec) { flush(); section = sec[1].replace(/[、]/g,''); groupContext = ''; buffer = []; continue; }
      const m = raw.match(startRe);
      if (m) {
        flush();
        current = { answer: m[1], number: m[2], section, stem: m[3].trim(), options: [], images: [] };
        continue;
      }
      if (!current) {
        if (raw.trim() && !raw.startsWith('#') && !raw.startsWith('!') && !/^\s*(年 班|姓名|★表易錯|[A-D]\s*$)/.test(raw)) groupContext += (groupContext ? '\n' : '') + raw.trim();
        continue;
      }
      const image = raw.match(/!\[[^\]]*\]\(([^)]+)\)/);
      if (image) { current.images.push(source.slice(0, source.lastIndexOf('/') + 1) + image[1]); continue; }
      const optionLine = raw.trim().match(/^\(?([A-D])\)?[、.．]?\s+(.+)$/);
      if (optionLine && !/^[ABCD]圖/.test(raw.trim())) { current.options.push({ key: optionLine[1], text: optionLine[2].trim() }); continue; }
      if (raw.trim()) buffer.push(raw.trim());
    }
    flush();
    return out;
  }
  function nav() {
    $('chapters').innerHTML = units.map((u,i)=>`<a class="chapter-link ${i===activeUnit?'active':''}" href="?unit=${u.key}" data-unit="${i}"><span class="chapter-index">${u.index}</span><span>${u.short}</span></a>`).join('');
    document.querySelectorAll('.chapter-link').forEach(a=>a.addEventListener('click',e=>{ e.preventDefault(); location.hash = units[+a.dataset.unit].key; selectUnit(+a.dataset.unit); document.querySelector('.sidebar').classList.remove('open'); }));
  }
  function renderList() {
    const sections = [...new Set(questions.map(q=>q.section))];
    $('question-list').innerHTML = sections.map(s=>`<div class="list-section">${esc(s)}</div>`+questions.map((q,i)=>q.section===s?`<button class="question-item ${i===activeQuestion?'active':''}" data-q="${i}"><span class="q-dot">${q.number}</span><span class="q-short">${esc(q.stem.slice(0,26)||'題組小題')}</span></button>`:'').join('')).join('');
    document.querySelectorAll('.question-item').forEach(b=>b.addEventListener('click',()=>showQuestion(+b.dataset.q)));
    $('rail-count').textContent = `${questions.length} 題`;
  }
  function showQuestion(i) {
    if (!questions.length) return;
    activeQuestion = Math.max(0,Math.min(i,questions.length-1));
    const q = questions[activeQuestion];
    $('question-number').textContent = `${q.section} · ${activeQuestion+1} / ${questions.length}`;
    $('question-type').textContent = q.star ? `${q.section}　★易錯` : q.section;
    const context = q.context ? `<div class="q-context">${renderInline(q.context)}</div>` : '';
    const options = q.options.length ? `<div class="q-options">${q.options.map(o=>`<div class="q-option ${answerShown&&o.key===q.answer?'correct':''}"><span class="opt-label">(${o.key})</span>${renderInline(o.text)}</div>`).join('')}</div>` : '';
    const imgs = q.images.map(src=>`<img class="source-image" src="${esc(src)}" alt="題目附圖" loading="lazy">`).join('');
    const optFigs = (q.optionFigures||[]).length ? `<div class="option-figures"><div class="option-figures-label">原題選項圖</div>${q.optionFigures.map(src=>`<img src="${esc(src)}" alt="選項插圖" loading="lazy">`).join('')}</div>` : '';
    const answerHTML = !answerShown ? '' : `<div class="answer-box"><div class="answer-title">正確答案　${q.answer}</div>${q.point?`<div class="answer-chip">考點　${renderInline(q.point)}</div>`:''}${q.explanationPptx?`<div class="answer-text">${renderInline(q.explanationPptx)}</div>`:''}${q.tail?`<div class="answer-text answer-book"><b>卷面解答　</b>${renderInline(q.tail)}</div>`:''}</div>`;
    const tables=(q.tables||[]).map(rows=>`<div class="table-scroll"><table>${rows.map((row,i)=>`<tr>${row.map(cell=>`<${i===0?'th':'td'}>${esc(cell)}</${i===0?'th':'td'}>`).join('')}</tr>`).join('')}</table></div>`).join('');
    $('question-content').innerHTML = `<p class="q-stem">${renderInline(q.stem||'請閱讀題組資料，選出最適當的答案。')}</p>${context}${tables}${imgs}${options}${optFigs}${q.notice?`<p class="q-context">${esc(q.notice)}</p>`:''}${answerHTML}`;
    $('progress-label').textContent = `${units[activeUnit].short}進度`;
    $('progress-fill').style.width = `${Math.round((activeQuestion+1)/questions.length*100)}%`;
    $('progress-count').textContent = `${activeQuestion+1} / ${questions.length}`;
    $('prev').disabled = activeQuestion===0; $('next').disabled = activeQuestion===questions.length-1;
    $('show-answer').textContent = answerShown?'隱藏答案':'顯示答案';
    renderList();
  }
  function selectUnit(i) {
    activeUnit=i; activeQuestion=0; answerShown=false; nav();
    const u=units[i]; $('crumb').textContent=`學習單元　/　${u.short}`; $('unit-title').textContent=u.title; $('unit-number').textContent=u.index;
    questions=window.prepareExamUnit(window.examMarkdown,u); showQuestion(0);
  }
  $('prev').addEventListener('click',()=>showQuestion(activeQuestion-1)); $('next').addEventListener('click',()=>showQuestion(activeQuestion+1));
  $('show-answer').addEventListener('click',()=>{answerShown=!answerShown;showQuestion(activeQuestion)});
  $('mobile-menu').addEventListener('click',()=>document.querySelector('.sidebar').classList.toggle('open'));
  document.addEventListener('keydown',e=>{if(e.key==='ArrowLeft')showQuestion(activeQuestion-1);if(e.key==='ArrowRight')showQuestion(activeQuestion+1)});
  window.addEventListener('popstate',()=>{const k=new URLSearchParams(location.search).get('unit');selectUnit(Math.max(0,units.findIndex(u=>u.key===k)))});
  function loadUnit() {
    const key = location.hash.slice(1) || new URLSearchParams(location.search).get('unit');
    selectUnit(Math.max(0, units.findIndex(u => u.key === key)));
  }
  window.addEventListener('hashchange', loadUnit);
  if (typeof window.examMarkdown === 'string' && window.examMarkdown.includes('第三篇 第3章')) {
    loadUnit();
  } else {
    $('unit-title').textContent = '題目資料尚未載入';
    $('question-content').textContent = '請確認 questions-data.js 與此網頁一同上傳。';
  }
})();
