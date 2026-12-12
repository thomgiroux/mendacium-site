export function featureSet(text, charFeatures) {
  const words = text.toLowerCase().match(/[a-z]+/g) ?? [];
  const features = new Set();
  for (const [i, word] of words.entries()) {
    features.add('w:' + word);
    if (i) features.add('b:' + words[i-1] + '_' + word);
    if (!charFeatures) continue;
    const bounded = '^' + word + '$';
    for (const size of [3, 4, 5]) {
      for (let j = 0; j + size <= bounded.length; j++) features.add('c:' + bounded.slice(j, j + size));
    }
  }
  return features;
}

export function inferSparse(text, model) {
  const scores = model.biases.map(() => 0);
  let norm = 0;
  let matched = 0;
  for (const token of featureSet(text, model.charFeatures)) {
    if (!Object.hasOwn(model.weights, token)) continue;
    const [idf, ...values] = model.weights[token];
    norm += idf ** 2;
    matched++;
    for (const [i, value] of values.entries()) scores[i] += idf * value;
  }
  return model.labels.map((label, i) => ({
    label,
    matched,
    score: model.biases[i] + scores[i] / (Math.sqrt(norm) || 1),
  })).sort((a, b) => b.score - a.score || a.label.localeCompare(b.label));
}

function overlap(query, reference) {
  let intersection = 0;
  for (const token of query) if (reference.has(token)) intersection++;
  return intersection / Math.sqrt(Math.max(1, query.size * reference.size));
}

export function evidenceIndex(evidence) {
  const index = new Map();
  for (const example of evidence) {
    const group = index.get(example.label) ?? [];
    group.push({ example, words: featureSet(example.text, false), subwords: featureSet(example.text, true) });
    index.set(example.label, group);
  }
  return index;
}

// The controller can inspect competing labels and rescore the reference pool.
// All tool calls are bounded reads over the immutable public index.
export function evidenceReview(candidate, index, alternativeLabel) {
  const trace = ['retrieve_label'];
  const words = featureSet(candidate.text, false);
  const subwords = featureSet(candidate.text, true);
  const pool = label => (index.get(label) ?? []).map(item => ({
    ...item,
    lexical: overlap(words, item.words),
    subword: overlap(subwords, item.subwords),
  }));
  const rank = (hits, grade) => hits.map(item => ({
    ...item.example,
    similarity: Number(grade(item).toFixed(3)),
  })).sort((a, b) => b.similarity - a.similarity || a.id.localeCompare(b.id));
  const primary = pool(candidate.label);
  let matches = rank(primary, item => item.lexical);
  if ((matches[0]?.similarity ?? 0) < 0.15 && primary.length) {
    trace.push('rerank_subwords');
    matches = rank(primary, item => 0.65 * item.lexical + 0.35 * item.subword);
  }
  const evidence = [];
  const seen = new Set();
  for (const match of matches) {
    const key = match.dataset + ':' + (match.sourceId || match.rowId);
    if (seen.has(key)) continue;
    seen.add(key);
    evidence.push(match);
    if (evidence.length === 2) break;
  }
  let competingEvidence = [];
  if (alternativeLabel && alternativeLabel !== candidate.label) {
    trace.push('retrieve_competing_label');
    competingEvidence = rank(pool(alternativeLabel), item => 0.65 * item.lexical + 0.35 * item.subword).slice(0, 1);
  }
  const reasons = [];
  if (!evidence.length || evidence[0].similarity < 0.08) reasons.push('The public index supplied no close reference for this label.');
  if (competingEvidence[0]?.similarity >= (evidence[0]?.similarity ?? 0)) {
    reasons.push('The competing label has an equally close or closer reference. The label assignment is ambiguous.');
  }
  return { evidence, competingEvidence, reasons, trace };
}
