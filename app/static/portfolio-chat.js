'use strict';
const form = document.querySelector('#portfolio-question');
const input = document.querySelector('#portfolio-query');
const answer = document.querySelector('#portfolio-answer');
const evidence = document.querySelector('#portfolio-evidence');
for (const example of document.querySelectorAll('[data-portfolio-question]')) {
  example.addEventListener('click', () => { input.value = example.dataset.portfolioQuestion; input.focus(); });
}
function renderAnswer(value, chunks) {
  const ids = new Map(chunks.map((chunk, index) => [chunk.id, index + 1]));
  const label = document.createElement('strong'); label.className = 'assistant-answer-label'; label.textContent = 'Answer';
  const paragraph = document.createElement('p');
  for (const part of value.split(/(\[[^\]]+\]|\*\*[^*\n]+\*\*)/g)) {
    const references = part.startsWith('[') && part.endsWith(']') ? part.slice(1, -1).split(/\s*,\s*/) : [];
    if (references.length && references.every(id => /^portfolio-\d+$/.test(id))) {
      if (references.some(id => !ids.has(id))) paragraph.append(document.createTextNode(' [source unavailable]'));
    } else if (part.startsWith('**') && part.endsWith('**')) {
      const strong = document.createElement('strong'); strong.textContent = part.slice(2, -2); paragraph.append(strong);
    } else { paragraph.append(document.createTextNode(part)); }
  }
  answer.replaceChildren(label, paragraph); answer.hidden = false;
}
function renderEvidence(chunks, generated) {
  if (!chunks.length) return;
  const details = document.createElement('details'), summary = document.createElement('summary'), list = document.createElement('ol');
  summary.textContent = generated ? 'View portfolio sources' : 'View retrieved portfolio passages'; details.append(summary);
  for (const chunk of chunks) { const item = document.createElement('li'); item.id = 'source-' + chunk.id; item.textContent = chunk.text; list.append(item); }
  details.append(list); evidence.append(details);
}
form.addEventListener('submit', async event => {
  event.preventDefault();
  const button = form.querySelector('button');
  answer.hidden = false; answer.textContent = 'Searching my portfolio...'; evidence.replaceChildren(); button.disabled = true;
  try {
    const response = await fetch('/api/portfolio-question', {method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question:input.value})});
    const result = await response.json();
    const generated = result.status === 'generated' && !!result.answer;
    if (generated) renderAnswer(result.answer, result.retrieved_chunks || []);
    else { answer.textContent = result.message || 'No answer is available. Please try another question.'; }
    renderEvidence(result.retrieved_chunks || [], generated);
  } catch { answer.textContent = 'The question could not be answered. Please try again.'; }
  finally { button.disabled = false; }
});
