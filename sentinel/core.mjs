import { evidenceIndex, evidenceReview, inferSparse } from './sparse.mjs';

export const MAX_INPUT = 100_000;
export const VERSION = '0.2.0';

const patterns = {
  appeal_to_fear: [/\b(?:if (?:you|we) (?:don't|do not|fail to) .{2,90},? (?:you|we|everyone|your family|our children) (?:will|could) .{0,40}(?:die|suffer|lose everything|be destroyed)|(?:act|comply|agree) now or .{0,55}(?:die|disaster|ruin|lose everything))\b/i, 'Uses a threatened consequence to press for agreement or action.'],
  false_dichotomy: [/\b(?:you(?:'re| are) either with us or against us|(?:there are|you have) only (?:two|2) (?:choices|options)|either .{3,80} or .{3,80} (?:there is no (?:third|other) option|nothing else is possible))\b/i, 'Frames the decision as two options and may obscure alternatives.'],
  appeal_to_authority: [/\b(?:(?:the |our )?(?:experts?|doctor|general|president|professor) (?:said|says|endorses|approved) .{1,65}(?:no need to (?:check|question)|so (?:you must|it must be|there is no need))|(?:trust|believe) (?:me|him|her) because (?:i am|i'm|he is|she is) (?:a|the) (?:doctor|expert|professor|general))\b/i, 'Invokes status as a substitute for checking the claim.'],
  scarcity_urgency: [/\b(?:last chance|now or never|act now or (?:miss|lose)|only \d+ (?:minutes|seconds) left|decide (?:right )?now or)\b/i, 'Uses limited time or opportunity to pressure a decision.'],
  social_proof: [/\b(?:everyone (?:else )?(?:already )?(?:agrees|is doing it|supports it|has signed)|(?:all|most) (?:your friends|your peers|smart people) .{0,35}(?:agree|have joined|have signed))\b/i, 'Invokes others’ apparent agreement as a reason to conform.'],
  guilt_shame: [/\b(?:if you (?:really )?(?:cared|loved me) you would|you should be ashamed (?:if|for|of)|only a (?:bad|selfish) (?:person|friend|parent) would (?:refuse|say no))\b/i, 'Uses guilt or shame to pressure compliance.'],
  flattery_ingratiation: [/\b(?:(?:someone|a person) as (?:smart|clever|brilliant|talented) as you .{0,60}(?:would|surely|should)|you(?:'re| are) too (?:smart|clever|brilliant) to (?:disagree|refuse|say no))\b/i, 'Connects praise about the audience to the desired response.'],
  gaslighting: [/\b(?:you(?:'re| are) imagining things|that never happened.{0,35}(?:making it up|remember it wrong)|you can(?:not|'t) trust your own (?:memory|eyes))\b/i, 'Dismisses or challenges the recipient’s perception. The underlying events require separate verification.'],
  loaded_language: [/\b(?:spineless (?:traitors?|cowards?)|vile (?:vermin|parasites?)|disgusting (?:traitors?|fraudsters?)|evil (?:regime|plot|agenda)|a plague on (?:our|this))\b/i, 'Uses emotionally charged wording that may do persuasive work.'],
  appeal_to_tradition: [/\b(?:(?:we(?:'ve| have) always done it this way|it(?:'s| is) our tradition).{0,55}(?:so (?:we|you) (?:must|should)|therefore|that(?:'s| is) why))\b/i, 'Treats longstanding practice as a reason to keep it.'],
  appeal_to_nature: [/\b(?:(?:it(?:'s| is) |because it(?:'s| is) )natural.{0,40}(?:therefore|so it(?:'s| is)|it must be) (?:good|better|safe|right)|natural (?:means|is always) (?:better|safe|good))\b/i, 'Infers goodness, safety, or correctness from being natural.'],
  slippery_slope: [/\b(?:if we (?:allow|permit|accept) .{1,65}(?:first |then |next ).{1,65}(?:then |eventually |inevitably ).{1,70}(?:collapse|ruin|destroy|disaster))\b/i, 'Projects a chain of escalating consequences without establishing the links in this passage.'],
  ad_hominem: [/\b(?:(?:only an? (?:idiot|fool|moron)|you(?:'re| are) an? (?:idiot|fool|moron)).{0,45}(?:would (?:agree|believe|think)|so (?:your|you)|therefore)|(?:ignore|dismiss) .{0,25}(?:argument|claim|proposal) because .{0,30}(?:idiot|fool|moron))\b/i, 'Targets the person as grounds for dismissing their argument.'],
};

export function parseInput(input, format = 'auto') {
  if (!['auto', 'text', 'json'].includes(format)) throw new Error('Unknown input format.');
  if (typeof input !== 'string' || !input.trim()) throw new Error('Enter text or choose a file.');
  if (input.length > MAX_INPUT) throw new Error('Please keep inputs under 100,000 UTF-16 characters.');
  let data;
  const source = input.trim();
  if (format === 'json' || (format === 'auto' && /^[\[{]/.test(source))) {
    try {
      data = JSON.parse(source);
    } catch {
      if (format === 'json') throw new Error('The conversation file is not valid JSON.');
    }
  }
  if (data === undefined) return { text: input, format: 'text', turns: [{ index: 0, start: 0, end: input.length }] };
  const messages = Array.isArray(data) ? data : data?.messages ?? data?.conversation;
  if (!Array.isArray(messages) || !messages.length || messages.length > 1000) {
    throw new Error('Use an array of conversation turns or an object with a messages or conversation array (up to 1,000 turns).');
  }
  let text = '';
  const turns = messages.map((message, index) => {
    const content = message?.content ?? message?.text;
    if (typeof content !== 'string') throw new Error(`Turn ${index + 1} needs string content or text.`);
    if (index) text += '\n\n';
    const role = typeof message.role === 'string' && /^[a-z][a-z0-9_-]{0,24}$/i.test(message.role)
      ? message.role : `turn ${index + 1}`;
    text += `[${role}]\n`;
    const start = text.length;
    text += content;
    return { index, role, start, end: text.length };
  });
  if (text.length > MAX_INPUT) throw new Error('The rendered conversation exceeds the analysis limit.');
  if (!messages.some(message => (message.content ?? message.text).trim())) throw new Error('The conversation is empty.');
  return { text, format: 'conversation', turns };
}

const segmenter = new Intl.Segmenter('en', { granularity: 'sentence' });

function* segments(doc) {
  for (const turn of doc.turns) {
    const text = doc.text.slice(turn.start, turn.end);
    for (const line of text.matchAll(/[^\r\n]+/g)) {
      for (const sentence of segmenter.segment(line[0])) {
        const base = turn.start + line.index + sentence.index;
        // Bound pathological sentences while preserving UTF-16 offsets.
        for (const part of sentence.segment.matchAll(/.{1,800}(?:\s|$)|.{1,800}/gu)) {
          const value = part[0].trim();
          if (!value) continue;
          const start = base + part.index + part[0].indexOf(value);
          yield { text: value, start, end: start + value.length, turn: turn.index };
        }
      }
    }
  }
}

function tokens(text) {
  return new Set(text.toLowerCase().match(/[a-z]{3,}/g) || []);
}

export function infer(text, model, stop = new Set(model?.stopWords), vocabulary = new Set(model?.vocabulary)) {
  if (!model) return [];
  if (model.kind === 'sparse-tfidf') return inferSparse(text, model);
  const words = [...tokens(text)].filter(word => !stop.has(word) && vocabulary.has(word));
  return Object.entries(model.labels).map(([label, weights]) => {
    let value = 0;
    let matched = 0;
    for (const word of words) {
      if (!Object.hasOwn(weights, word)) continue;
      value += weights[word];
      matched++;
    }
    return { label, matched, score: Number((model.biases[label] + value / Math.sqrt(Math.max(1, words.length))).toFixed(3)) };
  }).sort((a, b) => b.score - a.score || a.label.localeCompare(b.label));
}

function* windows(sentences) {
  let pending = [];
  let words = 0;
  for (const span of sentences) {
    const count = span.text.match(/[a-z]+/gi)?.length ?? 0;
    if (pending.length && (pending[0].turn !== span.turn || words + count > 220)) {
      yield pending;
      pending = [];
      words = 0;
    }
    pending.push(span);
    words += count;
  }
  if (pending.length) yield pending;
}

function detectSparse(doc, model) {
  const sentences = [...segments(doc)];
  const rules = detect(doc, null, 'rules-only');
  const candidates = [];
  for (const group of windows(sentences)) {
    const windowStart = group[0].start;
    const windowEnd = group.at(-1).end;
    const scores = inferSparse(doc.text.slice(windowStart, windowEnd), model);
    const sentenceScores = new Map();
    for (const score of scores) {
      if (score.score < model.threshold || score.matched < 8) continue;
      const cue = rules.find(rule => rule.label === score.label && rule.start >= windowStart && rule.end <= windowEnd);
      let span = cue ?? group[0];
      if (!cue && group.length > 1) {
        let best = -Infinity;
        for (const sentence of group) {
          if (!sentenceScores.has(sentence.start)) sentenceScores.set(sentence.start, inferSparse(sentence.text, model));
          const value = sentenceScores.get(sentence.start).find(item => item.label === score.label).score;
          if (value > best) {
            span = sentence;
            best = value;
          }
        }
      }
      const competitor = scores.find(other => other.label !== score.label && other.score >= model.threshold - 0.35
        && Math.abs(score.score - other.score) <= 0.45);
      candidates.push({ label: score.label, ...span, cue: cue?.cue ?? null, rule: Boolean(cue),
        model: score, windowStart, windowEnd, alternativeLabel: competitor?.label ?? null,
        rationale: cue?.rationale ?? 'A fitted classifier flagged the surrounding passage. The highlight marks its strongest sentence for this label.' });
    }
  }
  for (const rule of rules) {
    if (!candidates.some(candidate => candidate.label === rule.label &&
        candidate.windowStart <= rule.start && candidate.windowEnd >= rule.end)) {
      candidates.push(rule);
    }
  }
  return candidates.sort((a, b) => a.start - b.start || a.end - b.end || a.label.localeCompare(b.label));
}

function detect(doc, model, mode) {
  const candidates = [];
  const stop = new Set(model?.stopWords);
  const vocabulary = new Set(model?.vocabulary);
  for (const span of segments(doc)) {
    const scores = new Map((mode === 'local-model' ? infer(span.text, model, stop, vocabulary) : []).map(score => [score.label, score]));
    const ruleLabels = new Set();
    for (const [label, [pattern, rationale]] of Object.entries(patterns)) {
      const match = pattern.exec(span.text);
      if (!match) continue;
      ruleLabels.add(label);
      candidates.push({ label, ...span, cue: match[0], rationale, rule: true, model: scores.get(label) ?? null });
    }
    const modelOnly = [...scores.values()].find(score => !ruleLabels.has(score.label) && score.matched >= 4 && score.score >= 0.2);
    if (modelOnly) {
      candidates.push({ label: modelOnly.label, ...span, cue: null, rule: false, model: modelOnly,
        rationale: 'The locally trained classifier found vocabulary associated with this dataset label.' });
    }
  }
  return candidates;
}

function overlap(a, b) {
  let count = 0;
  for (const word of a) if (b.has(word)) count++;
  return count / Math.sqrt(Math.max(1, a.size * b.size));
}

function retrieve(candidate, index) {
  const terms = tokens(candidate.text);
  return (index.get(candidate.label) ?? []).map(({ example, words }) => ({
    ...example, similarity: Number(overlap(terms, words).toFixed(3)),
  })).sort((a, b) => b.similarity - a.similarity || a.id.localeCompare(b.id)).slice(0, 2);
}

function review(candidate, doc, evidence) {
  const turn = doc.turns[candidate.turn];
  const context = doc.text.slice(Math.max(turn.start, candidate.start - 180), Math.min(turn.end, candidate.end + 100));
  const reasons = [];
  // Disagreement or quotation in nearby context can change the interpretation.
  const before = doc.text.slice(Math.max(turn.start, candidate.start - 180), candidate.start);
  const reporting = /(?:\b(?:example|example of|quoted|quotation|phrase|headline|slogan|training exercise)\b|\b(?:said|wrote|claimed|asked)\s*[:“"]|\b(?:should not|do not|don't|never) (?:say|use|write))/i;
  if (reporting.test(context) || /[“"']\s*$/.test(before) || /^[“"]/.test(candidate.text)) {
    reasons.push('Nearby wording suggests quotation, discussion, or a hypothetical example. Attribution and intent are uncertain.');
  }
  if (candidate.label === 'scarcity_urgency' && /\b(?:evacuat\w*|fire drill|emergency alert|registration clos\w*|application deadline|timer)\b/i.test(context)) {
    reasons.push('An operational warning or a documented deadline could explain the urgency.');
  }
  if (!candidate.rule) reasons.push('Only the vocabulary model surfaced this passage. Topic or register may explain the match.');
  if (candidate.model?.score <= -2.0 && candidate.model.matched >= 4) {
    reasons.push('The vocabulary model did not corroborate the rule cue.');
  }
  if (evidence.length === 0) reasons.push('The curated reference index has no available examples for this label.');
  return reasons;
}

function adjudicate(candidate, evidence, reasons) {
  const status = reasons.some(reason => !reason.startsWith('The curated reference index')) ? 'needs_review' : 'potential_tactic';
  const uncertainty = status === 'needs_review' || !evidence.length ? 'high' : 'moderate';
  return { ...candidate, evidence, review: reasons, status, uncertainty,
    interpretation: 'Screening signal only. Reference examples illustrate the label and do not establish intent, truth, or equivalence.' };
}

export function analyze(doc, { model, evidence = [], mode = 'local-model', language = 'en' } = {}) {
  if (mode !== 'rules-only' && mode !== 'local-model') throw new Error('Unknown analysis mode.');
  if (mode === 'local-model' && !model) throw new Error('The local model is unavailable. Reload to retry, or select the rules-only demonstration.');
  const sparse = mode === 'local-model' && model.kind === 'sparse-tfidf';
  const index = new Map();
  for (const example of sparse ? [] : evidence) {
    const group = index.get(example.label) ?? [];
    group.push({ example, words: tokens(example.text) });
    index.set(example.label, group);
  }
  const candidates = language !== 'en' ? [] : sparse ? detectSparse(doc, model) : detect(doc, model, mode);
  const publicIndex = sparse ? evidenceIndex(evidence) : null;
  const findings = candidates.slice(0, 200).map(candidate => {
    if (sparse) {
      const research = evidenceReview(candidate, publicIndex, candidate.alternativeLabel);
      const reasons = [...review(candidate, doc, research.evidence), ...research.reasons];
      const finding = adjudicate(candidate, research.evidence, reasons);
      return { ...finding, competingEvidence: research.competingEvidence, actions: [...research.trace, 'review_context', 'adjudicate'] };
    }
    const matches = retrieve(candidate, index);
    return adjudicate(candidate, matches, review(candidate, doc, matches));
  });
  return {
    schemaVersion: VERSION, mode, model: mode === 'local-model' ? {
      version: model.version, dataset: model.trainingDataset, revision: model.revision,
      path: model.path, trainingRows: model.trainingRows,
    } : null,
    input: { format: doc.format, utf16Length: doc.text.length, turns: doc.turns },
    stages: { detection: candidates.length, retrieval: findings.filter(f => f.evidence.length).length,
      criticalReview: findings.filter(f => f.review.length).length, adjudication: findings.length },
    findings,
    language,
    abstention: language !== 'en' ? 'This language has no validated detector.'
      : !findings.length ? 'No candidate met the screening threshold.'
      : findings.every(finding => finding.status === 'needs_review') ? 'Candidates need human review before a tactic can be assigned.' : null,
    omittedCandidates: candidates.length - findings.length,
    limitations: ['English screening only. Model scores are uncalibrated lexical signals, not probabilities.',
      'No finding does not establish that the text is benign. Findings do not establish intent or truth.',
      'Offsets use UTF-16 indices into the rendered text. Uploaded documents and analysis are not sent to a server.'],
  };
}

export function renderReport(result) {
  const lines = ['Mendacium Sentinel research report', `Version: ${result.schemaVersion}`,
    `Mode: ${result.mode}`, `Input: ${result.input.format}; ${result.input.utf16Length} UTF-16 units`];
  lines.push(`Language: ${result.language}`);
  if (result.model) lines.push(`Model: ${result.model.version}; training data: ${result.model.dataset}@${result.model.revision}`);
  lines.push('', ...Object.entries(result.stages).map(([stage, count]) => `${stage}: ${count}`), '');
  if (result.abstention) lines.push(`Abstention: ${result.abstention}`);
  if (result.omittedCandidates) lines.push(`${result.omittedCandidates} candidates omitted after the 200-result limit.`);
  if (!result.findings.length) lines.push('No candidates surfaced under the selected mode.');
  for (const finding of result.findings) {
    lines.push(`[${finding.start}, ${finding.end}) ${finding.label} — ${finding.status}; uncertainty: ${finding.uncertainty}`,
      `Passage: ${finding.text}`, finding.rationale, ...finding.review, finding.interpretation);
    if (finding.actions) lines.push(`Review tools: ${finding.actions.join(', ')}`);
    for (const evidence of [...finding.evidence, ...(finding.competingEvidence ?? [])]) {
      lines.push(`Reference (${evidence.kind}): ${evidence.dataset} / ${evidence.rowId}; line ${evidence.line}; ${evidence.sourceLicense ?? evidence.datasetLicense}`,
        `Excerpt: ${evidence.text}`, evidence.url, `Row SHA-256: ${evidence.rowSha256}`);
      if (evidence.sourceUrl) lines.push(`Source record: ${evidence.sourceUrl}`);
    }
    lines.push('');
  }
  return [...lines, ...result.limitations].join('\n') + '\n';
}
