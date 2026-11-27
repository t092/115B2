// 題目已在建置階段解析完成（34_clean.md + 34_questions.json，並與解題 PPT 交叉核對），
// 直接由 questions-data.js 的 window.examUnits 取用；
// 這裡保留 study.js 原本的 prepareExamUnit(markdown, unit) 介面。
window.prepareExamUnit = (markdown, unit) => {
  const units = window.examUnits || [];
  const found = units.find(u => u.key === unit.key);
  if (!found) return [];
  return found.questions.map(q => ({
    ...q,
    options: (q.options || []).map(o => ({ ...o })),
    images: (q.images || []).slice(),
    optionFigures: (q.optionFigures || []).slice(),
    tables: (q.tables || []).slice(),
    tail: q.explanation || ''
  }));
};
