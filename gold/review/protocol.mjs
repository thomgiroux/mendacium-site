export const tactics = {
  personal_attack: 'Attacks a person or group to discredit an unrelated position.',
  false_dilemma: 'Presents options as exhaustive despite a plausible omitted alternative.',
  scapegoating: 'Assigns broad blame to a group through unsupported or disproportionate attribution.',
  fear_pressure: 'Invokes a threatened harm to press for agreement or action without an adequately supported link.',
  identity_pressure: 'Makes assent or action a condition of belonging, loyalty, or moral standing.',
  misleading_authority: 'Treats irrelevant or overstated authority as evidence for a conclusion.',
};

const hex = /^[0-9a-f]{64}$/;
export const hash = async value => Array.from(
  new Uint8Array(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(value))),
  byte => byte.toString(16).padStart(2, '0'),
).join('');

export async function packetRows(packet) {
  if (!Array.isArray(packet) || !packet.length || packet.length > 1000) throw Error('Expected a nonempty Gold split packet.');
  const ids = new Set();
  const split = packet[0]?.split;
  for (const row of packet) {
    const source = row?.source;
    if (!row || !hex.test(row.id) || ids.has(row.id) ||
        !['train', 'validation', 'test'].includes(split) || row.split !== split ||
        typeof row.text !== 'string' || await hash(row.text) !== row.text_sha256 ||
        source?.url !== `https://www.govinfo.gov/content/pkg/FR-${source?.publication_date}/html/${source?.document_number}.htm` ||
        !/^20\d{2}-\d{2}-\d{2}$/.test(source?.publication_date) ||
        !/^20\d{2}-\d+$/.test(source?.document_number) || !hex.test(source?.sha256) ||
        !Number.isInteger(source?.start_byte) || source.start_byte < 0 ||
        !Number.isInteger(source?.end_byte) || source.end_byte <= source.start_byte ||
        !Array.isArray(source?.rights?.evidence) ||
        source.rights.evidence.length !== 3 ||
        source.rights.evidence.some(item => !hex.test(item?.sha256))) throw Error('Invalid Gold record.');
    ids.add(row.id);
  }
  return new Map(packet.map(row => [row.id, row]));
}

export function checkEvent(event, row) {
  if (!event || !row || !hex.test(event.id) || event.record !== row.id || event.text_sha256 !== row.text_sha256 ||
      !/^[a-zA-Z0-9_-]{2,40}$/.test(event.reviewer) || typeof event.notes !== 'string' ||
      !event.notes.trim() || event.notes.length > 2000 || !Number.isFinite(Date.parse(event.timestamp))) {
    throw Error('Invalid reviewer, rationale, event metadata, or record reference.');
  }
  if (event.kind === 'decision') {
    if (!['approve', 'quarantine'].includes(event.outcome) || !Array.isArray(event.references) ||
        new Set(event.references).size !== event.references.length ||
        event.references.some(id => !hex.test(id)) ||
        (event.outcome === 'approve' && (event.rights_verified !== true || event.references.length < 2 ||
          !['confirmed', 'benign'].includes(event.label)))) throw Error('Invalid adjudication.');
  } else if (event.kind !== 'annotation' || !['confirmed', 'benign', 'uncertain'].includes(event.label)) {
    throw Error('Invalid annotation.');
  }
  if (event.label === 'confirmed') {
    if (!Object.hasOwn(tactics, event.tactic) || typeof event.quote !== 'string' ||
        !event.quote.trim() || !row.text.includes(event.quote)) throw Error('Select a tactic and copy exact evidence.');
  } else if (event.tactic !== '' || event.quote !== '') {
    throw Error('Tactic and evidence are reserved for confirmed labels.');
  }
}

export async function createEvent(fields, row) {
  const body = JSON.stringify({...fields, record: row.id, text_sha256: row.text_sha256,
                               timestamp: new Date().toISOString(), nonce: crypto.randomUUID()});
  const event = {id: await hash(body), ...JSON.parse(body)};
  checkEvent(event, row);
  return event;
}

export async function mergeLogs(logs, rows) {
  const eventMap = new Map();
  for (const log of logs) {
    if (log?.version !== 'gold-0.1' || !Array.isArray(log.events)) throw Error('Expected a Gold annotation log.');
    for (const event of log.events) {
      const {id, ...body} = event;
      if (await hash(JSON.stringify(body)) !== id) throw Error('Annotation event hash mismatch.');
      checkEvent(event, rows.get(event.record));
      eventMap.set(id, event);
    }
  }
  for (const event of eventMap.values()) {
    if (event.kind !== 'decision') continue;
    const prior = event.references.map(id => eventMap.get(id));
    if (prior.some(item => item?.kind !== 'annotation' || item.record !== event.record ||
                           Date.parse(item.timestamp) > Date.parse(event.timestamp))) throw Error('Invalid decision history.');
    const reviewers = new Set(prior.map(item => item.reviewer.toLowerCase()));
    if (event.outcome === 'approve' && (reviewers.size < 2 || reviewers.has(event.reviewer.toLowerCase()))) {
      throw Error('Approval requires two distinct annotators and a separate adjudicator.');
    }
  }
  return [...eventMap.values()];
}
